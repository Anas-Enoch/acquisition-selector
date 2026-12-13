#!/usr/bin/env python3
"""Development check: wrapper v0.2 on the targeted cases only (engine v4.3). Not an acceptance run. usage: dev_targeted.py OUT_JSON"""
import importlib.util, json, sys, traceback
sys.path.insert(0, "/home/claude/semver/v3/harness"); sys.path.insert(0, "/home/claude/semver/cohort_wrapper_v0.2")
import sv_core as sv
import cw_targeted as ct, cw_endpoint as ce
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
X = load("/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py", "exact_census_dev")
E = sv.load_engine("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35", "torus_engine_dev43")
B = json.load(open(f"{PROTO}/branch_qualification_v1/BRANCH_EXPECTATIONS_v1.json"))
bad, n, errs = [], 0, []
for name, case in B["cases"].items():
    for level in B["levels"]:
        path = f"{PROTO}/branch_qualification_v1/cases/{name}_{level}.xml"
        for key in ("a", "b"):
            want = case["contracts"][key]; want = case["contracts"]["a"] if isinstance(want, str) else want
            try:
                rows = ct.compare_block(name, case, level, key, want, ce.endpoint(E, X, path, key))
                for spec in case.get("verification", []):
                    rows += ct.compare_verification(name, case, level, key, spec, ce.endpoint(E, X, path, key, supplied_witness=spec))
            except Exception as e:
                errs.append(dict(model=name, level=level, contract=key, error=f"{type(e).__name__}: {e}"[:300], where=traceback.format_exc().strip().splitlines()[-3].strip()[:200])); continue
            n += len(rows); bad += [r for r in rows if not r["ok"]]
json.dump(dict(compared=n, mismatched=bad, errors=errs), open(sys.argv[1], "w"), indent=1, default=str)
print("compared", n, "mismatched", len(bad), "errors", len(errs))
for e in errs[:8]: print("ERROR", e)
for r in bad[:30]: print("MISMATCH", r["model"], r["level"], r["contract"], r["field"], "| expected", r["expected"], "| actual", str(r["actual"])[:150])
