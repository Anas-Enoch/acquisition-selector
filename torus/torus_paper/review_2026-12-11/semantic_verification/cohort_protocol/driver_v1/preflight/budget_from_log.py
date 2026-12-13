#!/usr/bin/env python3
"""budget_from_log.py — cumulative execution-budget accounting for a driver store, from its log only (D7 preflight).
usage: budget_from_log.py RUN_DIR [BUDGET_SECONDS=86400]
A run is counted from its first event ("bindings verified", phase start) to its "run end" or "clean stop".
A run with neither (the driver was killed) is counted to its last logged event and flagged: that is a lower bound, since
the time between the last event and the kill is not in the log. Reads the log; writes nothing."""
import json, sys, time
from calendar import timegm

ts = lambda s: timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def runs(log):
    out, cur = [], None
    for e in log:
        if e["event"] == "bindings verified" and e.get("phase") == "start":
            if cur:
                cur.update(ended=False); out.append(cur)
            cur = dict(start=e["t"], last=e["t"], pas=None, ended=None)
        elif cur:
            cur["last"] = e["t"]
            if e["event"] == "run start":
                cur["pas"] = e.get("pas")
            if e["event"] in ("run end", "clean stop"):
                cur.update(ended=e["event"]); out.append(cur); cur = None
    if cur:
        cur.update(ended=False); out.append(cur)
    for r in out:
        r["seconds"] = ts(r["last"]) - ts(r["start"])
    return out


def main(run_dir, budget=86400):
    log = [json.loads(l) for l in open(f"{run_dir}/log.jsonl") if l.strip()]
    R = runs(log); used = sum(r["seconds"] for r in R)
    by = {}
    for r in R:
        by[r["pas"]] = by.get(r["pas"], 0) + r["seconds"]
    out = dict(runs=len(R), killed_runs=sum(1 for r in R if r["ended"] is False), used_seconds=used, by_pass=by,
               budget_seconds=int(budget), remaining_seconds=int(budget) - used, lower_bound=any(r["ended"] is False for r in R),
               first=R[0]["start"] if R else None, last=R[-1]["last"] if R else None)
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 86400)
