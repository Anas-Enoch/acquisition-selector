#!/usr/bin/env python3
"""Baseline, informative only: wrapper v0.1 (unchanged) on the 32 targeted case files, values compared with the frozen branch
expectations v1. Branch tags, cap trace and witness verification do not exist in v0.1 and are not compared. Not an
acceptance run. usage: baseline_v01_on_branch_cases.py OUT_JSON"""
import importlib.util, json, sys, traceback
sys.path.insert(0, "/home/claude/semver/v3/harness"); sys.path.insert(0, "/home/claude/semver/cohort_wrapper_v0.2")
import sv_core as sv
import cw_targeted as ct
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ce1 = load("/home/claude/semver/cohort_wrapper/cw_endpoint.py", "cw_endpoint_v01")
X = load("/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py", "exact_census_bl")
E = sv.load_engine("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35", "torus_engine_bl43")
B = json.load(open(f"{PROTO}/branch_qualification_v1/BRANCH_EXPECTATIONS_v1.json"))
res = {}
for name, case in B["cases"].items():
    for level in B["levels"]:
        for key in ("a", "b"):
            want = case["contracts"][key]; want = case["contracts"]["a"] if isinstance(want, str) else want
            k = f"{name}_{level}|{key}"
            try:
                got = ce1.endpoint(E, X, f"{PROTO}/branch_qualification_v1/cases/{name}_{level}.xml", key)
                rows = ct.compare_block(name, case, level, key, want, got, tags=False)
                res[k] = dict(status=got.get("status"), reason=got.get("reason"), dim_h=got.get("dim_h"), mismatches=[dict(field=r["field"], expected=r["expected"], actual=r["actual"]) for r in rows if not r["ok"]])
            except Exception as e:
                res[k] = dict(error=f"{type(e).__name__}: {e}"[:300], where=traceback.format_exc().strip().splitlines()[-3].strip()[:160])
json.dump(dict(what=__doc__, engine="v4.3", results=res), open(sys.argv[1], "w"), indent=1, default=str)
for name in B["cases"]:
    out = []
    for key in ("a", "b"):
        r = res[f"{name}_L3V1|{key}"]; same = res[f"{name}_L2V4|{key}"] == r
        out.append(f"{key}: " + (("ERROR " + r["error"]) if "error" in r else (f"{r['status']} {r['dim_h']} " + ("as expected" if not r["mismatches"] else "MISMATCH " + ", ".join(m["field"] for m in r["mismatches"])))) + ("" if same else " [levels differ]"))
    print(name, "|", " | ".join(out)[:330])
