#!/usr/bin/env python3
"""Development check, not an acceptance run: wrapper v0.3 on the corrective cases, the function-level controls, and the
outputs of the regression and branch blocks against those of the v0.2 run of record. usage: dev_corrective.py OUT_JSON"""
import importlib.util, json, sys, traceback
sys.path.insert(0, "/home/claude/semver/v3/harness"); sys.path.insert(0, "/home/claude/semver/cohort_wrapper_v0.3")
import sv_core as sv
import cw_targeted as ct, cw_endpoint as ce, cw_exact as cx, cw_controls as cc
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
SV = "/home/claude/semver"
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
X = load("/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py", "exact_census_dev")
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
ENGM = {k: sv.load_engine(p, h, f"torus_engine_dev{k.replace('.', '')}") for k, (p, h) in ENG.items()}
B = json.load(open(f"{PROTO}/corrective_qualification_v1/CORRECTIVE_EXPECTATIONS_v1.json"))
S = json.load(open(f"{PROTO}/corrective_qualification_v1_S1/SAFEGUARD_CONTROLS_S1.json"))
CQ = f"{PROTO}/corrective_qualification_v1/cases"
bad, n, errs = [], 0, []
for eng, E in ENGM.items():
    for name, case in B["cases"].items():
        for level in B["levels"]:
            path = f"{CQ}/{name}_{level}.xml"
            for key in ("a", "b"):
                want = case["contracts"][key]; want = case["contracts"]["a"] if isinstance(want, str) else want
                try:
                    got = ce.endpoint(E, X, path, key)
                    rows = ct.compare_block(name, case, level, key, want, got)
                    for spec in case.get("verification", []):
                        rows += ct.compare_verification(name, case, level, key, spec, ce.endpoint(E, X, path, key, supplied_witness=spec))
                    fl = cx.floats_in({k: v for k, v in json.loads(json.dumps(got, default=str)).items() if k not in ("seconds",)}
                                      | {"assignments": [{k: v for k, v in a.items() if k != "written"} for a in got.get("assignments", [])]})
                    if fl:
                        rows.append(dict(model=name, level=level, contract=key, field="floating-point numbers", expected=[], actual=fl[:3], ok=False))
                except Exception as e:
                    errs.append(dict(engine=eng, model=name, level=level, contract=key, error=f"{type(e).__name__}: {e}"[:300], where=traceback.format_exc().strip().splitlines()[-3].strip()[:200])); continue
                n += len(rows); bad += [dict(r, engine=eng) for r in rows if not r["ok"]]
