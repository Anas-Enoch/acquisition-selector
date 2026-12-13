#!/usr/bin/env python3
"""Field-by-field comparison of two acceptance_results.json files (clock fields left out). Written after the corrective
run; reads results only. usage: compare_runs_E1.py FAILED_RESULTS CORRECTIVE_RESULTS OUT_JSON"""
import collections, hashlib, json, sys

SKIP = {"seconds", "started", "finished", "timings", "peak_rss_mb", "children_peak_rss_mb"}
fa, fb, fo = sys.argv[1:4]
A, B = json.load(open(fa)), json.load(open(fb))
out = []


def diff(a, b, p=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in SKIP:
                continue
            if k not in a or k not in b:
                out.append(dict(path=f"{p}/{k}", note="present on one side only")); continue
            diff(a[k], b[k], f"{p}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(dict(path=p, note=f"length {len(a)} against {len(b)}")); return
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{p}/{i}")
    elif a != b or type(a) is not type(b):
        out.append(dict(path=p, failed_run=a, corrective_run=b))


diff(A, B)
kind = collections.Counter()
for o in out:
    p = o["path"]
    kind["/endpoint_acceptance/rows/*/" + p.rsplit("/", 1)[1] if p.startswith("/endpoint_acceptance/rows/") else p] += 1
rows = sorted({int(o["path"].split("/")[3]) for o in out if o["path"].startswith("/endpoint_acceptance/rows/")})
R = B["endpoint_acceptance"]["rows"]
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
rec = dict(failed_run=dict(file=fa, sha256=sha(fa)), corrective_run=dict(file=fb, sha256=sha(fb)), fields_left_out=sorted(SKIP),
           differences_by_field=dict(sorted(kind.items())), differences_total=len(out), endpoint_rows_touched=len(rows),
           rows_touched=[dict(engine=R[i]["engine"], model=R[i]["model"], level=R[i]["level"], contract=R[i]["contract"], field=R[i]["field"],
                              expected_in_failed_run=A["endpoint_acceptance"]["rows"][i]["expected"], expected_in_corrective_run=R[i]["expected"],
                              actual=R[i]["actual"], actual_same_in_both_runs=A["endpoint_acceptance"]["rows"][i]["actual"] == R[i]["actual"]) for i in rows],
           wrapper_outputs_identical=not any(o["path"].startswith("/endpoint_acceptance/outputs") for o in out),
           differences_outside_rows=[o for o in out if not o["path"].startswith("/endpoint_acceptance/rows/")])
json.dump(rec, open(fo, "w"), indent=1)
print(json.dumps({k: rec[k] for k in ("differences_by_field", "differences_total", "endpoint_rows_touched", "wrapper_outputs_identical")}, indent=1))
print("actual values the same in both runs for every touched row:", all(r["actual_same_in_both_runs"] for r in rec["rows_touched"]))
