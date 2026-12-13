#!/usr/bin/env python3
"""Builds cw_accept.py of wrapper v0.3 from the hashed cw_accept.py of wrapper v0.2 by the replacements listed below, each of
which must match exactly once. Sections 0, 1, 2, 3, 3b and 4 are otherwise the v0.2 code.
usage: make_cw_accept_v0_3_from_v0_2.py SRC DST"""
import hashlib, sys

src = open(sys.argv[1]).read()
assert hashlib.sha256(src.encode()).hexdigest().startswith("1c2bce6d"), "source is not cw_accept.py of v0.2"
R = []


def rep(old, new):
    R.append((old, new))


rep('"""TORUS cohort wrapper v0.2 — acceptance driver (branch qualification, owner directive of 2026-12-12).\n',
    '"""TORUS cohort wrapper v0.3 — acceptance driver (corrective qualification, owner directive "D2 Corrective Specification\n'
    'Approval" of 2026-12-12). It is the v0.2 driver, of which the text below is the description, with: the supplementary\n'
    'manifests D2, S1 and S1-A1 added to the integrity checks; the regression and branch outputs compared field by field with\n'
    'those of the v0.2 run of record; section 3c, the eleven corrective cases against the frozen corrective expectations v1,\n'
    'the function-level controls of those expectations and of safeguard S1 with its addendum, the two probe files, and a\n'
    'search for floating-point numbers in everything the wrapper writes.\n\n'
    '--- description of the v0.2 driver ---\n'
    'TORUS cohort wrapper v0.2 — acceptance driver (branch qualification, owner directive of 2026-12-12).\n')
rep("import cw_endpoint as ce\n", "import cw_endpoint as ce\nimport cw_exact as cx\n")
rep('''V01_RESULTS = f"{PROTO}/wrapper_v0.1_E1/corrective_run/acceptance_results.json"
T0 = time.time()
RES = dict(wrapper="cohort wrapper v0.2", started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), timings={})
''', '''V01_RESULTS = f"{PROTO}/wrapper_v0.1_E1/corrective_run/acceptance_results.json"
V02_RESULTS = f"{PROTO}/wrapper_v0.2/qualification_run/acceptance_results.json"
CEXPECT = f"{PROTO}/corrective_qualification_v1/CORRECTIVE_EXPECTATIONS_v1.json"
SCTRL = f"{PROTO}/corrective_qualification_v1_S1/SAFEGUARD_CONTROLS_S1.json"
SACTRL = f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/SAFEGUARD_CONTROLS_S1_A1.json"
CQ = f"{PROTO}/corrective_qualification_v1/cases"
T0 = time.time()
RES = dict(wrapper="cohort wrapper v0.3", started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), timings={})
''')
rep('''integ["supplements"] = [check_supplement(f"{PROTO}/COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt"), check_supplement(f"{PROTO}/COHORT_FREEZE_v1.0_SUPPLEMENT_B1.txt")]
''', '''integ["supplements"] = [check_supplement(f"{PROTO}/COHORT_FREEZE_v1.0_SUPPLEMENT_{s_}.txt") for s_ in ("E1", "B1", "D2", "S1", "S1_A1")]
''')
rep('''integ["expectations"] = dict(regression=sha(EXPECT), branch=sha(BEXPECT))
''', '''integ["expectations"] = dict(regression=sha(EXPECT), branch=sha(BEXPECT), corrective=sha(CEXPECT), safeguard_controls=sha(SCTRL),
                            safeguard_controls_addendum=sha(SACTRL), v0_2_results_of_record=sha(V02_RESULTS))
''')