print("corrective: compared", n, "mismatched", len(bad), "errors", len(errs))
for e in errs[:10]: print("ERROR", e)
for r in bad[:40]: print("MISMATCH", r["engine"], r["model"], r["level"], r["contract"], r["field"], "| expected", str(r["expected"])[:110], "| actual", str(r["actual"])[:170])
SA = json.load(open(f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/SAFEGUARD_CONTROLS_S1_A1.json"))
crow = cc.d2_controls(B) + cc.s1_controls(S, ENGM, lambda c: f"{CQ}/{c}.xml") + cc.s1_controls(SA, ENGM, None, "S1-A1")
for PR in SA["probes"]:
    pcase = PR["case"]
    for eng, E in ENGM.items():
        for key in ("a", "b"):
            want = pcase["contracts"][key]; want = pcase["contracts"]["a"] if isinstance(want, str) else want
            got = ce.endpoint(E, X, f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/{PR['file']}", key)
            bad_ = [r for r in ct.compare_block(PR["file"], pcase, "L3V1", key, want, got) if not r["ok"]]
            for r in bad_: print("PROBE MISMATCH", eng, key, r["field"], r["expected"], str(r["actual"])[:200])
            print("probe", PR["file"][:40], eng, key, got["status"], got["dim_h"], got["branches"], "| mismatches", len(bad_))
print("controls:", len(crow), "not as expected:", sum(1 for r in crow if not r["ok"]))
for r in crow:
    if not r["ok"]: print("CONTROL", r["list"], "|", r["name"], "| expected", r["expected"], "| actual", str(r["actual"])[:260])
# ---- regression and branch blocks against the outputs of the v0.2 run of record
V02 = json.load(open(f"{SV}/cohort_wrapper_v0.2/qualification_run/acceptance_results.json"))
EXP = json.load(open(f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json"))
BEXP = json.load(open(f"{PROTO}/branch_qualification_v1/BRANCH_EXPECTATIONS_v1.json"))
FIXDIR = f"{SV}/v3/fixtures"
def case_path(name, case, level):
    if case["source"] == "fixture set v3":
        return f"{FIXDIR}/files/{name}_{level}.xml"
    return f"{PROTO}/acceptance_v2/cases/{name}_{level}.xml" if case["source"].endswith("v2") else f"{PROTO}/acceptance_v1/cases/{name}_{level}.xml"
ALLOWED = {"literals:exact", "known:argument-substituted"}
def ddiff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a):
            if k == "seconds": continue
            if k not in b: out.append((f"{path}/{k}", "missing")); continue
            if k == "version" and path == "":
                if not (a[k] == "cohort wrapper v0.2" and b[k] == "cohort wrapper v0.3"): out.append((path + "/version", a[k], b[k]))
                continue
            if k == "branches" and path == "":
                if not (set(a[k]) <= set(b[k]) and set(b[k]) - set(a[k]) <= ALLOWED and [x for x in b[k] if x in a[k]] == a[k]): out.append((path + "/branches", a[k], b[k]))
                continue
            ddiff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if not len(a) == len(b): out.append((path, f"length {len(a)} against {len(b)}"))
        else:
            for i, (x, y) in enumerate(zip(a, b)): ddiff(x, y, f"{path}/{i}", out)
    elif not (a == b and type(a) is type(b)):
        out.append((path, a, b))
    return out
diffs, nb, gained = [], 0, {}
for k, old in V02["endpoint_acceptance"]["outputs"].items():
    eng, f, key = k.split("|"); name, level = f.rsplit("_", 1)
    try:
        new = json.loads(json.dumps(ce.endpoint(ENGM[eng], X, case_path(name, EXP["cases"][name], level), key), default=str))
    except Exception as e:
        diffs.append((k, "ERROR", f"{type(e).__name__}: {e}"[:200], traceback.format_exc().strip().splitlines()[-3].strip()[:160])); continue
    nb += 1; d = ddiff(old, new); diffs += [(k,) + tuple(x) for x in d]
    for t in set(new["branches"]) - set(old["branches"]): gained[t] = gained.get(t, 0) + 1
for coll in ("outputs", "verification_outputs"):
    for k, old in V02["targeted"][coll].items():
        parts = k.split("|"); eng, f, key = parts[0], parts[1], parts[2]; name, level = f.rsplit("_", 1)
        path = f"{PROTO}/branch_qualification_v1/cases/{name}_{level}.xml"
        try:
            sw = BEXP["cases"][name]["verification"][int(parts[3])] if coll == "verification_outputs" else None
            new = json.loads(json.dumps(ce.endpoint(ENGM[eng], X, path, key, supplied_witness=sw), default=str))
        except Exception as e:
            diffs.append((k, "ERROR", f"{type(e).__name__}: {e}"[:200], traceback.format_exc().strip().splitlines()[-3].strip()[:160])); continue
        nb += 1; d = ddiff(old, new); diffs += [(k,) + tuple(x) for x in d]
        for t in set(new["branches"]) - set(old["branches"]): gained[t] = gained.get(t, 0) + 1
print("against v0.2 outputs: blocks", nb, "differences", len(diffs), "| tags gained:", gained)
for d in diffs[:40]: print("DIFF", [str(x)[:150] for x in d])
json.dump(dict(corrective=dict(compared=n, mismatched=bad, errors=errs), controls=crow, against_v02=dict(blocks=nb, differences=diffs[:300], gained=gained)), open(sys.argv[1], "w"), indent=1, default=str)
