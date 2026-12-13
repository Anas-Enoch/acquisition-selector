#!/usr/bin/env python3
"""Addendum A1 to the v4.5 acceptance report: the three diagnostics run on the Mac on 11 December 2026.
EXPLORATORY; none of them is an acceptance run. Reads records only. Standard library only.

usage (from the repository root):
  python tests_v4_5/acceptance/diag_mac_compare.py lie/runs OUT.json

Reads   lie/runs/ebi_user_full_v44_derived/torus_results.jsonl   (reference, "October record")
        lie/runs/ebi_user_full_v45/torus_results.jsonl           (full v4.5 run)
        lie/runs/diag_579_v45_alone/torus_results.jsonl          (BIOMD 579, v4.5, one job, 240 s)
        lie/runs/diag_579_v44_alone/torus_results.jsonl          (BIOMD 579, v4.4, one job, 240 s)
        lie/runs/diag_003_v45_alone/torus_results.jsonl          (BIOMD 3,   v4.5, one job, 240 s)
Every key of the first record of a comparison is looked up in the second and compared with ==. Run time (seconds) is
not compared. Keys inside numeric_check, trajectory_check, parse_check and gap are counted as gate outputs."""
import json, sys

RUNS, OUT = sys.argv[1], sys.argv[2]
GATE = {"numeric_check", "trajectory_check", "parse_check", "gap"}


def pick(path, f):
    return [r for r in map(json.loads, open(path)) if r["file"] == f][0]


def walk(x, y, w, out, gate=False):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "seconds":
                continue
            g = gate or k in GATE
            if not isinstance(y, dict) or k not in y:
                out.append((w + [k], ("present", "missing"), g)); continue
            walk(v, y[k], w + [k], out, g)
    elif x != y:
        out.append((w, (repr(x)[:60], repr(y)[:60]), gate))


def leaves(x):
    return sum(leaves(v) for k, v in x.items() if k != "seconds") if isinstance(x, dict) else 1


def compare(x, y):
    out = []; walk(x, y, [], out)
    sub = [o for o in out if not o[2]]; gt = [o for o in out if o[2]]
    return dict(values_compared=leaves(x), other_differences=len(sub),
                other=[[".".join(o[0]), o[1][0], o[1][1]] for o in sub],
                gate_output_differences=len(gt), gate=[[".".join(o[0]), o[1][0], o[1][1]] for o in gt])


F579, F3 = "BIOMD0000000579.xml", "BIOMD0000000003.xml"
ref = RUNS + "/ebi_user_full_v44_derived/torus_results.jsonl"
full = RUNS + "/ebi_user_full_v45/torus_results.jsonl"
a579 = json.loads(open(RUNS + "/diag_579_v45_alone/torus_results.jsonl").readline())
b579 = json.loads(open(RUNS + "/diag_579_v44_alone/torus_results.jsonl").readline())
c3 = json.loads(open(RUNS + "/diag_003_v45_alone/torus_results.jsonl").readline())
t = a579.get("guard_times_ns", {})
R = dict(
    label="EXPLORATORY diagnostics on the Mac, 11 December 2026; not acceptance runs",
    d1_579_v45_alone={k: a579.get(k) for k in ("file", "status", "reason", "timeout_phase", "guard_status", "guard_pairs",
                                                "seconds", "test_hook")},
    d1_guard_interval_s=round((t["ack"] - t["compare_start"]) / 1e9, 3) if t.get("ordered") else None,
    d1_guard_lists_empty=(a579.get("exact_zero_float_nonzero") == [] and a579.get("float_zero_exact_nonzero") == []),
    d2_579_v44_alone=dict(status=b579["status"], seconds=b579["seconds"], seconds_october_record=pick(ref, F579)["seconds"],
                          october_record_to_today=compare(pick(ref, F579), b579),
                          today_to_october_record=compare(b579, pick(ref, F579))),
    d3_003_v45_alone=dict(status=c3["status"], seconds=c3["seconds"], guard_status=c3.get("guard_status"),
                          october_record_to_alone=compare(pick(ref, F3), c3),
                          october_record_to_full_run=compare(pick(ref, F3), pick(full, F3)),
                          alone_to_full_run=compare(c3, pick(full, F3))),
)
json.dump(R, open(OUT, "w"), indent=1)
print(json.dumps(R, indent=1))
