#!/usr/bin/env python3
"""Input building for the aggregation qualification, not a qualification of the wrapper. Runs the frozen wrapper v0.3
(hash checked, unchanged) on two qualified fixture files of set v3 that have no initial assignment, both engines, both
contracts, and writes the outputs verbatim. They are the only endpoint payloads of the synthetic population that are not
outputs of the v0.3 run of record: that run held no model without an initial assignment.
usage: make_noia_payloads_v1.py OUT_JSON"""
import hashlib, importlib.util, json, sys
W = "/home/claude/semver/cohort_wrapper_v0.3"
sys.path.insert(0, "/home/claude/semver/v3/harness"); sys.path.insert(0, W)
import sv_core as sv
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
want = dict(l.split()[::-1] for l in open(f"{W}/WRAPPER_v0.3.sha256").read().splitlines()[1:])
assert all(sha(f"{W}/{f}") == h for f, h in want.items()), "wrapper v0.3 is not the frozen one"
import cw_endpoint as ce
assert ce.__file__.startswith(W)
spec = importlib.util.spec_from_file_location("exact_census_np", "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
FIX = "/home/claude/semver/v3/fixtures"
files = ["F01_assembly_volume_L3V1.xml", "F11_mm_cancel_L3V1.xml"]
man = {n.strip().lstrip("./"): h for h, n in (l.split(None, 1) for l in open(f"{FIX}/FIXTURES_v3.sha256") if l.strip() and not l.startswith(("TORUS", "#", "hashed")))}
out = dict(what=__doc__, wrapper_sha256=want, fixture_sha256={f: sha(f"{FIX}/files/{f}") for f in files}, outputs={})
for f in files:
    assert man.get(f"files/{f}") == out["fixture_sha256"][f], f"{f} is not the frozen fixture"
for k, (p, h) in ENG.items():
    E = sv.load_engine(p, h, f"torus_engine_np{k.replace('.', '')}")
    for f in files:
        for c in ("a", "b"):
            out["outputs"][f"{k}|{f[:-4]}|{c}"] = json.loads(json.dumps(ce.endpoint(E, X, f"{FIX}/files/{f}", c), default=str))
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, o in out["outputs"].items():
    print(k, o["status"], o.get("reason"), o["dim_h"], o["regimes"]["O-alg/O-rel"]["R"], o["regimes"]["O-abs"]["R"], o["exact_provenance"], o["branches"])
