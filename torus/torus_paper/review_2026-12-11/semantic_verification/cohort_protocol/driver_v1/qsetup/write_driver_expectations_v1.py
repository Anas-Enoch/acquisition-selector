#!/usr/bin/env python3
"""write_driver_expectations_v1.py — expected outcomes of the driver qualification (driver specification v1, section 9), written
before any driver code exists. Values are copied from frozen records (the wrapper v0.3 run of record, results_v3.json, the setup)
or typed here; no driver output is read. usage: write_driver_expectations_v1.py SETUP_OUT OUT_JSON"""
import hashlib, json, sys
S, OUT = sys.argv[1], sys.argv[2]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
SV = "/home/claude/semver"
ACC = f"{SV}/cohort_wrapper_v0.3/qualification_run/acceptance_results.json"
R3P = f"{SV}/v3/results/results_v3.json"
assert sha(ACC) == "96848931620ac03feebb68c563a5599238beb908d91a03436c9dcfa4b3181746"
inv = json.load(open(f"{S}/QINV.json")); R3 = json.load(open(R3P)); A = json.load(open(ACC))
M = inv["models"]
pop = {e: sorted(f for f, m in M.items() if m["in_engine"][e]) for e in ("v4.3", "v4.5")}
v45 = {json.loads(l)["file"]: json.loads(l) for l in open(f"{S}/reference_runs/v45/torus_results.jsonl")}
# Q8 precondition, checked here: the frozen v4.5 reference statuses equal the harness record's engine statuses
l1g_check = {k + ".xml": (v["engine_status"], v["engine_reason"], v45[k + ".xml"]["status"], v45[k + ".xml"].get("reason")) for k, v in R3["l1g"].items()}
agree = all(a == c and (b == d or (a == "ok" and d is None)) for a, b, c, d in l1g_check.values())
X = dict(
 version="driver qualification expectations v1", date="2026-12-12", status="written before any driver code exists",
 sources=dict(setup_inventory=sha(f"{S}/QINV.json"), wrapper_run_of_record=sha(ACC), results_v3=sha(R3P)),
 q1=dict(verify_true_bindings="pass", altered_role="engine_v43", altered_refused=True),
 q2=dict(A=3756, B=626, C_l1g=1058, C_comparator=495, D=4375, biomd579_in=["A", "B"], biomd579_not_in=["D"],
         biomd12_in_C=["bm2b_sijl/BIOMD0000000012_S_abs.jl", "bm2b_sijl/BIOMD0000000012_S_rel.jl"], byte_order=True),
 q3=dict(records=dict(A=len(pop["v4.3"]) * 6, B=len(pop["v4.3"]), C_l1g=len(M), C_comparator=len(inv["comparator"]), D=len(pop["v4.5"]) * 7),
         every_payload_equals_direct_call=True),
 q4=dict(compared=len(A["endpoint_acceptance"]["outputs"]), mismatches=0, ignore_keys=["seconds"]),
 q5=dict(A=dict(members=len(pop["v4.3"]), E1="PASS", E2a="PASS", E2b="PASS", E3_PASS=sum(M[f]["e3_applicable"] for f in pop["v4.3"]),
                E3_NOT_APPLICABLE=sum(not M[f]["e3_applicable"] for f in pop["v4.3"])),
         D=dict(members=len(pop["v4.5"]), E1="PASS", E2a="PASS", E2b="PASS", E3="equal to the direct computation (not typed: v4.5 is a diagnostic)",
                E3_NOT_APPLICABLE=sum(not M[f]["e3_applicable"] for f in pop["v4.5"]))),
 q6={e: dict(NOT_APPLICABLE=sum(1 for f in pop[e] if M[f]["ia_elements"] == 0), PARTIAL=sum(1 for f in pop[e] if M[f]["ia_elements"] > 0)) for e in pop},
 q7=dict(engine_side_T="v4.5", cases={f"fixture_l3/{cid}": dict(L3={b: r[b] for b in ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H")},
                                                                L3E_flags=r.get("L3-E flags")) for cid, r in R3["layer3"].items()},
         runner=dict(path="fixture_runner/extract_models.jl", extraction=None, L3=None, domain_flag=False)),
 q8=dict(files=len(l1g_check), v45_status_equals_results_v3=agree, verdicts="equal to a direct call"),
 q9=dict(accepted=True, invariant_problems=0, per_model_rows={e: len(pop[e]) for e in pop}),
 q10=dict(members=pop["v4.3"][:6], passes=["A", "B"]),
 q11=dict(dry_run_entries=494, known_roles=["global parameter", "local parameter", "observation gain of species",
                                            "species value used as a parameter (boundaryCondition)", "species value used as a parameter (constant)", "state"],
          synthetic_predictions={"BIOMD9999999999|meta": {"panel": ["B", "A"]}}, synthetic_panel_expected=["B", "A"]),
 controls=dict(
  K1=dict(mock="sleep 60 s", limit_s=2, status="time limit", payload=None, rerun_on_resume=False),
  K2=dict(mock="raise RuntimeError('mock crash')", status="crash", error_contains="RuntimeError: mock crash"),
  K3=dict(mock="os._exit(137)", status="crash", error="worker died (exit code 137)"),
  K4=dict(members=6, kill_during_task=9, attempt_of_that_task=2, identities_equal_uninterrupted=True, duplicates=0),
  K5=dict(status="crash", error="lost process: no terminal record after 2 attempts", further_resume_runs=0),
  K6=dict(quarantined_lines=1, task_rerun=True, log_event="quarantine"),
  K7=dict(refused="store corruption", store_unchanged=True),
  K8=dict(exception="DuplicateRecord", store_unchanged=True),
  K9=dict(cell=["comparator", "historical", "provenance", "not recorded"], value=1),
  K10=dict(summary_row=None, listed_in="no row applies", i8_problems=0),
  K11=dict(status="crash", available_keys=["E1", "E3"], evidence_level="not computed", summary_row=1),
  K12=dict(math_status="status not determined by R5", listed_in="comparator.not_determined_by_R5"),
  K13=dict(open_claims_after_stop=0, identities_equal_uninterrupted=True),
  K14=dict(log_event_per_terminal_record=True, bindings_verified=2, environment_keys=["python", "platform", "packages", "bindings_sha256", "seeds"])),
 criterion="Every part Q1–Q11 and every control K1–K14 as expected; no partial pass.")
json.dump(X, open(OUT, "w"), indent=1, ensure_ascii=False)
print("populations", {e: len(v) for e, v in pop.items()}, "| Q8 precondition (v4.5 statuses equal results_v3):", agree, "| q6", X["q6"], "| q3", X["q3"]["records"])
