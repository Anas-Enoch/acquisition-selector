#!/usr/bin/env python3
"""supervise.py — TORUS cohort driver v1.1 external supervisor (correction specification v1.1, §2 and §4).
usage:
  supervise.py budget     --out D [--budget S]
  supervise.py launch     --bindings B --pin SHA --pass P --out D [--chunk S] [--budget S] [--allow-qualification-mocks] [--only FILE ...]
  supervise.py checkpoint --out D
  supervise.py report     --out D
It adds no scientific step: it charges the cumulative budget from the driver's durable execution evidence, launches one
chunk with a deadline that the remaining budget can cover, fingerprints the store and its evidence, and reports
lost processes apart from component crashes."""
import argparse, hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cohort_driver as cd                                              # noqa: E402

SLACK_S, TASK_RESERVE_S, SHUTDOWN_S, MIN_WINDOW_S = 5, 900, 60, 60
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def _beats(xdir, eid):
    p = f"{xdir}/heartbeat/{eid}.jsonl"; ts = []
    if os.path.exists(p):
        for l in open(p, "rb").read().split(b"\n"):
            try:
                ts.append(json.loads(l)["t"])
            except (ValueError, KeyError):
                pass
    return max(ts) if ts else None


def charges(out, budget=86400.0):
    """§2: per execution, the exact charge when it ended itself, an upper bound otherwise; active executions block launch"""
    X = cd.Exec(out); L = X.lines(); own = os.getsid(0)
    ends = {l["exec_id"]: l for l in L if l["event"] == "end"}
    conf = {l["exec_id"]: l for l in L if l["event"] == "confirmed inactive"}
    rows = []
    for s in [l for l in L if l["event"] == "start"]:
        e = s["exec_id"]; hb = _beats(X.dir, e); H = s.get("heartbeat_s", cd.HEARTBEAT_S); base = hb if hb is not None else s["t"]
        if e in ends:
            c, kind = ends[e]["t"] - s["t"], "exact"
        elif e in conf and conf[e]["status"] == "cleaned":
            c, kind = max(base + H + SLACK_S, conf[e]["t"]) - s["t"], "upper bound (cleaned)"
        elif e not in conf and cd.live_members(s, own):
            c, kind = time.time() - s["t"], "active"
        else:
            c, kind = base + H + SLACK_S - s["t"], "upper bound"
        rows.append(dict(exec_id=e, pas=s.get("pas"), start=s["utc"], charge_s=round(c, 3), kind=kind, last_heartbeat=hb))
    used = sum(r["charge_s"] for r in rows)
    return dict(executions=rows, used_s=round(used, 3), budget_s=budget, remaining_s=round(budget - used, 3),
                active=[r["exec_id"] for r in rows if r["kind"] == "active"], upper_bounds=sum(1 for r in rows if r["kind"].startswith("upper")))


def checkpoint(out):
    """§4: SHA-256 of every file of the store and of <out>.exec, except the checkpoint file itself"""
    files = {}
    for root in (out, out.rstrip("/") + ".exec"):
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f)
                if f == "checkpoints.jsonl":
                    continue
                files[os.path.relpath(p, os.path.dirname(out.rstrip("/")))] = sha(p)
    o = dict(t=time.time(), utc=cd.now(), files=dict(sorted(files.items())))
    cd._append(f"{out.rstrip('/')}.exec/checkpoints.jsonl", o)
    return o


def report(out):
    """§2 report: counts per pass by status; crash split into lost process and component crash; time limit split by kind"""
    res = {}
    rd = f"{out}/records"
    for f in sorted(os.listdir(rd)) if os.path.isdir(rd) else []:
        c = dict(completed=0, time_limit={}, crash_lost_process=0, crash_component=0, other={})
        for l in open(f"{rd}/{f}"):
            if not l.strip():
                continue
            ex = json.loads(l)["record"]["execution"]; st, er = ex["status"], ex.get("error") or ""
            if st == "completed":
                c["completed"] += 1
            elif st == "crash":
                c["crash_lost_process" if er.startswith("lost process") else "crash_component"] += 1
            elif st == "time limit":
                k = next((x for x in ("preflight limit", "engine analysis limit", "model budget", "limit") if er.startswith(x)), "other")
                c["time_limit"][k] = c["time_limit"].get(k, 0) + 1
            else:
                c["other"][st] = c["other"].get(st, 0) + 1
        res[f[:-6]] = c
    return res


def launch(a):
    xdir = a.out.rstrip("/") + ".exec"; os.makedirs(xdir, exist_ok=True); sup = f"{xdir}/supervisor.jsonl"
    log = lambda **kw: cd._append(sup, dict(t=time.time(), utc=cd.now(), **kw))
    h = sha(a.bindings)
    if h != a.pin:
        log(event="refused", reason="pin", bindings_sha256=h, pin=a.pin); print(json.dumps(dict(refused="bindings hash differs from the pin", sha256=h))); return 7
    b = charges(a.out, a.budget)
    if b["active"]:
        log(event="refused", reason="active", active=b["active"]); print(json.dumps(dict(refused="previous execution active", active=b["active"]))); return 5
    R = b["remaining_s"]; window = min(a.chunk, R - TASK_RESERVE_S - SHUTDOWN_S)
    if window < MIN_WINDOW_S:
        log(event="refused", reason="budget", remaining_s=R, window_s=window)
        print(json.dumps(dict(refused=f"budget: remaining {R:.0f} s cannot accommodate a task", remaining_s=R))); return 6
    t = time.time(); deadline = t + window
    env = dict(os.environ)
    if not a.allow_qualification_mocks:
        env.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    cmd = [sys.executable, "-I", "-B", os.path.join(HERE, "cohort_driver.py"), "run", "--bindings", a.bindings, "--pass", a.pas, "--out", a.out, "--deadline", repr(deadline)]
    if a.only:
        cmd += ["--only", *a.only]
    os.makedirs(f"{xdir}/chunks", exist_ok=True); clog = f"{xdir}/chunks/{a.pas}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(t))}.txt"
    log(event="launch", pas=a.pas, remaining_s=R, window_s=window, deadline=deadline, launch=t, pin=a.pin, chunk_log=os.path.basename(clog))
    with open(clog, "w") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        rc = p.wait()
    log(event="end", rc=rc)
    ck = checkpoint(a.out)
    print(json.dumps(dict(rc=rc, remaining_before_s=R, window_s=window, deadline=deadline, checkpoint_files=len(ck["files"]))))
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="action", required=True)
    for n in ("budget", "launch", "checkpoint", "report"):
        p = sp.add_parser(n); p.add_argument("--out", required=True)
        if n in ("budget", "launch"):
            p.add_argument("--budget", type=float, default=86400.0)
        if n == "launch":
            p.add_argument("--bindings", required=True); p.add_argument("--pin", required=True)
            p.add_argument("--pass", dest="pas", required=True, choices=["A", "B", "C", "D"])
            p.add_argument("--chunk", type=float, default=2400.0); p.add_argument("--allow-qualification-mocks", action="store_true")
            p.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args(argv)
    if a.action == "budget":
        print(json.dumps(charges(a.out, a.budget), indent=1)); return 0
    if a.action == "checkpoint":
        o = checkpoint(a.out); print(json.dumps(dict(files=len(o["files"])))); return 0
    if a.action == "report":
        print(json.dumps(report(a.out), indent=1)); return 0
    return launch(a)


if __name__ == "__main__":
    sys.exit(main())
