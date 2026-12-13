# TORUS cohort wrapper v0.1 — corrective acceptance report (erratum E1)

12 December 2026. One corrective run, on fixtures and acceptance cases only. No cohort model, no Julia extraction, no
identifiability solver, no engine or manuscript change, no git commit.

## 1. The two decisions, reported separately

| Run | Expectations | Result | Decision |
| --- | --- | --- | --- |
| Acceptance run of record, 03:44:18Z | v2 as frozen (`98400b3d…`) | 4,676 of 4,688 compared values as expected, per engine | **FAIL. Stays FAIL of record.** |
| Corrective run, 04:07:55Z | v2 with erratum E1 (`534524a6…`) | 4,688 of 4,688 compared values as expected, per engine; 16 of 16 conditions | **PASS** |

The corrective PASS does not replace or reinterpret the FAIL. The first run failed because two frozen texts disagreed;
the owner ruled which text holds (amendment A1, section 3.4); the expectations were corrected by a dated erratum; the
unchanged wrapper was run once more.

**What the PASS does and does not add.** The wrapper's computed outputs in the corrective run are identical to its
outputs in the failed run, field for field (section 4). Only the expected side of 24 comparisons changed, and it
changed after the wrapper's values were known. The corrective run is therefore not an independent test of those
twelve entries. What it adds is: the erratum is exactly the authorised one, nothing else moved, and every control was
repeated and held.

## 2. What was frozen before the run

Supplementary manifest `COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt`, sha256
`eec9fe7e50106af340aa447b19c618f92f1f42ef8b52ec1e578f4f166914a5f1`, 20 entries, written 04:07:17Z and verified on the
owner's Mac at 04:07:49Z (20 of 20), before the run started at 04:07:54Z.

| Item | sha256 |
| --- | --- |
| Erratum `ACCEPTANCE_EXPECTATIONS_v2_ERRATUM_E1_2026-12-12.md` | `dfa312d7…` |
| Corrected expectations `ACCEPTANCE_EXPECTATIONS_v2_E1.json` | `534524a6…` |
| Difference record `EXPECTATION_DIFF_E1.json` / system `diff` output | `d71bb76f…` / `053d3a76…` |
| `apply_erratum_E1.py` | `a05ae8fd…` |
| Input-selection adapter `cw_accept_adapter_E1.py`, version 1.0 | `8b67d87f…` |
| Decision script `cw_decide_E1.py`, version 1.0 | `dd3d5600…` |

Exact difference between the frozen and the corrected expectations, checked before execution: 12 expectation entries
(3 cases × 2 levels × 2 contracts), all `O-abs.cap`, all from `null`; they are 3 stored values on 3 lines of the file,
because the file stores each case once for both levels and stores contract b of these cases as "same as a". The
system `diff` shows the same three lines and no other.

Wrapper v0.1 was not modified: `cw_endpoint.py` `e5960806…`, `cw_accept.py` `2f8068ac…`, `cw_report.py` `d1c94bf5…`,
as in `WRAPPER_v0.1.sha256` (`044aee91…`), checked by the adapter before the run and again after it.

**The adapter.** It reads the driver, replaces one assignment in memory (the path of the expectations file; the
frozen line occurs exactly once) and executes the result. It writes no wrapper file and holds no comparison or
decision code.

**The decision script.** The driver's own decision line does not include E3, the mutation and control rows,
change-of-basis invariance or integrity after the run. The directive requires all of them, so the criterion was
written as a script and hashed before the run. It was tested beforehand on a copy of the failed run (FAIL, 12 of 16
conditions) and on a hand-edited synthetic copy (PASS, 16 of 16), to show that it both rejects and can be satisfied.
The synthetic copy is not a result.

## 3. The corrective run

Started 2026-12-12T04:07:54Z, finished 04:08:33Z, exit 0, 37.67 s; peak resident memory 206.5 MB (driver) and
601.1 MB (largest child); 2 CPU cores. Same environment as the first run (Python 3.13.18, sympy 1.14.0, python-flint
0.9.0 / FLINT 3.6.0, libSBML 5.21.2, libRoadRunner 2.12.0, COPASI 4.49.313).

