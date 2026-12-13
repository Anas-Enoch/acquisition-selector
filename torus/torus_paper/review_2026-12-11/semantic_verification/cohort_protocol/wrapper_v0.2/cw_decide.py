#!/usr/bin/env python3
"""TORUS cohort wrapper v0.2: branch qualification decision, version 1.0. Written and hashed BEFORE the run of record.

Applies the criterion frozen in BRANCH_EXPECTATIONS_v1.json (field "criterion") to the results of one run. Every condition
must hold for PASS; a branch with any mismatch is not qualified; there is no partial pass. It computes nothing about any
model and changes no file of the run except writing QUALIFICATION_DECISION_v0.2.json. usage: cw_decide.py RUN_DIR"""
import json, os, sys

RUN = sys.argv[1]
R = json.load(open(os.path.join(RUN, "acceptance_results.json")))
FREEZE = "328dc489e732526e8e8d812867c2525d7feb110d8b866cb78f265290fb6e2861"
SUPP = {"COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt": ("eec9fe7e50106af340aa447b19c618f92f1f42ef8b52ec1e578f4f166914a5f1", 20),
        "COHORT_FREEZE_v1.0_SUPPLEMENT_B1.txt": ("a556fbf78bf9e3a260f55848dff31734818228602b8bfeb26e03a6efdcf72844", 45)}
EXP_REGRESSION = "534524a6021af5e539e7c12666c8a368f93b8f98d1d6484f34e0f45eafd371a6"
EXP_BRANCH = "85d003460ae373145a389d3ab8a8f8a803a9345397103c2f3ac3d56e4a014e6d"
AUTHORISED = {"FIA6_nonrational": 1, "NC08_witness_closure": 0, "NC11_mixed_rational_nonrational": 1}
ROWS66 = {"matched": 66, "mismatched": 0, "unexecuted": 0}
BRANCHES = ["B1", "B2", "B3", "B4", "B5", "B6", "B7"]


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
C["integrity before: supplements E1 (20) and B1 (45) verify and are the frozen ones"] = (
    len(I.get("supplements", [])) == 2 and all(m["bad"] == [] and SUPP.get(m["manifest"]) == (m["sha256"], m["entries"]) for m in I["supplements"]))
C["the expectations read are the frozen ones (regression: v2 with E1; branch: v1)"] = I.get("expectations") == dict(regression=EXP_REGRESSION, branch=EXP_BRANCH)
C["integrity after: freeze manifest unchanged, no verified entry changed"] = R.get("freeze_manifest_after") == FREEZE and R.get("integrity_after") == []
C["wrapper is v0.2"] = R.get("wrapper") == "cohort wrapper v0.2"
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
C["regression: every field wrapper v0.1 wrote is unchanged in v0.2, in all 176 blocks"] = (
    V.get("blocks_in_v0_1") == V.get("blocks_compared") == 176 and V.get("blocks_with_a_difference") == 0)
E = R.get("e3", {}); s3 = E.get("summary", {})
C["E3 qualified on fixtures (hash, saturation, coordinate order, dimension zero, no wrapper error)"] = (
    E.get("qualified") is True and s3.get("applicable", 0) > 0 and s3.get("hash_equal") == s3.get("applicable")
    and s3.get("saturation_ok") == s3.get("saturation_tested") and s3.get("order_ok") == s3.get("order_tested")
    and get(E, "controls", "dimension_zero_hash_is_hash_of_empty_list") is True and s3.get("wrapper_errors") == [])
T = R.get("targeted", {}); trows = T.get("rows") or []
n43 = get(T, "summary", "v4.3", "compared")
for e in ("v4.3", "v4.5"):
    s = get(T, "summary", e) or {}
    C[f"targeted, engine {e}: every compared value as expected, 64 blocks"] = (
        (s.get("compared") or 0) > 0 and s.get("compared") == n43 and s.get("mismatched") == 0 and s.get("blocks") == 64
        and all(r.get("ok") is True for r in trows if r.get("engine") == e))
    C[f"targeted, engine {e}: change-of-basis invariance and S3 everywhere"] = s.get("basis_invariant") is True and s.get("S3_holds") is True
C["targeted: no execution error"] = T.get("errors") == []
tag = [r for r in trows if r["field"].startswith("branch ")]
C["targeted: every required branch tag present and every forbidden tag absent"] = len(tag) > 0 and all(r["ok"] for r in tag)
ver = [r for r in trows if r["field"].startswith("verification")]
C["targeted: every witness verification as expected, negative and second-branch controls included"] = len(ver) > 0 and all(r["ok"] for r in ver)
tl = T.get("tally", {})
C["targeted: tally as expected; a block without interval enters no sum and carries no number"] = (
    tl.get("as_expected") is True and tl.get("sums_equal_without_the_blocks_that_have_no_interval") is True and tl.get("no_interval_rows_carry_no_number") is True)
C["targeted: controls of rule W2 as expected"] = T.get("rule_W2_controls_as_expected") is True and len(T.get("rule_W2_controls", [])) > 0
per = {}
for b in BRANCHES:
    v = get(T, "by_branch", b) or {}
    per[b] = dict(compared=v.get("compared"), mismatched=v.get("mismatched"), tag_rows=v.get("tag_rows"), cases=v.get("cases"),
                  qualified=bool((v.get("compared") or 0) > 0 and v.get("mismatched") == 0 and (v.get("tag_rows") or 0) > 0
                                 and not any(x.get("branch") == b for x in T.get("errors") or [])))
    C[f"branch {b}: qualified (every value, tag and verification of its cases as expected)"] = per[b]["qualified"]
C["driver's own decision line for the regression suite reads PASS"] = get(R, "decision", "acceptance") == "PASS"

C = {k: bool(v) for k, v in C.items()}
out = dict(decision_script="cw_decide.py (wrapper v0.2) version 1.0", criterion="BRANCH_EXPECTATIONS_v1.json, field criterion; strict",
           run_started=R.get("started"), conditions=C, conditions_total=len(C), conditions_met=sum(C.values()), branches=per,
           regression_summary=get(R, "endpoint_acceptance", "summary"), targeted_summary=T.get("summary"), e3_counts=s3,
           qualification="PASS" if all(C.values()) else "FAIL")
json.dump(out, open(os.path.join(RUN, "QUALIFICATION_DECISION_v0.2.json"), "w"), indent=1)
for k, v in C.items():
    print("  ok  " if v else "  NOT ", k)
print(f"conditions met: {out['conditions_met']} of {out['conditions_total']}")
print("BRANCH QUALIFICATION:", out["qualification"])
