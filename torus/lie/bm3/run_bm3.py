#!/usr/bin/env python3
"""run_bm3.py — resumable runner for the TORUS-BM3 StructuralIdentifiability.jl files (same design as
run_bm2b_resume.py of BM2-B, with parallel processes).

- Skips every (model, scenario) already in sijl_results.tsv, finished or errored.
- Runs each file in its own `julia` process (one model that exhausts memory cannot end the batch).
- Wall-clock limit per run (default 300 s, BM3_SPEC_v1.0.md); a timeout or crash is recorded as an error line.
- --jobs N runs N files at a time. Standard library only.

Usage, inside this folder:  python3 run_bm3.py [--jobs 2] [--timeout 300] [--julia julia]
Then, from the package folder:  python3 lie/bm3/bm3.py compare --out bm3_sijl --summary bm3_sijl/bm3_summary.txt
"""
import argparse, os, signal, subprocess, threading, time
from pathlib import Path

LOCK = threading.Lock()


def done_keys(tsv):
    done = set()
    if not tsv.exists():
        return done
    for line in tsv.read_text().splitlines():
        p = line.split("\t")
        if len(p) >= 3 and p[1] == "__error__":
            done.add(p[0])
        elif len(p) == 4 and p[2] == "__seconds__":
            done.add(f"{p[0]}_{p[1]}")
    return done


def run_one(f, a, tsv, logs):
    t0 = time.time()
    tmp = Path(f"_part_{f[:-3]}.tsv")
    if tmp.exists():
        tmp.unlink()
    cmd = [a.julia, "--startup-file=no", "-e",
           f'using StructuralIdentifiability; const OUTFILE = "{tmp.name}"; include("{f}")']
    with open(logs / (f + ".log"), "w") as log:
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = p.wait(timeout=a.timeout)
            status = "ok" if rc == 0 else f"exit {rc}"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.wait(); status = "timeout"
    text = tmp.read_text() if tmp.exists() else ""
    complete = any(line.split("\t")[2:3] == ["__seconds__"] for line in text.splitlines())
    with LOCK:
        with open(tsv, "a") as io:
            if complete:
                io.write(text)
            else:
                io.write(f"{f[:-3]}\t__error__\t{status} after {round(time.time() - t0)} s (see logs/{f}.log)\n")
    if tmp.exists():
        tmp.unlink()
    print(f"{f}: {status if complete or status != 'ok' else 'no result'} ({round(time.time() - t0)} s)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=300); ap.add_argument("--julia", default="julia")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    here = Path(__file__).resolve().parent; os.chdir(here)
    tsv = here / "sijl_results.tsv"; logs = here / "logs"; logs.mkdir(exist_ok=True)
    files = [f for f in (here / "manifest.txt").read_text().split() if f]
    done = done_keys(tsv)
    todo = [f for f in files if f[:-3] not in done]
    print(f"{len(files)} files, {len(files) - len(todo)} already recorded, {len(todo)} to run", flush=True)
    threads = []
    for f in todo:
        while sum(t.is_alive() for t in threads) >= a.jobs:
            time.sleep(0.2)
        t = threading.Thread(target=run_one, args=(f, a, tsv, logs)); t.start(); threads.append(t)
    for t in threads:
        t.join()
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
