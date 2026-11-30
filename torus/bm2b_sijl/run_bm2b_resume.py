#!/usr/bin/env python3
"""
run_bm2b_resume.py — resumable, isolated runner for the frozen BM2-B StructuralIdentifiability.jl files.

- Skips every (model, scenario) already in sijl_results.tsv, whether finished or errored.
- Runs each remaining file in its own `julia` process, so one model that exhausts memory cannot end the batch.
- Applies a wall-clock limit (default 900 s); a timeout is recorded as an error line.
- Order: BIOMD0000000321 and BIOMD0000000863 first (H3), then manifest order, then BIOMD0000000076_S_abs last.
The model files, predictions.json and the comparison criteria are unchanged. Standard library only.

Usage (inside the bm2b_sijl folder):  python3 run_bm2b_resume.py [--timeout 900] [--julia julia]
"""
import argparse, os, signal, subprocess, time
from pathlib import Path

PRIORITY = ("BIOMD0000000321", "BIOMD0000000863")
LAST = ("BIOMD0000000076_S_abs.jl",)


def done_pairs(tsv):
    done = set()
    if not tsv.exists():
        return done
    for line in tsv.read_text().splitlines():
        p = line.split("\t")
        if len(p) >= 3 and p[1] == "__error__":
            done.add(p[0])                                   # BIOMD..._S_rel
        elif len(p) == 4 and p[2] == "__seconds__":
            done.add(f"{p[0]}_{p[1]}")
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=900); ap.add_argument("--julia", default="julia")
    a = ap.parse_args()
    here = Path(__file__).resolve().parent; os.chdir(here)
    tsv = here / "sijl_results.tsv"; logs = here / "logs"; logs.mkdir(exist_ok=True)
    files = [f for f in (here / "manifest.txt").read_text().split() if f]
    done = done_pairs(tsv)
    todo = [f for f in files if f[:-3] not in done]
    todo.sort(key=lambda f: (0 if f.startswith(PRIORITY) else 2 if f in LAST else 1, files.index(f)))
    print(f"{len(files)} files, {len(files) - len(todo)} already recorded, {len(todo)} to run", flush=True)
    for f in todo:
        t0 = time.time()
        cmd = [a.julia, "--startup-file=no", "-e",
               f'using StructuralIdentifiability; const OUTFILE = "sijl_results.tsv"; include("{f}")']
        with open(logs / (f + ".log"), "w") as log:
            p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                rc = p.wait(timeout=a.timeout)
                status = "ok" if rc == 0 else f"exit {rc}"
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL); p.wait(); status = "timeout"
        if f[:-3] not in done_pairs(tsv):                     # no result line written: record the failure
            with open(tsv, "a") as io:
                io.write(f"{f[:-3]}\t__error__\t{status} after {round(time.time() - t0)} s (see logs/{f}.log)\n")
        print(f"{f}: {status} ({round(time.time() - t0)} s)", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