# ---- outputs against the v0.2 run of record (frozen criterion, with the named exception of S1 section 6)
rep('''# ------------------------------------------------------------------------------------------- 3b. targeted branch cases
t = time.time()
import cw_targeted as ct, cw_aggregate as ca
''', '''# ---- outputs of v0.3 against those of the v0.2 run of record: every field v0.2 wrote; `seconds` is a clock; `version` must
# change from the old label to the new one; `branches` may only gain the two tags the frozen criterion allows, order kept.
ALLOWED_GAIN = {"literals:exact", "known:argument-substituted"}


def diff_v02(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a):
            if k == "seconds":
                continue
            if k not in b:
                out.append((f"{path}/{k}", "missing in v0.3")); continue
            if path == "" and k == "version":
                if not (a[k] == "cohort wrapper v0.2" and b[k] == "cohort wrapper v0.3"):
                    out.append(("/version", a[k], b[k]))
                continue
            if path == "" and k == "branches":
                if not (set(b[k]) - set(a[k]) <= ALLOWED_GAIN and [x for x in b[k] if x not in ALLOWED_GAIN or x in a[k]] == a[k]):
                    out.append(("/branches", a[k], b[k]))
                continue
            diff_v02(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if not len(a) == len(b):
            out.append((path, f"length {len(a)} against {len(b)}"))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                diff_v02(x, y, f"{path}/{i}", out)
    elif not (a == b and type(a) is type(b)):
        out.append((path, a, b))
    return out


def as_data(o):
    return json.loads(json.dumps(o, default=str))


V02 = json.load(open(V02_RESULTS))
v02r = V02["endpoint_acceptance"]["outputs"]
vd2 = {k: diff_v02(v02r[k], as_data(ACC["outputs"][k])) for k in v02r if k in ACC["outputs"]}
RES["regression_against_v0_2"] = dict(
    v0_2_results=sha(V02_RESULTS), blocks_in_v0_2=len(v02r), blocks_compared=len(vd2), blocks_with_a_difference=sum(1 for d_ in vd2.values() if d_),
    differences=[[k] + list(x) for k, d_ in vd2.items() for x in d_][:200],
    version_label=sorted({o.get("version") for o in ACC["outputs"].values()}),
    tags_gained={t_: sum(1 for k in vd2 if t_ in ACC["outputs"][k]["branches"] and t_ not in v02r[k]["branches"]) for t_ in sorted(ALLOWED_GAIN)},
    note="every field v0.2 wrote; `seconds` not compared; `version` must read the new label; `branches` may gain only the two allowed tags")

# ------------------------------------------------------------------------------------------- 3b. targeted branch cases
t = time.time()
import cw_targeted as ct, cw_aggregate as ca
''')
rep('''RES["targeted"] = TG; tick("targeted_branch_cases", t)
''', '''RES["targeted"] = TG; tick("targeted_branch_cases", t)
v02t = dict(V02["targeted"]["outputs"]); v02t.update({"verification|" + k: v for k, v in V02["targeted"]["verification_outputs"].items()})
newt = dict(TG["outputs"]); newt.update({"verification|" + k: v for k, v in TG["verification_outputs"].items()})
vdt = {k: diff_v02(v02t[k], as_data(newt[k])) for k in v02t if k in newt}
RES["branch_against_v0_2"] = dict(blocks_in_v0_2=len(V02["targeted"]["outputs"]), verification_runs_in_v0_2=len(V02["targeted"]["verification_outputs"]),
                                  compared=len(vdt), with_a_difference=sum(1 for d_ in vdt.values() if d_),
                                  differences=[[k] + list(x) for k, d_ in vdt.items() for x in d_][:200],
                                  version_label=sorted({o.get("version") for o in newt.values()}))

# ----------------------------------------------------------------------- 3c. corrective cases, controls, probes (v0.3)
t = time.time()
import cw_controls as cc
CEXP = json.load(open(CEXPECT)); SC = json.load(open(SCTRL)); SA = json.load(open(SACTRL))
SKIP_KEYS = {"seconds", "frozen_l2c", "frozen_l2c_error", "file", "version"}


def exact_part(o):
    """Everything the wrapper writes for a block except clock, label, file name, the frozen harness's own answer, and the
    field `written` (libSBML's print of the source, kept from v0.2 for the reader; not an exact path)."""
    d = {k: v for k, v in as_data(o).items() if k not in SKIP_KEYS}
    d["assignments"] = [{k: v for k, v in a.items() if not k == "written"} for a in d.get("assignments", [])]
    return d


CR = dict(rows=[], outputs={}, verification_outputs={}, errors=[], floats=[])
for eng in ("v4.3", "v4.5"):
    for name, case in CEXP["cases"].items():
        for level in CEXP["levels"]:
            path = f"{CQ}/{name}_{level}.xml"
            for key in ("a", "b"):
                want = case["contracts"][key]
                if isinstance(want, str):
                    want = case["contracts"]["a"]
                base = dict(engine=eng, model=name, branch=case["branch"], level=level, contract=key)
                try:
                    got = ce.endpoint(ENGM[eng], X, path, key)
                except Exception as e:
                    CR["errors"].append(dict(base, error=f"{type(e).__name__}: {e}"[:400]))
                    CR["rows"].append(dict(base, field="(execution)", expected="a result", actual=type(e).__name__, ok=False)); continue
                CR["outputs"][f"{eng}|{name}_{level}|{key}"] = got
                rows = ct.compare_block(name, case, level, key, want, got)
                if case.get("witness_values_exact"):
                    fl = cx.floats_in(as_data(got.get("witness_record")))
                    rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field="witness record free of floating-point numbers",
                                     expected=[], actual=fl[:5], ok=(not fl and got.get("witness_record") is not None)))
                for i, spec in enumerate(case.get("verification", [])):
                    try:
                        gv = ce.endpoint(ENGM[eng], X, path, key, supplied_witness=spec)
                    except Exception as e:
                        CR["errors"].append(dict(base, verification=spec["name"], error=f"{type(e).__name__}: {e}"[:400]))
                        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field=f"verification [{spec['name']}]: (execution)",
                                         expected="a result", actual=type(e).__name__, ok=False)); continue
                    CR["verification_outputs"][f"{eng}|{name}_{level}|{key}|{i}"] = gv
                    rows += ct.compare_verification(name, case, level, key, spec, gv)
                    if case.get("witness_values_exact") and spec["expect"]["verified"]:
                        fl = cx.floats_in(as_data(gv.get("witness_record")))
                        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key,
                                         field=f"verification [{spec['name']}]: witness record free of floating-point numbers", expected=[], actual=fl[:5],
                                         ok=(not fl and gv.get("witness_record") is not None)))
                for r in rows:
                    r["engine"] = eng; CR["rows"].append(r)
CR["summary"] = {eng: dict(compared=sum(1 for r in CR["rows"] if r["engine"] == eng), mismatched=sum(1 for r in CR["rows"] if r["engine"] == eng and not r["ok"]),
                           blocks=sum(1 for k in CR["outputs"] if k.startswith(eng)),
                           basis_invariant=all(o.get("basis_invariant", True) for k, o in CR["outputs"].items() if k.startswith(eng)),
                           S3_holds=all(rg["S3_check"] for k, o in CR["outputs"].items() if k.startswith(eng) for rg in o.get("regimes", {}).values()))
                 for eng in ("v4.3", "v4.5")}
CR["by_defect"] = {b: dict(compared=sum(1 for r in CR["rows"] if r["branch"] == b), mismatched=sum(1 for r in CR["rows"] if r["branch"] == b and not r["ok"]),
                           tag_rows=sum(1 for r in CR["rows"] if r["branch"] == b and r["field"].startswith("branch ")),
                           verification_rows=sum(1 for r in CR["rows"] if r["branch"] == b and r["field"].startswith("verification")),
                           errors=sum(1 for e_ in CR["errors"] if e_["branch"] == b),
                           cases=sorted(n for n, c in CEXP["cases"].items() if c["branch"] == b))
                   for b in ("C1", "C2")}
CR["results_by_case"] = {f"{n.split('_', 1)[0]}|{k_}": sorted({json.dumps([o.get("status"), o.get("dim_h"), o.get("reason"), sorted(o.get("fallback") or []), o.get("branches")])
                                                              for kk, o in CR["outputs"].items() if kk.split("|")[1].startswith(n) and kk.endswith("|" + k_)})
                         for n in CEXP["cases"] for k_ in ("a", "b")}
# function-level controls: those of the corrective expectations, of S1 and of its addendum
CR["controls"] = (cc.d2_controls(CEXP) + cc.s1_controls(SC, ENGM, lambda c: f"{CQ}/{c}.xml", "S1") + cc.s1_controls(SA, ENGM, None, "S1-A1"))
CR["controls_summary"] = {l_: dict(n=sum(1 for r in CR["controls"] if r["list"] == l_), not_as_expected=sum(1 for r in CR["controls"] if r["list"] == l_ and not r["ok"]))
                          for l_ in sorted({r["list"] for r in CR["controls"]})}
# probe files of the addendum
PRB = dict(rows=[], outputs={}, errors=[], files=[])
for pr in SA["probes"]:
    ppath = f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/{pr['file']}"
    PRB["files"].append(dict(file=pr["file"], sha256=sha(ppath), as_frozen=sha(ppath) == pr["sha256"]))
    pcase = pr["case"]
    for eng in ("v4.3", "v4.5"):
        for key in ("a", "b"):
            want = pcase["contracts"][key]
            if isinstance(want, str):
                want = pcase["contracts"]["a"]
            try:
                got = ce.endpoint(ENGM[eng], X, ppath, key)
            except Exception as e:
                PRB["errors"].append(dict(engine=eng, file=pr["file"], contract=key, error=f"{type(e).__name__}: {e}"[:400])); continue
            PRB["outputs"][f"{eng}|{pr['file']}|{key}"] = got
            for r in ct.compare_block(pr["file"][:-4], pcase, "L3V1", key, want, got):
                r["engine"] = eng; PRB["rows"].append(r)
PRB["summary"] = dict(blocks=len(PRB["outputs"]), compared=len(PRB["rows"]), mismatched=sum(1 for r in PRB["rows"] if not r["ok"]),
                      files_as_frozen=all(f_["as_frozen"] for f_ in PRB["files"]))
CR["probes"] = PRB
# no floating-point number in anything the wrapper writes on an exact path, in any block of the three suites and the probes
allout = {"regression|" + k: v for k, v in ACC["outputs"].items()}
allout.update({"branch|" + k: v for k, v in TG["outputs"].items()}); allout.update({"branch verification|" + k: v for k, v in TG["verification_outputs"].items()})
allout.update({"corrective|" + k: v for k, v in CR["outputs"].items()}); allout.update({"corrective verification|" + k: v for k, v in CR["verification_outputs"].items()})
allout.update({"probe|" + k: v for k, v in PRB["outputs"].items()})
for k, o in allout.items():
    fl = cx.floats_in(exact_part(o))
    if fl:
        CR["floats"].append(dict(block=k, places=fl[:5]))
CR["float_search"] = dict(blocks_searched=len(allout), blocks_with_a_floating_point_number=len(CR["floats"]),
                          provenance={s_: sum(1 for o in allout.values() if (o.get("exact_provenance") or {}).get("status") == s_)
                                      for s_ in ("exact", "unavailable", "no initial assignment")},
                          blocks_without_provenance_record=sum(1 for o in allout.values() if "exact_provenance" not in o))
RES["corrective"] = CR; tick("corrective_cases_controls_probes", t)
''')
rep('''print("supplements:", [(m["manifest"], m["sha256"][:8], m["entries"], len(m["bad"])) for m in integ["supplements"]])''',
    '''print("supplements:", [(m["manifest"], m["sha256"][:8], m["entries"], len(m["bad"])) for m in integ["supplements"]])
print("against v0.2, regression blocks:", RES["regression_against_v0_2"]["blocks_compared"], "compared,", RES["regression_against_v0_2"]["blocks_with_a_difference"],
      "with a difference; labels", RES["regression_against_v0_2"]["version_label"], "; tags gained", RES["regression_against_v0_2"]["tags_gained"])
print("against v0.2, branch blocks and verification runs:", RES["branch_against_v0_2"]["compared"], "compared,", RES["branch_against_v0_2"]["with_a_difference"], "with a difference")
print("corrective:", CR["summary"], "errors:", len(CR["errors"]), "| by defect:", {b: (v["compared"], v["mismatched"]) for b, v in CR["by_defect"].items()})
for r in CR["rows"]:
    if not r["ok"]:
        print("  CORRECTIVE MISMATCH", r["engine"], r["model"], r["level"], r["contract"], r["field"], "| expected", str(r["expected"])[:120], "| actual", str(r["actual"])[:200])
print("controls:", CR["controls_summary"])
for r in CR["controls"]:
    if not r["ok"]:
        print("  CONTROL NOT AS EXPECTED", r["list"], "|", r["name"], "| expected", r["expected"], "| actual", str(r["actual"])[:200])
print("probes:", PRB["summary"], "errors:", len(PRB["errors"]))
for r in PRB["rows"]:
    if not r["ok"]:
        print("  PROBE MISMATCH", r["engine"], r["model"], r["contract"], r["field"], "| expected", str(r["expected"])[:120], "| actual", str(r["actual"])[:200])
print("floating-point search:", CR["float_search"])
for f_ in CR["floats"][:10]:
    print("  FLOAT", f_)''')

out = src
for old, new in R:
    assert out.count(old) == 1, f"replacement does not match exactly once: {old[:70]!r}"
    out = out.replace(old, new)
open(sys.argv[2], "w").write(out)
print("replacements:", len(R), "| sha256:", hashlib.sha256(out.encode()).hexdigest())
