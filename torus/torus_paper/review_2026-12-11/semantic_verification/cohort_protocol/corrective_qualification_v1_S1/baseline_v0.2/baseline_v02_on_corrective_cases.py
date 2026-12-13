#!/usr/bin/env python3
"""Baseline, informative only: wrapper v0.2 (unchanged, hash checked) on the 22 frozen corrective case files, engines v4.3
and v4.5, both contracts. The complete outputs are kept. Values are compared with the frozen corrective expectations v1 and
with the predictions of CORRECTIVE_SPECIFICATION_v0.3.md, section 5, transcribed below by hand. Tags that v0.2 cannot write
are listed apart from the values. Not an acceptance run; no expectation is changed by it.
usage: baseline_v02_on_corrective_cases.py OUT_JSON"""
import hashlib, importlib.util, json, sys, time, traceback
sys.path.insert(0, "/home/claude/semver/v3/harness")
V02 = "/home/claude/semver/cohort_wrapper_v0.2"
sys.path.insert(0, V02)
import sympy as sp
import sv_core as sv
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
CQ = f"{PROTO}/corrective_qualification_v1"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


WRAPPER_SHA = {"cw_endpoint.py": "5f84cd534dd7a10debb7fbcd1278995d5652db5024d2a1ce85605e3e480e4ab7"}
assert sha(f"{V02}/cw_endpoint.py") == WRAPPER_SHA["cw_endpoint.py"], "wrapper v0.2 endpoint is not the file of record"
EXP_SHA = sha(f"{CQ}/CORRECTIVE_EXPECTATIONS_v1.json")
assert EXP_SHA.startswith("b007cdf2"), "corrective expectations are not the frozen file"
import cw_endpoint as ce, cw_targeted as ct
assert ce.__file__.startswith(V02)
X = load("/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py", "exact_census_bl")
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
ENGM = {k: sv.load_engine(p, h, f"torus_engine_bl{k.replace('.', '')}") for k, (p, h) in ENG.items()}
B = json.load(open(f"{CQ}/CORRECTIVE_EXPECTATIONS_v1.json"))

RED, CERT = "demonstrated reduction", "certified compatible"
# Section 5 of the specification, transcribed. "as expected" = every compared value as in the expectations (tags apart).
PRED = {"C1a": dict(a=(CERT, [1, 1]), b=(CERT, [1, 1])), "C1b": dict(a=(CERT, [1, 1]), b=(CERT, [1, 1])),
        "C1c": dict(a="as expected", b="as expected"), "C1d": dict(a=(RED, [1, 1]), b=(RED, [1, 1])),
        "C2a": dict(a=(RED, [0, 0]), b=(RED, [0, 0])), "C2b": dict(a=(RED, [1, 1]), b=(RED, [1, 1])),
        "C2c": dict(a="as expected", b=(RED, [0, 0])), "C2d": dict(a="dim_h [1, 1], witness record in floating point", b="dim_h [1, 1], witness record in floating point"),
        "C2e": dict(a="as expected", b="as expected"), "C2f": dict(a=None, b=None), "C2g": dict(a=(RED, [1, 1]), b=(RED, [1, 1]))}


