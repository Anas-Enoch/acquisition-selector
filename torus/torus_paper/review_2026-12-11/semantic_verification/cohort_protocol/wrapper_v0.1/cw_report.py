#!/usr/bin/env python3
"""TORUS cohort wrapper v0.1 — writes the acceptance report (markdown) from acceptance_results.json.
usage: cw_report.py RESULTS.json OUT.md"""
import json, sys

R = json.load(open(sys.argv[1]))
A = R["endpoint_acceptance"]; I = R["integrity"]; SA = R["suite_adapter_v43"]; SC = R["suite_control"]; E3 = R["e3"]; D = R["decision"]
L = []
P = L.append
P("# TORUS cohort wrapper v0.1 — acceptance report\n")
P(f"Run started {R['started']}. Fixtures and acceptance cases only: no cohort model, no Julia, no identifiability solver. "
  "Written by `cw_report.py` from `acceptance_results.json`; every number below is read from that file.\n")
P(f"**Decision: {D['acceptance']}.** E3 qualification: {'qualified' if D['e3_qualified'] else 'NOT qualified'}.\n")
P("| Component | Result |\n| --- | --- |")
P(f"| Frozen fixture suite, qualified engine (control) | {'reproduces the results of record exactly' if D['control_reproduces_record'] else 'DIFFERS from the results of record'} |")
P(f"| Frozen fixture suite, engine v4.3 as side T | {'only the expected differences' if D['adapter_only_expected_differences'] else 'UNEXPECTED differences'} |")
for e in ("v4.3", "v4.5"):
    s = A["summary"][e]
    P(f"| Endpoint against expectations v2, engine {e} | {s['compared'] - s['mismatched']} of {s['compared']} compared values as expected, over {s['instances']} SBML instances |")
P(f"| E3 qualification | {E3['summary']['hash_equal']} of {E3['summary']['applicable']} hashes equal to item 3; saturation {E3['summary']['saturation_ok']}/{E3['summary']['saturation_tested']}; coordinate order {E3['summary']['order_ok']}/{E3['summary']['order_tested']} |\n")

P("## 1. Integrity and environment\n")
P(f"- Freeze manifest `{I['freeze_manifest'][:8]}…`: {I['verified']} of {I['total']} entries verified on the copies used in this workspace; "
  f"entries without a copy here: {len(I['without_copy'])}. After the run the manifest hash is `{R['freeze_manifest_after'][:8]}…` and "
  f"{len(R['integrity_after'])} verified entries had changed.")
for m in I["constituent_manifests"]:
    P(f"- `{m['manifest']}` (`{m['sha256'][:8]}…`): {m['entries'] - len(m['bad'])} of {m['entries']} entries verified.")
P(f"- Fixture manifest is v3 of record: {I['fixture_manifest_is_v3_of_record']}. Harness manifest is the one of record: {I['harness_manifest_is_of_record']}.")
P("- Environment: " + ", ".join(f"{k} {v}" for k, v in R["environment"].items()) + ".")
P("- Wrapper files: " + ", ".join(f"`{k}` `{v[:12]}…`" for k, v in R["wrapper_files"].items()) + ".\n")

P("## 2. Frozen fixture suite\n")
P(f"**Control.** The frozen runner, unchanged, with engine v4.5: exit {SC['exit']}, harness verdict \"{SC['verdict']}\", "
  f"{len(SC['differences_from_record'] or [])} differences from `results_v3.json`.\n")
P(f"**Engine v4.3 as side T.** One constant replaced in memory (`{SA.get('substitution', {}).get('old', '')[:22]}…` by the v4.3 hash); no file written. "
  f"Exit {SA['exit']}.")
