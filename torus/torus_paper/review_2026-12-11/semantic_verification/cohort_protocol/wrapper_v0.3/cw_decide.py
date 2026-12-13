#!/usr/bin/env python3
"""TORUS cohort wrapper v0.3: corrective qualification decision, version 1.0. Written and hashed BEFORE the run of record.

Applies the criterion frozen in CORRECTIVE_EXPECTATIONS_v1.json (field "criterion"), in SAFEGUARD_CONTROLS_S1.json and in its
addendum A1, as listed in SAFEGUARD_CLARIFICATION_S1_2026-12-12.md, section 7, with the named exception of its section 6
(the label in the field `version`). Every condition must hold for PASS; a defect with any mismatch is not qualified; there
is no partial pass. It computes nothing about any model and changes no file of the run except writing
QUALIFICATION_DECISION_v0.3.json. usage: cw_decide.py RUN_DIR"""
import json, os, sys

RUN = sys.argv[1]
R = json.load(open(os.path.join(RUN, "acceptance_results.json")))
FREEZE = "328dc489e732526e8e8d812867c2525d7feb110d8b866cb78f265290fb6e2861"
SUPP = {"COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt": ("eec9fe7e50106af340aa447b19c618f92f1f42ef8b52ec1e578f4f166914a5f1", 20),
        "COHORT_FREEZE_v1.0_SUPPLEMENT_B1.txt": ("a556fbf78bf9e3a260f55848dff31734818228602b8bfeb26e03a6efdcf72844", 45),
        "COHORT_FREEZE_v1.0_SUPPLEMENT_D2.txt": ("fecb0fece6635afa8ab28c35c47ad6fff0b88118b191478e99688140fe39abc8", 42),
        "COHORT_FREEZE_v1.0_SUPPLEMENT_S1.txt": ("192d3cfbdfafd172dc55b542fe26d600b7b7b1bcbe7439c179be286ff03bf1ea", 9),
        "COHORT_FREEZE_v1.0_SUPPLEMENT_S1_A1.txt": ("8795c29e791770e41c642f4af3e7c2391110373cd588a609601e97c976a1df41", 10)}
EXPECTATIONS = dict(regression="534524a6021af5e539e7c12666c8a368f93b8f98d1d6484f34e0f45eafd371a6",
                    branch="85d003460ae373145a389d3ab8a8f8a803a9345397103c2f3ac3d56e4a014e6d",
                    corrective="b007cdf25d87cbe42e460071dd90f40d93c151d6f7cb9f91c2ab216c7f1c4b0d",
                    safeguard_controls="0293c9b7a4985c85cdd2d81dc18cb471c4efac9b96ddc6dc3303c191596ec703",
                    safeguard_controls_addendum="894648d9e8f6fcbe2cb4ce03f5459839aaa5317a800d948ac93fd66d72abecc8",
                    v0_2_results_of_record="2122ad1d8853dfc2305c85949006ec4f96b82b947c189a71f97a03abdded6712")
AUTHORISED = {"FIA6_nonrational": 1, "NC08_witness_closure": 0, "NC11_mixed_rational_nonrational": 1}
ROWS66 = {"matched": 66, "mismatched": 0, "unexecuted": 0}
BRANCHES = ["B1", "B2", "B3", "B4", "B5", "B6", "B7"]
NEW = "cohort wrapper v0.3"
D2_CONTROLS = {"rule W2": 21, "literal reader": 18, "guard": 7}
S1_CONTROLS = {"S1 pair": 22, "S1 build": 5, "S1 engine exponent": 6, "S1 exponent guard": 6, "S1 engine reproduction": 6, "S1 known targets": 19,
               "S1 classifier": 6, "S1 walker": 9}
A1_CONTROLS = {"S1-A1 build": 8, "S1-A1 known value": 6, "S1-A1 known targets": 3}


def get(d, *path):
    for k in path:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


C = {}
I = R.get("integrity", {})
C["integrity before: 57 of 57 freeze entries, none without a copy, no problem"] = (
    I.get("verified") == I.get("total") == 57 and I.get("without_copy") == [] and I.get("problems") == [] and I.get("freeze_manifest") == FREEZE)