def floats_in(obj):
    """Strings of a record that sympy reads with a floating-point number in them."""
    found = []
    def go(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                go(v, f"{path}/{k}")
        elif isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                go(v, f"{path}/{i}")
        elif isinstance(o, float):
            found.append((path, repr(o)))
        elif isinstance(o, str):
            try:
                e = sp.sympify(o.split(" = ", 1)[-1])
                if getattr(e, "atoms", None) and e.atoms(sp.Float):
                    found.append((path, o))
            except Exception:
                pass
    go(obj, "")
    return found


res, outputs = {}, {}
for eng in ("v4.3", "v4.5"):
    for name, case in B["cases"].items():
        short = name.split("_", 1)[0]
        for level in B["levels"]:
            path = f"{CQ}/cases/{name}_{level}.xml"
            for key in ("a", "b"):
                want = case["contracts"][key]; want = case["contracts"]["a"] if isinstance(want, str) else want
                k = f"{eng}|{name}_{level}|{key}"
                try:
                    got = ce.endpoint(ENGM[eng], X, path, key)
                    got = json.loads(json.dumps(got, default=str))
                    outputs[k] = got
                    rows = ct.compare_block(name, case, level, key, want, got, tags=True)
                    vrows = []
                    for i, spec in enumerate(case.get("verification", [])):
                        gv = json.loads(json.dumps(ce.endpoint(ENGM[eng], X, path, key, supplied_witness=spec), default=str))
                        outputs[f"{k}|verification {i}"] = gv
                        vrows += ct.compare_verification(name, case, level, key, spec, gv)
                    is_tag = lambda r: r["field"].startswith("branch ") or r["field"] == "interval_defined"
                    val_bad = [dict(field=r["field"], expected=r["expected"], actual=r["actual"]) for r in rows + vrows if not r["ok"] and not is_tag(r)]
                    tag_bad = [dict(field=r["field"], expected=r["expected"], actual=r["actual"]) for r in rows if not r["ok"] and is_tag(r)]
                    fl = floats_in(dict(record=got.get("witness_record"), assignments=[a.get("after_elimination_and_constants") for a in got.get("assignments", [])]))
                    pred = PRED[short][key]
                    if pred is None:
                        verdict = "not predicted"
                    elif pred == "as expected":
                        verdict = "prediction holds" if not val_bad else "PREDICTION FAILS"
                    elif isinstance(pred, str):
                        wfl = floats_in(dict(record=got.get("witness_record")))
                        verdict = "prediction holds" if (got.get("dim_h") == [1, 1] and wfl) else "PREDICTION FAILS"
                    else:
                        verdict = "prediction holds" if (got.get("status") == pred[0] and got.get("dim_h") == pred[1]) else "PREDICTION FAILS"
                    res[k] = dict(status=got.get("status"), reason=got.get("reason"), dim_h=got.get("dim_h"), branches=got.get("branches"),
                                  fallback=got.get("fallback"), witness=got.get("witness"), compared=len(rows) + len(vrows),
                                  value_mismatches=val_bad, tag_mismatches=tag_bad, floating_point_numbers=fl,
                                  frozen_l2c=got.get("frozen_l2c", got.get("frozen_l2c_error")),
                                  predicted=pred, prediction=verdict, expected=dict(status=want["status"], dim_h=want.get("dim_h")))
                except Exception as e:
                    res[k] = dict(error=f"{type(e).__name__}: {e}"[:400], where=traceback.format_exc().strip().splitlines()[-3].strip()[:200],
                                  predicted=PRED[short][key], prediction=("not predicted" if PRED[short][key] is None else "PREDICTION FAILS"))
json.dump(dict(what=__doc__, run=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), wrapper="cohort wrapper v0.2, unchanged",
               wrapper_sha256=WRAPPER_SHA, expectations_sha256=EXP_SHA, engines={k: v[1] for k, v in ENG.items()},
               predictions_transcribed_from="CORRECTIVE_SPECIFICATION_v0.3.md, section 5", results=res, complete_outputs=outputs),
          open(sys.argv[1], "w"), indent=1, default=str)
n_fail = sum(1 for r in res.values() if r["prediction"] == "PREDICTION FAILS")
print("blocks:", len(res), "| errors:", sum(1 for r in res.values() if "error" in r), "| predictions failing:", n_fail,
      "| not predicted:", sum(1 for r in res.values() if r["prediction"] == "not predicted"))
for name in B["cases"]:
    for key in ("a", "b"):
        ks = [f"{e}|{name}_{l}|{key}" for e in ("v4.3", "v4.5") for l in B["levels"]]
        r = res[ks[0]]
        strip = lambda d: {x: y for x, y in d.items() if x not in ("frozen_l2c",)}
        same = all(strip(res[q]) == strip(r) for q in ks)
        if "error" in r:
            line = "ERROR " + r["error"]
        else:
            line = (f"{r['status']} {r['dim_h']} | expected {r['expected']['status']} {r['expected']['dim_h']} | value mismatches {len(r['value_mismatches'])}"
                    f" | floats {len(r['floating_point_numbers'])} | {r['prediction']}")
        print(name.split('_', 1)[0], key, "|", line, "" if same else "[engines or levels differ]")
