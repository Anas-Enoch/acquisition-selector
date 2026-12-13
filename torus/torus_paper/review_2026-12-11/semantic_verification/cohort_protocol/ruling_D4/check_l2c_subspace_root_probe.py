#!/usr/bin/env python3
"""Read-only check of one sentence of addendum A1, section 2: "Frozen L2-C, contract b: demonstrated reduction [1, 1], on
the wrong subspace (it holds p2 fixed)". That sentence was derived by hand, not read from L2-C's output. This script calls
the frozen L2-C block, unchanged, on the frozen probe file and records the parameters its compatible subspace moves
(support_compatible). The true algebra is span(m1 + m2), which moves p1 and p2. No wrapper is run.
usage: check_l2c_subspace_root_probe.py OUT_JSON"""
import hashlib, importlib.util, json, sys
sys.path.insert(0, "/home/claude/semver/v3/harness")
import sv_core as sv, sv_contract as sc
P = "/mnt/user-data/outputs/torus_cohort_protocol/corrective_qualification_v1_S1/addendum_A1/PROBE_root_degree_one_L3V1.xml"
assert hashlib.sha256(open(P, "rb").read()).hexdigest() == "33835005ecabf808d87cf3c9f60fca444c5f734d1adfaf28ea0fd47722af722d"
spec = importlib.util.spec_from_file_location("exact_census_ck", "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
out = {}
for k, (p, h) in ENG.items():
    E = sv.load_engine(p, h, f"torus_engine_ck{k.replace('.', '')}")
    info = sv.sbml_info(P)
    for c in ("a", "b"):
        md = E.load(P); E.fix_exponents(md)
        r = sc.l2c(E, X, md, info, variant=c)
        out[f"{k}|{c}"] = {f: r.get(f) for f in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible", "status", "true_dimension_interval")}
json.dump(dict(what=__doc__, results=out), open(sys.argv[1], "w"), indent=1, default=str)
for k, v in out.items():
    print(k, v)
