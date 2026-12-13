#!/usr/bin/env python3
"""TORUS cohort wrapper v0.1: corrective acceptance decision E1, version 1.0. Written and hashed BEFORE the corrective run.

Reads the results of one corrective run (acceptance_results.json, ADAPTER_RECORD_E1.json and the control suite's own
results file) and applies the criterion of the owner's directive of 2026-12-12, section 4:

    "Acceptance requires 4,688 of 4,688 compared values per engine, with all other required controls satisfied.
     Do not waive the strict acceptance criterion."

The driver's own decision line does not include E3, the mutation and control rows, change-of-basis invariance or
integrity after the run. This script requires all of them. It computes nothing about any model and changes no file
of the run. Every condition below must hold for PASS; there is no partial outcome.

usage: cw_decide_E1.py RUN_DIR
"""
import json, os, sys

RUN = sys.argv[1]
R = json.load(open(os.path.join(RUN, "acceptance_results.json")))
A = json.load(open(os.path.join(RUN, "ADAPTER_RECORD_E1.json")))
FREEZE = "328dc489e732526e8e8d812867c2525d7feb110d8b866cb78f265290fb6e2861"
CORRECTED_SHA = "534524a6021af5e539e7c12666c8a368f93b8f98d1d6484f34e0f45eafd371a6"
AUTHORISED = {"FIA6_nonrational": 1, "NC08_witness_closure": 0, "NC11_mixed_rational_nonrational": 1}
ROWS66 = {"matched": 66, "mismatched": 0, "unexecuted": 0}
C = {}


def get(d, *path):
    for k in path:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


I = R.get("integrity", {})
C["integrity_before: 57 of 57 freeze entries verified, none without a copy, no problem"] = (
    I.get("verified") == I.get("total") == 57 and I.get("without_copy") == [] and I.get("problems") == [] and I.get("freeze_manifest") == FREEZE)
C["integrity_before: the four constituent manifests verify, fixture and harness manifests are those of record"] = (
    len(I.get("constituent_manifests", [])) == 4 and all(m["bad"] == [] and m["entries"] > 0 for m in I["constituent_manifests"])
    and I.get("fixture_manifest_is_v3_of_record") is True and I.get("harness_manifest_is_of_record") is True)
C["integrity_after: freeze manifest unchanged and no verified entry changed during the run"] = (
    R.get("freeze_manifest_after") == FREEZE and R.get("integrity_after") == [])
C["adapter: wrapper v0.1 files as hashed, supplementary manifest verified, one substitution, corrected expectations selected"] = (
    A.get("problems") == [] and A.get("wrapper_files_as_hashed") is True
    and get(A, "supplementary_manifest", "entries") == get(A, "supplementary_manifest", "verified") and (get(A, "supplementary_manifest", "entries") or 0) > 0
    and get(A, "corrected_expectations", "sha256") == CORRECTED_SHA and get(A, "substitution", "occurrences_of_old") == 1)
rows = get(R, "endpoint_acceptance", "rows") or []
cap = [r for r in rows if r.get("field") == "O-abs.cap" and r.get("model") in AUTHORISED]
C["input selection took effect: the 24 disputed rows carry the corrected expected values"] = (
    len(cap) == 24 and all(r["expected"] == AUTHORISED[r["model"]] and r["expected"] is not None for r in cap))
C["control: frozen harness reproduces the results of record with no difference, exit 0, verdict PASSED"] = (
    get(R, "suite_control", "exit") == 0 and get(R, "suite_control", "differences_from_record") == [] and get(R, "suite_control", "verdict") == "PASSED")
ctrl_path = os.path.join(RUN, "suite_control_v45", "results_v3.json")
ctrl = json.load(open(ctrl_path)) if os.path.isfile(ctrl_path) else {}
C["control: mutation and control rows 66 matched, 0 mismatched, 0 unexecuted"] = get(ctrl, "verdict", "mutation_and_control_rows") == ROWS66
S = R.get("suite_adapter_v43", {})
C["engine v4.3 as side T: exit 0, only the differences written down beforehand, both FG14 verdicts as expected"] = (
    "error" not in S and S.get("exit") == 0 and S.get("differences_outside_the_expected_ones") == []
    and len(S.get("l1g_on_affected_files", {})) == 2 and all(v["as_in_expectations_v2"] for v in S["l1g_on_affected_files"].values()))
C["engine v4.3 as side T: mutation and control rows 66 matched, 0 mismatched, 0 unexecuted"] = S.get("mutation_and_control_rows") == ROWS66
for e in ("v4.3", "v4.5"):
    s = get(R, "endpoint_acceptance", "summary", e) or {}
    C[f"endpoint, engine {e}: 4,688 of 4,688 compared values as expected, 44 instances"] = (
        s.get("compared") == 4688 and s.get("mismatched") == 0 and s.get("instances") == 44
        and sum(1 for r in rows if r.get("engine") == e and r.get("ok") is True) == 4688)
    C[f"endpoint, engine {e}: change-of-basis invariance in every block and S3 in every regime"] = s.get("basis_invariant") is True and s.get("S3_holds") is True
C["endpoint: no execution error"] = get(R, "endpoint_acceptance", "errors") == []
E = R.get("e3", {}); s = E.get("summary", {})
C["E3: qualified (hash equal to item 3 in every applicable file, saturation, coordinate order, dimension zero, no wrapper error)"] = (
    E.get("qualified") is True and s.get("applicable", 0) > 0 and s.get("hash_equal") == s.get("applicable")
    and s.get("saturation_ok") == s.get("saturation_tested") and s.get("saturation_tested", 0) > 0
    and s.get("order_ok") == s.get("order_tested") and s.get("order_tested", 0) > 0
    and get(E, "controls", "dimension_zero_hash_is_hash_of_empty_list") is True and s.get("wrapper_errors") == [])
C["driver's own decision line reads PASS"] = get(R, "decision", "acceptance") == "PASS"

C = {k: bool(v) for k, v in C.items()}
out = dict(decision_script="cw_decide_E1.py version 1.0", criterion="owner directive of 2026-12-12, section 4, strict",
           run_started=R.get("started"), conditions=C, conditions_total=len(C), conditions_met=sum(C.values()),
           e3_counts=s, endpoint_summary=get(R, "endpoint_acceptance", "summary"),
           frozen_l2c_differences=len(get(R, "endpoint_acceptance", "frozen_l2c_agreement") or []),
           corrective_acceptance="PASS" if all(C.values()) else "FAIL",
           original_acceptance_of_record="FAIL (wrapper v0.1 run of 2026-12-12T03:44:18Z, results 6f659bba...; unchanged by this run)")
json.dump(out, open(os.path.join(RUN, "CORRECTIVE_DECISION_E1.json"), "w"), indent=1)
for k, v in C.items():
    print("  ok  " if v else "  NOT ", k)
print(f"conditions met: {out['conditions_met']} of {out['conditions_total']}")
print("CORRECTIVE ACCEPTANCE:", out["corrective_acceptance"])