C["integrity before: four constituent manifests verify; fixture and harness manifests of record"] = (
    len(I.get("constituent_manifests", [])) == 4 and all(m["bad"] == [] and m["entries"] > 0 for m in I["constituent_manifests"])
    and I.get("fixture_manifest_is_v3_of_record") is True and I.get("harness_manifest_is_of_record") is True)
C["integrity before: supplements E1 (20), B1 (45), D2 (42), S1 (9) and S1-A1 (10) verify and are the frozen ones"] = (
    len(I.get("supplements", [])) == 5 and all(m["bad"] == [] and SUPP.get(m["manifest"]) == (m["sha256"], m["entries"]) for m in I["supplements"]))
C["the expectations, controls and v0.2 results read are the frozen files"] = I.get("expectations") == EXPECTATIONS
C["integrity after: freeze manifest unchanged, no verified entry changed"] = R.get("freeze_manifest_after") == FREEZE and R.get("integrity_after") == []
C["wrapper is v0.3"] = R.get("wrapper") == NEW
C["control: frozen harness reproduces the results of record as data, exit 0, verdict PASSED"] = (
    get(R, "suite_control", "exit") == 0 and get(R, "suite_control", "differences_from_record") == [] and get(R, "suite_control", "verdict") == "PASSED")
cp = os.path.join(RUN, "suite_control_v45", "results_v3.json")
ctrl = json.load(open(cp)) if os.path.isfile(cp) else {}
C["control: mutation and control rows 66 / 0 / 0"] = get(ctrl, "verdict", "mutation_and_control_rows") == ROWS66
S = R.get("suite_adapter_v43", {})
C["engine v4.3 as side T: exit 0, only the differences written down beforehand, both FG14 verdicts as expected"] = (
    "error" not in S and S.get("exit") == 0 and S.get("differences_outside_the_expected_ones") == []
    and len(S.get("l1g_on_affected_files", {})) == 2 and all(v["as_in_expectations_v2"] for v in S["l1g_on_affected_files"].values()))
C["engine v4.3 as side T: mutation and control rows 66 / 0 / 0"] = S.get("mutation_and_control_rows") == ROWS66
rows = get(R, "endpoint_acceptance", "rows") or []
cap = [r for r in rows if r.get("field") == "O-abs.cap" and r.get("model") in AUTHORISED]
C["regression: the 24 rows of erratum E1 carry the corrected expected values"] = len(cap) == 24 and all(r["expected"] == AUTHORISED[r["model"]] for r in cap)
for e in ("v4.3", "v4.5"):
    s = get(R, "endpoint_acceptance", "summary", e) or {}
    C[f"regression, engine {e}: 4,688 of 4,688 compared values as expected, 44 instances"] = (
        s.get("compared") == 4688 and s.get("mismatched") == 0 and s.get("instances") == 44 and sum(1 for r in rows if r.get("engine") == e and r.get("ok") is True) == 4688)
    C[f"regression, engine {e}: change-of-basis invariance and S3 everywhere"] = s.get("basis_invariant") is True and s.get("S3_holds") is True
C["regression: no execution error"] = get(R, "endpoint_acceptance", "errors") == []
V = R.get("regression_against_v0_1", {})
C["regression: every field wrapper v0.1 wrote is unchanged, in all 176 blocks"] = (
    V.get("blocks_in_v0_1") == V.get("blocks_compared") == 176 and V.get("blocks_with_a_difference") == 0)
V2 = R.get("regression_against_v0_2", {})
C["regression: every field wrapper v0.2 wrote is unchanged in all 176 blocks; `branches` gains only the allowed tags; `version` reads the new label (named exception)"] = (
    V2.get("blocks_in_v0_2") == V2.get("blocks_compared") == 176 and V2.get("blocks_with_a_difference") == 0 and V2.get("differences") == [] and V2.get("version_label") == [NEW])
VB = R.get("branch_against_v0_2", {})
C["branch suite: every field wrapper v0.2 wrote is unchanged in all 128 blocks and 40 verification runs, with the same two exceptions"] = (
    VB.get("blocks_in_v0_2") == 128 and VB.get("verification_runs_in_v0_2") == 40 and VB.get("compared") == 168 and VB.get("with_a_difference") == 0
    and VB.get("differences") == [] and VB.get("version_label") == [NEW])