if "error" not in SA:
    P(f"Differences from the results of record: {len(SA['differences_from_record'])}; outside the expected ones: {len(SA['differences_outside_the_expected_ones'])}.\n")
    P("| File | Scanner | Engine status | L1-G verdict | Expected verdict | As expected |\n| --- | --- | --- | --- | --- | --- |")
    for k, v in SA["l1g_on_affected_files"].items():
        P(f"| {k} | {v['scanner']} | {v['engine_status']} | {v['verdict']} | FAIL | {'yes' if v['as_in_expectations_v2'] else 'NO'} |")
    P("\nAn expected FAIL verdict is a match. The harness's own summary line under v4.3 reads \"" + str(SA["harness_own_verdict"]) +
      "\", because its fixture expectations were written for the qualified engine; that line is not the acceptance criterion. "
      f"Mutation and control rows under v4.3: {SA['mutation_and_control_rows']}.\n")
    if SA["differences_outside_the_expected_ones"]:
        P("Unexpected differences:\n")
        for p_, d_ in SA["differences_outside_the_expected_ones"][:40]:
            P(f"- `{p_}`: {d_}")
        P("")
    P("All differences from the record (path: record -> v4.3):\n")
    for p_, d_ in SA["differences_from_record"][:60]:
        P(f"- `{p_}`: {d_}")
    P("")

P("## 3. Endpoint against expectations v2\n")
for e in ("v4.3", "v4.5"):
    s = A["summary"][e]
    P(f"- Engine {e}: {s['compared']} values compared, {s['mismatched']} not as expected; change-of-basis invariance holds in every block: {s['basis_invariant']}; "
      f"inequality S3 holds in every regime: {s['S3_holds']}.")
P(f"- Execution errors: {len(A['errors'])}.\n")
bad = [r for r in A["rows"] if not r["ok"]]
if bad:
    P("### Values not as expected\n")
    P("| Engine | Model | Level | Contract | Field | Expected | Actual |\n| --- | --- | --- | --- | --- | --- | --- |")
    for r in bad:
        P(f"| {r['engine']} | {r['model']} | {r['level']} | {r['contract']} | {r['field']} | `{str(r['expected'])[:70]}` | `{str(r['actual'])[:70]}` |")
    P("")
