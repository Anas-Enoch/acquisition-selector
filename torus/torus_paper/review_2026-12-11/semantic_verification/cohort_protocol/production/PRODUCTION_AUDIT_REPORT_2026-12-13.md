# TORUS cohort semantic audit — production report (D9 v1 + A1, driver v1.1)

13 December 2026. Production ran from 01:30:53 to 06:54 UTC in the cloud workspace, on one boot (boot id 0259426d…).
Nothing in the frozen protocol, components, wrapper, engines, aggregation or manuscript was changed. R1 remains failed.

## 1. Decision

- **All four passes completed in frozen order.** A 3,756, B 626, C 1,553, D 4,375: 10,310 terminal records, 0 open claims, 0 quarantined.
- **No D9 stopping condition fired.** Every pre- and post-chunk clearance was clear (18 clearances over 9 chunks). Bindings pin `11e9abfb…b2f2` verified at each one; checkpoints matched; no live or unidentified process; ledgers consistent (9 launches, 9 executions, 9 closed).
- **Frozen aggregation (v1 + C1): accepted.** 10,310 records, `invariants` problems: none, missing records in every family: none, identical duplicates: 0. Output `AGGREGATION_OUTPUT.json` sha256 `9d8c584c…c28d`.
- **Conservative budget:** 16,496.2 s charged of 86,400 s; 69,903.8 s left. Every execution has an exact end line, so the conservative and supervisor charges are equal.

## 2. Execution outcomes (denominators kept)

| Pass | Tasks | Completed | Time limit | Crash (component) | Crash (lost process) |
| --- | --- | --- | --- | --- | --- |
| A (v4.3) | 3,756 | 3,748 | 2 (engine analysis limit 240 s) | 6 | 0 |
| B (Layer 1, v4.3) | 626 | 624 | 0 | 2 | 0 |
| C (L1-G + comparator) | 1,553 | 1,544 | 7 (comparator limit 900 s) | 2 | 0 |
| D (v4.5 diagnostic) | 4,375 | 4,366 | 1 (engine analysis limit 240 s) | 8 | 0 |

- Retries: none. Claims equal records in every pass, so the one-retry rule was never invoked.
- Guard (CA-1, pass D): 625 preflights, all `completed`. No zero-pattern disagreement, none uncomparable. All 625 acks ordered. Guard preflight failures: 0. The one v4.5 time limit is an analysis timeout after a completed guard.
- Every non-completed task, by model:
  - BIOMD 579: v4.3 reconstruction, time limit (241.5 s). In pass D, the v4.5 reconstruction of 579 completed.
  - BIOMD 723: v4.3 and v4.5 reconstruction, time limit.
  - BIOMD 569: steady crash ×2 per engine ("Unsupported: symbolic exponent").
  - BIOMD 784: endpoint ×2 and steady ×2 per engine (SympifyError on `lambda`).
  - BIOMD 498 and 739: Layer 1 crash per engine ("Unsupported: MathML construct piecewise").
  - Comparator BIOMD 12 abs/rel: crash (TypeError: 'Symbol' object is not callable).
  - Comparator BIOMD 863: time limit on all 7 instances (BM2-B abs/rel, two local copies, BM3 abs/panel/rel).

## 3. Scientific outcomes (census of record, v4.3; v4.5 is diagnostic under R1)

**Summary row per model** (§8.2, first row that applies; 626 models; no row is called complete verification):

| Row | Meaning | v4.3 | v4.5 |
| --- | --- | --- | --- |
| 1 | Execution failure | 6 (498, 569, 579, 723, 739, 784) | 5 (579 is outside the v4.5 population) |
| 2 | Missing historical evidence | 0 | 0 |
| 3 | Historical reconstruction discrepancy | 0 | 0 |
| 4 | Confirmed semantic discrepancy | 110 | 110 |
| 5 | Unresolved | 2 (183, 966) | 2 |
| 6 | Partial or conditional | 56 | 56 |
| 7 | Agreement at every tested configuration, with undocumented assumptions or domain flags | 179 | 179 |
| 8 | Agreement at every tested configuration, contract documented | 273 | 273 |

- No model changes row between engines.
- Row 4 breaks down as follows:
  - 108 models are there for a manifest INCONSISTENT row.
  - BIOMD 393 and 608 are there for a Layer 1 FAIL alone.
  - BIOMD 584 has both.
  - Two manifest-inconsistent models (498, 784) sit in row 1 because of execution failure.
- **Evidence levels (v4.3):** E3 470, E2 154, not computed 2. No discrepancy at E1, E2a or E3; panel discrepancy 0.
- **Manifest (v4.3):**
  - Rows: CONFORMING 32,999; INCONSISTENT 346; UNDOCUMENTED 1,475.
  - Models: 110 with an INCONSISTENT row, 292 with an UNDOCUMENTED row, 0 with a domain flag.
