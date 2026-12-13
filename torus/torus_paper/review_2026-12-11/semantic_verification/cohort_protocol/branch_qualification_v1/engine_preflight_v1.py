#!/usr/bin/env python3
"""Fixture-validity check for the branch cases, run BEFORE the expectations are frozen. For each case file it records only
whether the frozen engines v4.3 and v4.5 analyse the file (status) and the NAMES of the unknowns of the exact system.
It does not compute or print the algebra g, and it loads no wrapper. usage: engine_preflight_v1.py CASES_DIR OUT_JSON"""
import importlib.util, json, os, sys
sys.path.insert(0, "/home/claude/semver/v3/harness")
import sv_core as sv
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
spec = importlib.util.spec_from_file_location("exact_census_pf", "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
out = {}
for f in sorted(os.listdir(sys.argv[1])):
    if not f.endswith(".xml"):
        continue
    rec = {}
    for k, (p, h) in ENG.items():
        E = sv.load_engine(p, h, f"pf_{k.replace('.', '')}")
        try:
            md = E.load(os.path.join(sys.argv[1], f)); E.fix_exponents(md)
            S = X.exact_system(E, md, "dynamic")
            rec[k] = dict(status="ok", unknown_names=sorted(S["names"]), parameters=sorted(S["names"][i] for i in S["prow"]), dynamic_species=sorted(md["dyn"]))
        except Exception as e:
            rec[k] = dict(status=f"{type(e).__name__}: {e}"[:200])
    out[f] = rec
json.dump(out, open(sys.argv[2], "w"), indent=1, sort_keys=True)
for f, r in out.items():
    if f.endswith("L3V1.xml"):
        print(f[:-9], "|", r["v4.3"]["status"], r["v4.3"].get("parameters"), r["v4.3"].get("dynamic_species"), "| v4.5 same:", r["v4.3"] == r["v4.5"], "| L2V4 same:", out[f.replace("L3V1", "L2V4")] == r)