| Condition (all required) | Result |
| --- | --- |
| Integrity before: 57 of 57 freeze entries, none without a copy, no problem | met |
| Integrity before: four constituent manifests (106, 8, 29, 34 entries); fixture and harness manifests of record | met |
| Integrity after: freeze manifest unchanged (`328dc489…`), no verified entry changed | met |
| Adapter: wrapper files as hashed; supplementary manifest 20 of 20; one substitution; corrected expectations selected | met |
| Input selection took effect: the 24 disputed rows carry the corrected expected values | met |
| Control: frozen harness, unchanged, reproduces the results of record with no difference; verdict PASSED | met |
| Control: mutation and control rows 66 matched, 0 mismatched, 0 unexecuted | met |
| Engine v4.3 as side T: only the differences written down beforehand; both FG14 verdicts as expected | met |
| Engine v4.3 as side T: mutation and control rows 66 matched, 0 mismatched, 0 unexecuted | met |
| Endpoint, engine v4.3: 4,688 of 4,688 compared values as expected, 44 instances | met |
| Endpoint, engine v4.3: change-of-basis invariance in every block, S3 in every regime | met |
| Endpoint, engine v4.5: 4,688 of 4,688 compared values as expected, 44 instances | met |
| Endpoint, engine v4.5: change-of-basis invariance in every block, S3 in every regime | met |
| Endpoint: no execution error | met |
| E3: 64 of 64 hashes equal to item 3; saturation 69 of 69; coordinate order 67 of 67; dimension zero; no wrapper error | met |
| Driver's own decision line reads PASS | met |

Sixteen of sixteen. The full machine-written report of this run, produced by the unchanged `cw_report.py`, is
`REPORT_BODY_E1_generated_by_cw_report.md`. Where that file says "expectations v2" it means v2 as corrected by E1,
because the generator's wording is frozen.

One reproducibility note. "No difference from the results of record" means equal as data. The control's result file
is not byte-identical to the record (`e31c961a…` against `9254103a…`): one dictionary of the frozen harness is written
with its two keys in either order, in two places. The first acceptance run happened to give the record's bytes; this
run and development run 3 gave the other order. Result files of the frozen harness must be compared as data, not by
hash.

## 4. The corrective run against the failed run

Field-by-field comparison of the two `acceptance_results.json` files, leaving out clock fields:

| What differs | Count |
| --- | --- |
| `expected` in endpoint rows (the disputed `O-abs.cap` rows of FIA6, NC08, NC11) | 24 |
| `ok` in the same rows | 24 |
| `mismatched` in the two per-engine summaries (12 → 0) | 2 |
| Decision fields (`endpoint_v43_all_as_expected`, `endpoint_v45_all_as_expected`, `acceptance`) | 3 |
| Anything else, including every wrapper output of all 176 blocks | 0 |

## 5. Demonstrated limits of the frozen harness block L2-C

The wrapper runs the frozen `l2c` beside its own computation. In 40 of 176 blocks they differ: five models, both
levels, both contracts, both engines; identical across levels and engines. The harness reports an exact dimension
("demonstrated reduction") in all of them.

| Case, contract | Frozen L2-C | Wrapper | Analytic value | Kind |
| --- | --- | --- | --- | --- |
| NC01, a and b | [1, 1] | [0, 1] | 0 on a positive base domain | false retention |
| NC04, a and b | [1, 1] | [0, 1] | 0 on a positive base domain | false retention |
| NC12, b (strict) | [1, 1] | [0, 1] | 0 on a positive base domain | false retention |
| NC13, a and b | [0, 0] | [0, 1] | 1 over the reals | false elimination |
| NC12, a (relaxed) | [1, 1] | [2, 2] | 2 by the definition of contract a | contract misclassification; in effect a false elimination |
| NC02, a and b | [1, 1] | [0, 1] | 1 over the reals | harness correct; wrapper loses resolution |

- **False retention.** The assignment restricts the domain (`p1 ≠ 1`) and the restriction is not preserved by the
  scaling. The harness does not read domain restrictions and keeps the direction. NC12 under contract b belongs
  here too: the target is fixed at 3 and the same restriction remains.
- **False elimination.** NC13: another assignment collapses the admissible set to `p1 = p2`; the harness imposes the
  graph condition of `p4` as necessary and excludes the one direction that is compatible. Its interval [0, 0] does not
  contain the true value.
- **Contract misclassification.** NC12 under contract a: `3*(p1 − 1)/(p1 − 1)` is a value in lowest terms and is out
  of scope under the value-relaxed contract. The harness classifies by the symbols of the unsimplified expression,
  treats it as a dependency and keeps a constraint that the contract relaxes. Its interval [1, 1] excludes the value 2.
  The same defect was found and corrected in the wrapper during development (ledger, development run 2).
- **Conservative loss of resolution.** NC02: the cancelled factor has no real zero, so the harness's exact answer is
  right. The wrapper cannot decide real zeros and reports [0, 1]. This is a cost of the wrapper, not an error.

Standing of these statements:

- The intervals are read from the run. The analytic values of NC01, NC02 and NC13 are stated in the frozen
  expectations. Those of NC04 and of NC12 under contract b are not in the frozen expectations: they follow from the
  NC01 argument (`p2 = p1`, respectively `p2 = 3`, on `p1 ≠ 1`) and were stated by the owner's reviewer; no test
  checks them.
