#!/usr/bin/env python3
"""Fixture set v3 (amendment A3): every file of fixture set v2 unchanged, plus expected_v3.json and mutations_v3.json.
usage: build_fixtures_v3.py V2_FIXTURE_DIR OUTDIR"""
import hashlib, json, os, shutil, sys
V2, OUT = sys.argv[1], sys.argv[2]
HV2 = "8549f2c582c4d302b07a8a9d595d45529ae5574288b297f91855a4547d032a16"
man = os.path.join(V2, "FIXTURES_v2.sha256")
if not hashlib.sha256(open(man, "rb").read()).hexdigest() == HV2:
    sys.exit("not the hashed v2 manifest")
os.makedirs(os.path.join(OUT, "files"), exist_ok=True)
for line in open(man):
    h, name = line.split(); src = os.path.join(V2, name)
    if not hashlib.sha256(open(src, "rb").read()).hexdigest() == h:
        sys.exit(f"v2 file changed: {name}")
    dst = os.path.join(OUT, "v2_copy" if not name.startswith("./files/") else "", name)
    if name.startswith("./files/"):
        shutil.copyfile(src, os.path.join(OUT, "files", os.path.basename(name)))
shutil.copyfile(man, os.path.join(OUT, "FIXTURES_v2.sha256"))
E = json.load(open(os.path.join(V2, "files", "expected_v2.json")))
w = E["fixtures"]["FIA6_nonrational"]["expected"]["l2c"]
w.pop("witness_required", None)
w.update(true_dimension_interval=[0, 1], interval_from_weight_conditions=[0, 2], exact_witness_required=True,
         exact_witness_direction=dict(zero_weight=["p1"], nonzero_weight=["p2"]),
         numerical_observation="reported, never changes an interval")
for fid, f in E["fixtures"].items():                 # A3 section 3: the weight-condition interval of every L2-C fixture
    l = f["expected"].get("l2c")
    if l is not None and "interval_from_weight_conditions" not in l:
        l["interval_from_weight_conditions"] = [l["compatible"], l["compatible"]]     # every relation rational: exact
json.dump(E, open(os.path.join(OUT, "files", "expected_v3.json"), "w"), indent=1, sort_keys=True)
M = json.load(open(os.path.join(V2, "files", "mutations_v2.json")))
for c in M["controls"]:
    if c["n"] == "C-O1c":
        c["what"] = "side T's rate of r1 x (1 + 1e-4); T_r x 1e12 (A3: T_r enters no acceptance decision)"
        c["required"] = {"L1-C": "FAIL", "invariance of R1-R2": "unchanged", "block verdicts without the T_r inflation": "unchanged"}
json.dump(M, open(os.path.join(OUT, "files", "mutations_v3.json"), "w"), indent=1)
print("ok")