- **Layer 1 verdicts (v4.3):**

| Block | PASS | PARTIAL | FAIL | UNRESOLVED | NOT APPLICABLE |
| --- | --- | --- | --- | --- | --- |
| L1-A | 621 | 3 | 0 | 0 | 0 |
| L1-B | 269 | 14 | 3 (393, 584, 608) | 0 | 338 |
| L1-C | 609 | 12 | 1 (393) | 2 (183, 966) | 0 |
| L1-D | 609 | 12 | 1 (393) | 2 (183, 966) | 0 |
| L1-E | 624 | 0 | 0 | 0 | 0 |
| L1-F | 624 | 0 | 0 | 0 | 0 |
| L1-H | 0 | 75 | 0 | 0 | 549 |

- **L1-G (1,058 files):**
  - Census: PASS 1,045, PARTIAL 12, UNRESOLVED 1 (633), FAIL 0.
  - v4.3: PASS 1,043, PARTIAL 13, UNRESOLVED 2 (225, 236), FAIL 0.
  - v4.5: PASS 1,044, PARTIAL 13, UNRESOLVED 1 (633), FAIL 0.
- **Steady state (v4.3):**
  - Regime a: certified compatible 66, demonstrated reduction 7, no initial assignment 550, unresolved 1, missing or not computed 2.
  - Regime b: 64, 9, 550, 1, 2.
- **Endpoint, P1 population (v4.3, regime a):**

| Contract | R < 1 certain | R = 1 certain | R undefined (projected dimension 0) | Undecided | Not computed |
| --- | --- | --- | --- | --- | --- |
| O-abs | 11 | 245 | 361 | 8 | 1 |
| O-alg/O-rel | 15 | 549 | 44 | 17 | 1 |

  The P2 and P4 tables, the ranges (R6) and the pooled tables are in the output.
- **Engines (diagnostic):** 625 models in common, 624 jointly completed. Status crosstab, regime a: 591 certified compatible on both, 15 demonstrated reduction on both, 18 unresolved on both, 0 off-diagonal.
- **Comparator (Layer 3, R5):**
  - 492 historical instances (BM3 450, BM2-B 42). 485 constructed, 7 not run (the 863 time limits and the BIOMD 12 crashes).
  - Historical record: result 484, error 8.
  - Provenance: matches 485, differs 0.
  - Mathematical status: equal as rational functions 479; **inconsistent: equations 6** (BIOMD 716 and 717, abs/panel/rel each).
  - Distinct contents: 460, conflicting 0.
  - Local copies: 2, both not run (863). Runner: 1, matches.

## 4. Two items for the owner (reported, not acted on)

1. **The frozen aggregation output carries no L3-D or L3-F field.** Specification R5 says numerical agreement (L3-F) and the domain flag "are separate fields". The output has the domain flag but no L3-F count, and nothing for L3-D (interpreter consistency). The records hold:
   - L3-F FAIL: 44 instances in 14 models (98, 113, 114, 115, 216, 630, 657, 721, 773, 774, 802, 890, 935, 966).
   - L3-D FAIL: 9 instances (296, 716, 717).

   These verdicts are preserved by copying, not recomputing, in `RECORD_LEVEL_L3_TALLY_2026-12-13.json`, which is labelled as outside the frozen aggregation. Whether this is an aggregation defect or intended scope is the owner's ruling. The aggregator was not modified.
2. **The census-of-record engine timed out on BIOMD 579 here.** v4.3 reconstruction of 579 hit the frozen 240 s analysis limit (row 1), while v4.5 completed it. This is an execution outcome under the frozen limit, not a verdict. It bears on R1 (BIOMD 579) and is reported before any manuscript use.

## 5. Files (production/)

- Archives:
  - `archive_after_pass_A_2026-12-13.tar.gz` (`0773079a…`)
  - `archive_after_pass_B_2026-12-13.tar.gz` (`bd400830…`)
  - `archive_after_pass_C_2026-12-13.tar.gz` (`02322b74…`)
  - `archive_after_pass_D_2026-12-13.tar.gz` (`4e21a561…`)
  - `archive_final_after_aggregation_2026-12-13.tar.gz`, which holds records, claims, guard, log, executions, heartbeats, supervisor ledger, checkpoints, ops ledger, all clearances, launch logs and the aggregation.
- Results and accounting: `AGGREGATION_OUTPUT.json`, `CHECK.json`, `SUPERVISOR_REPORT.json`, `EXECUTION_ACCOUNTING_2026-12-13.json`, `RECORD_LEVEL_L3_TALLY_2026-12-13.json`.
- Clearances: the per-chunk post-clearance JSONs.
- Integrity manifest: `PRODUCTION_INTEGRITY_2026-12-13.sha256`.

No commit, push, packaging or manuscript change was made.