E = R.get("e3", {}); s3 = E.get("summary", {})
C["E3 qualified on fixtures (hash, saturation, coordinate order, dimension zero, no wrapper error)"] = (
    E.get("qualified") is True and s3.get("applicable", 0) > 0 and s3.get("hash_equal") == s3.get("applicable")
    and s3.get("saturation_ok") == s3.get("saturation_tested") and s3.get("order_ok") == s3.get("order_tested")
    and get(E, "controls", "dimension_zero_hash_is_hash_of_empty_list") is True and s3.get("wrapper_errors") == [])
T = R.get("targeted", {}); trows = T.get("rows") or []
for e in ("v4.3", "v4.5"):
    s = get(T, "summary", e) or {}
    C[f"branch suite, engine {e}: 2,332 of 2,332 compared values as expected, 64 blocks"] = (
        s.get("compared") == 2332 and s.get("mismatched") == 0 and s.get("blocks") == 64 and all(r.get("ok") is True for r in trows if r.get("engine") == e))
    C[f"branch suite, engine {e}: change-of-basis invariance and S3 everywhere"] = s.get("basis_invariant") is True and s.get("S3_holds") is True
C["branch suite: no execution error"] = T.get("errors") == []
tag = [r for r in trows if r["field"].startswith("branch ")]
C["branch suite: every required branch tag present and every forbidden tag absent"] = len(tag) > 0 and all(r["ok"] for r in tag)
ver = [r for r in trows if r["field"].startswith("verification")]
C["branch suite: every witness verification as expected"] = len(ver) > 0 and all(r["ok"] for r in ver)
tl = T.get("tally", {})
C["branch suite: tally as expected; a block without interval enters no sum and carries no number"] = (
    tl.get("as_expected") is True and tl.get("sums_equal_without_the_blocks_that_have_no_interval") is True and tl.get("no_interval_rows_carry_no_number") is True)
C["branch suite: its 13 controls of rule W2 as expected"] = T.get("rule_W2_controls_as_expected") is True and len(T.get("rule_W2_controls", [])) == 13
per = {}
for b in BRANCHES:
    v = get(T, "by_branch", b) or {}
    per[b] = dict(compared=v.get("compared"), mismatched=v.get("mismatched"), tag_rows=v.get("tag_rows"), cases=v.get("cases"),
                  qualified=bool((v.get("compared") or 0) > 0 and v.get("mismatched") == 0 and (v.get("tag_rows") or 0) > 0
                                 and not any(x.get("branch") == b for x in T.get("errors") or [])))
    C[f"branch {b}: still qualified (every value, tag and verification of its cases as expected)"] = per[b]["qualified"]
# ---- corrective cases
K = R.get("corrective", {}); krows = K.get("rows") or []
n43 = get(K, "summary", "v4.3", "compared")
for e in ("v4.3", "v4.5"):
    s = get(K, "summary", e) or {}
    C[f"corrective, engine {e}: every compared value as expected, 44 blocks"] = (
        (s.get("compared") or 0) > 0 and s.get("compared") == n43 and s.get("mismatched") == 0 and s.get("blocks") == 44
        and all(r.get("ok") is True for r in krows if r.get("engine") == e))
    C[f"corrective, engine {e}: change-of-basis invariance and S3 everywhere"] = s.get("basis_invariant") is True and s.get("S3_holds") is True
C["corrective: no execution error"] = K.get("errors") == []
ktag = [r for r in krows if r["field"].startswith("branch ")]
C["corrective: every required branch tag present and every forbidden tag absent"] = len(ktag) > 0 and all(r["ok"] for r in ktag)
kver = [r for r in krows if r["field"].startswith("verification")]
C["corrective: every witness verification as expected, negative controls included"] = len(kver) > 0 and all(r["ok"] for r in kver) and len(K.get("verification_outputs", {})) == 24
kfl = [r for r in krows if "free of floating-point numbers" in r["field"]]
C["corrective: the witness records of C2d hold no floating-point number"] = len(kfl) == 16 and all(r["ok"] for r in kfl)
fs = K.get("float_search", {})
C["no floating-point number in anything the wrapper writes on an exact path, in the 464 blocks and runs of the three suites and the probes"] = (
    fs.get("blocks_searched") == 464 and fs.get("blocks_with_a_floating_point_number") == 0 and K.get("floats") == [] and fs.get("blocks_without_provenance_record") == 0)