- "0 on a positive base domain" is conditional: it holds when some admissible `p1` can be scaled to 1.
- "2 by the definition of contract a" is a consequence of the contract: under a, a value-setting assignment is out of
  scope together with its domain restriction.
- In these six rows every wrapper interval contains the analytic value and five of the six harness answers do not.
  Hand-built cases written to expose these defects show that the defects exist. They do not show that the wrapper is
  sound in general, and they say nothing about how often the defects occur in BioModels.

Consequences:

- The wrapper is the authority for the dynamic compatibility endpoint of protocol v0.2 with A1 and A2.
- The frozen `l2c` output is kept as a historical comparison. It is not an independent certificate of that endpoint
  and must not be used to certify compatibility.
- The corrective fixture qualification v2.0 of the harness stands within its fixture scope: these cases were written
  after it, and no fixture of set v3 exercised them. The frozen harness is not modified.

## 6. Branches of the wrapper that no acceptance case exercises (retained for review before cohort execution)

Read from `cw_endpoint.py`; none was run on a case built for it.

| # | Branch | What the code does now | Can it issue a certificate there? |
| --- | --- | --- | --- |
| 1 | An auxiliary quantity remains after elimination | No row in `U`; rows in `L` with a free weight for the remaining quantity (the frozen `_compat` convention, "for some u"); no witness search; status "unresolved (auxiliary symbol)" when `L ≠ U` | **Yes, and unverified.** `L` can be non-zero. Whether a free weight is justified when the quantity is not free to scale has not been tested |
| 2 | A rule-defined symbol, or a call to a function definition, inside an assignment | "dependencies not enumerated": `L = 0`. A function call also sets the joint domain to "not established", so `U = g` | No certificate. `U` for a rule-defined symbol in a rational expression is untested |
| 3 | A restriction that is identically zero | Returns status "no admissible configuration" and stops: no `U`, `L`, interval or regime | No certificate. Cohort code must accept an output without those fields |
| 4 | An `exp` term inside a denominator | Joint domain "not established": `U = g`; the term gets weight zero in `L` | No exclusion; `L` reduced. Conservative by construction, untested |
| 5 | Local parameters | Names containing `::` are mapped to symbols by text replacement | Unknown; a naming collision has not been tested |
| 6 | Contract b: a fixed target that occurs in another assignment | Substituted by its value, repeated until nothing changes | Yes; the substitution loop is untested |
| 7 | A witness that lies in the restricted algebra of O-abs | `c_O = min(c, dim U_O − 1)` | Affects the upper end only. This is the first branch of A1 section 3.4; erratum E1 and all acceptance cases concern the second branch |

Branches 1 and 6 can produce a non-zero `L`, that is, a retention certificate, on code no case has run. They are the
ones that need either a targeted case or a conservative rule (`L = 0`) before any cohort output from them is
reported. Either remedy is a new wrapper version and is not authorised here.

## 7. Limits

- Acceptance tests the wrapper on 22 small models (at most 9 unknowns). It says nothing about any cohort model, and
  run times here say little about cohort cost.
- E3 as qualified here shows that the wrapper reproduces item 3's fingerprint function on 64 fixture and acceptance
  files, with three controls. It does not yet compare any wrapper fingerprint with the stored fingerprints of the
  470 census models; that is a cohort pass.
- The erratum, the expectations, the protocol, the wrapper, the adapter and the decision script have one author. The
  owner's reviewer verified document hashes, A1's cap definition and the analytic conclusions; the reviewer has not
  inspected the wrapper source or reproduced either run.
- The wrapper and the frozen L2-C block use the same computer algebra system.
- New endpoint quantities exist for the dynamic regime only.
- R1 remains failed. CA-1 is not reopened.

## 8. Files

`wrapper_v0.1_E1/`: this report; `REPORT_BODY_E1_generated_by_cw_report.md`; `cw_accept_adapter_E1.py`;
`cw_decide_E1.py`; `corrective_run.log`; `corrective_run.time`; `corrective_run/acceptance_results.json`
(`87eb6d45…`), `ADAPTER_RECORD_E1.json`, `CORRECTIVE_DECISION_E1.json`, `suite_control_v45/`, `suite_adapter_v43/`;
`COMPARISON_WITH_FAILED_RUN_E1.json`; `DELIVERABLES_E1.sha256`.
`acceptance_v2_E1/`: erratum, corrected expectations, difference records, `apply_erratum_E1.py`.
`COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt`: supplementary manifest.
Unchanged: freeze v1.0, expectations v1 and v2, amendments A1 and A2, wrapper v0.1 and every record of the failed run.