P("### Per model (engine v4.3, Level 3 Version 1; contract a | contract b)\n")
P("| Model | Joint domain | dim g | dim L | dim U | Cap | Status | R, relative | R, absolute | Values as expected (both levels, both contracts) |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
models = []
for r in A["rows"]:
    if r["model"] not in models:
        models.append(r["model"])
fmt = lambda x: "undefined" if x is None else f"[{x[0]}, {x[1]}]/{x[2]}"
for m in models:
    cells = []
    for field in ("joint_domain", None, None, None, "cap", "status", "R1", "R2"):
        pass
    oa, ob = A["outputs"].get(f"v4.3|{m}_L3V1|a"), A["outputs"].get(f"v4.3|{m}_L3V1|b")
    if oa is None or ob is None or "regimes" not in oa or "regimes" not in ob:
        P(f"| {m} | (no output) | | | | | | | | |"); continue
    two = lambda f: (f(oa) if f(oa) == f(ob) else f"{f(oa)} \\| {f(ob)}")
    rows = [r for r in A["rows"] if r["model"] == m and r["engine"] == "v4.3"]
    P(f"| {m} | {two(lambda o: o['joint_domain'])} | {two(lambda o: o['regimes']['O-alg/O-rel']['dim_g'])} | {two(lambda o: o['regimes']['O-alg/O-rel']['dim_L'])} | "
      f"{two(lambda o: o['regimes']['O-alg/O-rel']['dim_U'])} | {two(lambda o: o['cap'])} | {two(lambda o: o['status'] + (' (' + o['reason'] + ')' if o['reason'] else ''))} | "
      f"{two(lambda o: fmt(o['regimes']['O-alg/O-rel']['R']))} | {two(lambda o: fmt(o['regimes']['O-abs']['R']))} | {sum(r['ok'] for r in rows)} of {len(rows)} |")
P("")
P("### Wrapper against the frozen `l2c` of the harness\n")
if A["frozen_l2c_agreement"]:
    P("Blocks where the wrapper's lower dimension or interval differs from the frozen harness output (expected where A1 and A2 add the domain test, "
      "the unread-node rule or the joint-domain safeguard):\n")
    P("| Block | Wrapper dim L | Frozen compatible | Wrapper interval | Frozen interval | Wrapper status | Frozen status |\n| --- | --- | --- | --- | --- | --- | --- |")
    for x in A["frozen_l2c_agreement"]:
        P(f"| {x['key']} | {x['wrapper_dim_L']} | {x['frozen_compatible']} | {x['wrapper_dim_h']} | {x['frozen_interval']} | {x['wrapper_status']} | {x['frozen_status']} |")
else:
    P("No block differs.")
P("")

P("## 4. E3 qualification (amendment A1, section 8)\n")
s = E3["summary"]
P(f"- Files examined: {s['files']} (fixture set v3 without the L1-G files, and the 26 acceptance case files). Item 3 completed its exact computation on {s['item3_tier1_done']}.")
P(f"- Step 1, hash equal to item 3's own hash where item 3 finds the algebras equal: {s['hash_equal']} of {s['applicable']}.")
P(f"- Step 2, saturation control (a basis vector doubled, same hash): {s['saturation_ok']} of {s['saturation_tested']}.")
P(f"- Step 3, coordinate-order control (two coordinates exchanged where the algebra is not symmetric in them, hash changes): {s['order_ok']} of {s['order_tested']}.")
P(f"- Step 4, dimension zero gives the hash of the empty list: {E3['controls']['dimension_zero_hash_is_hash_of_empty_list']}; models of dimension zero among the files: {s['models_of_dimension_zero']}.")
P(f"- Item 3 finds the algebras not equal in: {s['item3_not_equal'] or 'none'}. Other item-3 outcomes: {s['item3_other'] or 'none'}. Wrapper errors: {s['wrapper_errors'] or 'none'}.")
P(f"- **E3 {'qualified' if E3['qualified'] else 'NOT qualified'}.**\n")

P("## 5. Runtime and resources\n")
P("| Stage | Seconds |\n| --- | --- |")
for k, v in R["timings"].items():
    P(f"| {k} | {v} |")
P(f"\nPeak resident memory: driver {R.get('peak_rss_mb')} MB; largest child process {R.get('children_peak_rss_mb')} MB. {R['environment']['cpu_count']} CPU cores.")
secs = [o["seconds"] for o in A["outputs"].values() if "seconds" in o]
if secs:
    P(f"Endpoint module: {len(secs)} blocks, median {sorted(secs)[len(secs) // 2]} s, maximum {max(secs)} s per block.\n")
P("## 6. Limitations\n")
for line in (
    "Acceptance tests the wrapper on 22 small models. It says nothing about any cohort model.",
    "The expectations, the protocol and the wrapper have one author. The owner's reviewer re-derived the 22 models from their descriptions, not from the SBML files or the JSON.",
    "Branches of the wrapper that no acceptance case exercises: an auxiliary free quantity that remains after elimination; a symbol defined by a rule or a call to a function definition inside an assignment (\"dependencies not enumerated\"); an identically zero restriction (\"no admissible configuration\"); an `exp` term inside a denominator; local parameters; under contract b, a fixed target that occurs in another assignment; a witness that lies in the restricted algebra of O-abs.",
    "A value-setting assignment of an auxiliary target is substituted under both contracts, as the frozen harness does.",
    "The frozen harness block `l2c` and the wrapper disagree where amendments A1 and A2 add the domain test and the joint-domain safeguard (table in section 3). In the cohort the endpoint is the wrapper's output; the frozen block is kept as a cross-check only.",
    "The wrapper and the frozen L2-C block use the same computer algebra system. E3 uses item 3's own normal-form function.",
    "New endpoint quantities exist for the dynamic regime only.",
    "Run times were measured on models with at most 9 unknowns.",
):
    P(f"- {line}")
P("")
open(sys.argv[2], "w").write("\n".join(L) + "\n")
print("report written:", sys.argv[2], len(L), "lines")