cs = K.get("controls_summary", {})
for name, n in D2_CONTROLS.items():
    C[f"controls of the corrective expectations, {name}: {n} of {n} as expected"] = cs.get(name) == dict(n=n, not_as_expected=0)
C["controls of safeguard S1: 79 of 79 as expected, list by list"] = all(cs.get(k) == dict(n=n, not_as_expected=0) for k, n in S1_CONTROLS.items())
C["controls of addendum A1: 17 of 17 as expected, list by list"] = all(cs.get(k) == dict(n=n, not_as_expected=0) for k, n in A1_CONTROLS.items())
C["no control outside the frozen lists, none missing"] = set(cs) == set(D2_CONTROLS) | set(S1_CONTROLS) | set(A1_CONTROLS)
ps = get(K, "probes", "summary") or {}
C["probes of addendum A1: the two files as frozen, 8 blocks, every compared value and tag as expected, no error"] = (
    ps.get("blocks") == 8 and (ps.get("compared") or 0) > 0 and ps.get("mismatched") == 0 and ps.get("files_as_frozen") is True and get(K, "probes", "errors") == [])
defect = {}
for b in ("C1", "C2"):
    v = get(K, "by_defect", b) or {}
    defect[b] = dict(compared=v.get("compared"), mismatched=v.get("mismatched"), tag_rows=v.get("tag_rows"), verification_rows=v.get("verification_rows"), cases=v.get("cases"),
                     qualified=bool((v.get("compared") or 0) > 0 and v.get("mismatched") == 0 and (v.get("tag_rows") or 0) > 0 and v.get("errors") == 0))
s1_ok = bool(C["controls of safeguard S1: 79 of 79 as expected, list by list"] and C["controls of addendum A1: 17 of 17 as expected, list by list"]
             and C["probes of addendum A1: the two files as frozen, 8 blocks, every compared value and tag as expected, no error"])
w2_ok = bool(C["controls of the corrective expectations, rule W2: 21 of 21 as expected"])
lit_ok = bool(C["controls of the corrective expectations, literal reader: 18 of 18 as expected"] and C["controls of the corrective expectations, guard: 7 of 7 as expected"])
C["defect C1 (assignments that target a known quantity): qualified, with safeguard S1"] = defect["C1"]["qualified"] and s1_ok
C["defect C2 (exact numerical literals): qualified, with its controls and safeguard S1"] = defect["C2"]["qualified"] and s1_ok and w2_ok and lit_ok and bool(
    C["no floating-point number in anything the wrapper writes on an exact path, in the 464 blocks and runs of the three suites and the probes"])
C["driver's own decision line for the regression suite reads PASS"] = get(R, "decision", "acceptance") == "PASS"

C = {k: bool(v) for k, v in C.items()}
out = dict(decision_script="cw_decide.py (wrapper v0.3) version 1.0",
           criterion="CORRECTIVE_EXPECTATIONS_v1.json, SAFEGUARD_CONTROLS_S1.json and its addendum A1; strict; named exception: the field `version`",
           run_started=R.get("started"), conditions=C, conditions_total=len(C), conditions_met=sum(C.values()), branches=per, defects=defect,
           safeguard_S1_qualified=s1_ok, regression_summary=get(R, "endpoint_acceptance", "summary"), branch_summary=T.get("summary"),
           corrective_summary=K.get("summary"), controls_summary=cs, probes_summary=ps, float_search=fs, e3_counts=s3,
           qualification="PASS" if all(C.values()) else "FAIL")
json.dump(out, open(os.path.join(RUN, "QUALIFICATION_DECISION_v0.3.json"), "w"), indent=1)
for k, v in C.items():
    print("  ok  " if v else "  NOT ", k)
print(f"conditions met: {out['conditions_met']} of {out['conditions_total']}")
print("CORRECTIVE QUALIFICATION:", out["qualification"])
