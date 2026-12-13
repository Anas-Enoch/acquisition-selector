# TORUS cohort driver v1 — integrated driver–aggregator qualification report v1.0

**Date:** 2026-12-12. **Authorisation:** owner decisions D6 (19:41). **Author:** one author wrote the specification, setup,
expectations, driver, qualification scripts and this report. Nothing here is independent verification.
**Stop:** after this report. No production cohort execution, census, extraction rerun, new identifiability solver call,
engine or wrapper change, manuscript revision, packaging, commit or push. R1 remains failed.

## 0. Decision

| Item | Result |
| --- | --- |
| Decision of record (`decide_driver.py`, hashed before the run) | **PASS**: 26 of 26 criteria (inputs, Q1–Q11, K1–K14) |
| Gap between the frozen §9 text and the qualification script of record | Q3 compared 783 of 798 payloads with a direct call. The 15 comparator payloads were skipped. Also unchecked: the comparator order (Q2), duplicate lines (K4) and the runner's source hash (Q7). I found this myself, after the run, by reading the script against §9. No result pointed to it. |
| Supplement S1 (declared and hashed before it ran; the run of record read only) | 5 of 5 as declared: 14/14 Layer 3 payloads equal to a fresh direct call; 14/14 equal to the v3 run-of-record output; runner hash equal; byte order holds; no duplicate key in 969 lines over 13 stores |
| Frozen §9 criterion | **Met, with S1.** The decision of record alone did not test all of Q3. |
| Erratum E1 (pre-code) | Q11 was typed as 494 dry-run entries; the file holds 492. The typed value would have failed Q11. The run used 492. |

What this qualifies: the driver dispatches the frozen components with their bound inputs and records their outputs
faithfully. It also stores, retries, resumes and refuses as specified, and its store is accepted by aggregation v1 + C1.
What it does not qualify: the mathematics of any component (harness, wrapper, engines, exact census, comparator),
cohort-level behaviour such as timings and real timeouts, and any host other than this cloud workspace.

## 1. What ran

| | |
| --- | --- |
| Pre-run hashes | `DRIVER_PRE_RUN.sha256` (5 files), written 20:51:55Z and verified on the Mac 20:52:15Z (5/5) |
| Run of record | `qual/qualify_driver.py qualification_run`, working directory `driver_v1/qsetup` (the qualification bindings hold setup paths relative to it), 20:52:18–20:58:49Z, exit 0, 390.8 s |
| Decision | `qual/decide_driver.py` → `qualification_run/DRIVER_QUALIFICATION_DECISION.json` |
| S1 | `S1/qualify_driver_S1.py qualification_run S1/S1_RESULTS.json`, pre-run hashes verified on the Mac 21:03:59Z, run 21:04:00–21:04:06Z, exit 0 |
| Environment | Python 3.13.18; sympy 1.14.0, libsbml 5.21.2, python-flint 0.9.0, RoadRunner 2.12.0, COPASI 4.49.313, numpy 2.4.4, scipy 1.18.1; Linux x86-64 cloud workspace |
| Components called for real | engines v4.3 and v4.5, harness v3 (Layer 1, L1-G, Layer 3, manifest, L2-C), wrapper v0.3 endpoint, exact census, reader X, item-3 code, aggregation v1 + C1; on fixtures only. Engine v4.4 ran only in the setup, as the census reference. |
| Mocks | K1–K5 and K9–K12 only. Each is labelled MOCK in the record's `components` and in the log. No mock touches a component file. |

Development runs (`dev_runs/q1`–`q3`, kept) preceded the pre-run hashes. Their changes are in the change ledger. Two of
them failed K4 and K13 because of a defect in the qualification script (claim keys serialised differently from record
keys), not in the driver.

## 2. Parts

| Id | D6 | Expected (frozen) | Observed |
| --- | --- | --- | --- |
| Q1 | D1 | `verify` passes; a copy with one hash changed is refused, naming the binding | exit 0; altered copy exit 2, "engine_v43: hash differs …"; `run` on it exit 2, no records written (the refused store holds one log file) |
| Q2 | D2, D13 | 3,756 / 626 / 1,058 + 495 / 4,375 tasks; BIOMD 579 in A and B, not D; both BIOMD 12 instances in C; byte order | as expected; both BIOMD 12 instances carry historical status "error" (the rational right-hand-side message); comparator order checked in S1-d |
| Q3 | D2, D4, D10 | every record present; every payload equal to a direct call | A 300, B 50, C 83 + 15, D 350; all completed; 783 of 783 compared payloads equal to a direct call in a separate process; the other 15 in S1-a/c |
| Q4 | D3 | 176/176 endpoint payloads equal to the v0.3 run of record without `seconds` | 176/176 |
| Q5 | D2 | E1, E2a, E2b PASS on every member; E3 PASS where applicable, NOT APPLICABLE elsewhere | v4.3 and v4.5: 50 members each; E1, E2a, E2b 50/50 PASS; E3 48 PASS, 2 NOT APPLICABLE, 0 FAIL |
| Q6 | D2 | L1-H NOT APPLICABLE exactly where there is no `initialAssignment`, otherwise PARTIAL with the note | per engine: 4 NOT APPLICABLE, 46 PARTIAL with the note; placement checked per file inside Q3 |
| Q7 | D5, D10 | eight verdicts and L3-E flags equal to `results_v3.json`; extraction apart from status; runner hash-only | 14/14; runner payload {role runner, extraction null, L3 null, domain_flag false}; runner hash in S1-c |
| Q8 | D10 | v4.5 statuses equal to the engine statuses of `results_v3.json` on 35 files; verdicts equal to a direct call | 35/35; 83/83 verdicts equal to a direct call (in Q3) |
| Q9 | D11 | `aggregate` accepted; invariants and structural rules hold; a per-model row for every member | exit 0; accepted; CHECK problems []; 50 and 50 per-model rows; 0 missing records |
| Q10 | D8 | passes A and B twice on six members in two stores: identical `record_id`s and payloads | 42 records each, identical |
| Q11 | D4 | data only: map conversion total and one-to-one over the dry-run entries, no unknown role; synthetic panel | 492/492 converted (erratum E1); six known roles; both BIOMD 863 local copies mapped from their originals; panel ["B", "A"] |

For orientation only (fixtures, not science): the qualification store gives summary rows 4: 2, 6: 44, 8: 4 per engine.
The v4.5 table carries the R1 label. L1-G is unresolved on FG14 (both levels) for v4.3, as in the fixture design.

## 3. Controls

| Id | D6 | Expected (frozen) | Observed |
| --- | --- | --- | --- |
| K1 | D6 | MOCK sleep 60 s under 2 s: `time limit`, payload null, not rerun | as expected; resume ran 0 |
| K2 | D6 | MOCK raise: `crash` with the text | "RuntimeError: mock crash" |
| K3 | D6 | MOCK exit 137: `crash`, "worker died (exit code 137)" | as expected |
| K4 | D7, D9 | MOCK kill at the 9th task of 6 members, resume: kept records, attempt 2, identities as uninterrupted, no duplicate | 8 records then one open claim; resume exit 0; attempt 2; identities equal; no duplicate line (S1-e) |
| K5 | D9 | MOCK kill twice on one task: terminal crash "lost process …", further resume runs nothing | runs exit −9, −9, 0; "lost process: no terminal record after 2 attempts"; a fourth run ran 0 |
| K6 | D7 | torn final line: quarantined, rerun, log event | 1 line quarantined; 1 task rerun; 1 log event; identities equal |
| K7 | D7 | one byte changed in a middle record: "store corruption", store unchanged | line 4 of 6, 1 byte; exit 4; store unchanged apart from the log |
| K8 | D9 | second terminal record: `DuplicateRecord`, store unchanged | as expected |
| K9 | D12 | missing provenance (MOCK extraction copy without `sha256`): "not recorded" 1 | provenance {matches 0, differs 0, not recorded 1}; CHECK problems [] |
| K10 | D12 | MOCK Layer 1 L1-C FAIL with reference disagreement: "no row applies" with reason and columns; I8 holds | as expected; listed with its reason; CHECK problems [] |
| K11 | D12 | MOCK rerun crash: `crash` with available {E1, E3}; evidence "not computed", kept; row 1 | as expected |
| K12 | D12 | MOCK L3-E NOT APPLICABLE: "status not determined by R5", listed with its evidence | as expected; CHECK problems [] |
| K13 | D9 | `--max-seconds 0` repeated: one task per run, no open claim, identities as uninterrupted | 12 runs of one task, then 0; no open claim; identities equal |
| K14 | D14 | a log event per terminal record; bindings verified at start and end; environment complete | 798 events for 798 records; start/end ×4; environment keys complete |

## 4. Supplement S1

Declared in `S1/DRIVER_QUALIFICATION_SUPPLEMENT_S1.md` before it ran, with fixed expectations and a fixed rule. The
original decision is kept as produced.

| Id | Check | Result |
| --- | --- | --- |
| S1-a | the 14 Layer 3 payloads against a fresh direct call of the frozen `eval_case`. The namespace and arguments are built by the S1 script from the hash-checked harness file and the specification text. The full payload is compared. | 14/14 equal |
| S1-b | `layer3_detail` against `results_v3.json` `layer3[case]`, without the keys `expected` and `matrix` that the v3 run added afterwards | 14/14 equal |
| S1-c | runner record: payload, and record hash equal to the bound source and to `julia/extract_models.jl` in `HARNESS_v3.sha256` | equal (`72d3cdc5…`) |
| S1-d | pass C order on the production template (1,058 L1-G, 495 comparator) and on QINV (83, 15) | byte order, grouped by kind |
| S1-e | raw lines of every store of the run | 13 stores, 969 lines, no key twice |

The run's results, decision and log had the same hashes before and after S1.

## 5. Coverage of D1–D14

| D6 | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| D1 | exact bindings | Q1; every record's `components` and `inputs` | met |
| D2 | dispatch and applicability | Q2, Q3, Q5, Q6, S1-d | met (plan only on the cohort inventory) |
| D3 | faithful wrapper transfer | Q4 | met |
| D4 | all record kinds | Q3, Q11 | met; the case table is checked on data only |
| D5 | provenance apart from status | Q7, K9 | met |
| D6 | absent, partial, failed, timed-out | K1, K2, K3, K11 | met by mocks; no real cohort timeout |
| D7 | interruptions | K4, K6, K7 | met; host power loss not shown |
| D8 | determinism | Q10, K4, K13 | met on one machine |
| D9 | retry and resume | K4, K5, K8, K13, S1-e | met |
| D10 | component outputs equal records | Q3 (783), S1-a/b/c (15), Q7, Q8 | met with S1 |
| D11 | end-to-end ingestion | Q9 | met |
| D12 | the three untested cases and missing provenance | K9, K10, K11, K12 | met; K10 and K12 by mocks only, as the frozen components cannot reach them |
| D13 | BIOMD 12, BIOMD 579, denominators, R1 | Q2; R1 labels on v4.5 tables in the aggregation | met; BIOMD 12 records are not produced in qualification |
| D14 | logging and integrity | K14; pre- and post-run hashes | met |

**A reading for the owner to confirm or reject.** D6 §D allows mocks "only for timeout, crash, interruption and
corruption tests". K9 (a mock extraction copy without `sha256`), K10 (no row applies) and K12 (outside R5) use mocks for
other purposes. They do so because the frozen components cannot produce those cases. Without these mocks D6 §B's three
cases would stay untested. This reading was frozen in the coverage matrix before implementation, but the owner has not
ruled on it.

## 6. Integrity (details in `POST_RUN_INTEGRITY_DRIVER_v1.md`)

After the run and after S1, no frozen file has changed on either machine. Cloud: every freeze manifest verifies in full
except COHORT_FREEZE v1.0 (40/57) and supplement D1 (13/17), whose other entries are absent from the cloud mirror (no
content failure). Also in the cloud: harness 8/8, wrapper 7/7, engines v4.3, v4.4 and v4.5 as bound, and the pre-run
files of aggregation v1, C1, the driver and S1. On the Mac every freeze manifest verifies in full. The harness manifest
there is 7/8 by path and 8/8 by content: `julia_extraction_v3.jsonl` sits at the folder top, not in `extraction/`, with
the recorded hash (left where it is). Git HEAD is `5f0123b`, with the same five tracked changes as before this round;
nothing is committed.

## 7. Production (anticipated; not executed)

Commands, from the folder holding `impl/`, with `B_PROD` the completed production bindings (template
`B_PROD_TEMPLATE.json`: the four `dirs` paths and the `case_table` hash must be filled in):

```
python -I -B impl/build_case_table.py --bindings B_PROD --out CASES.json --maps MAPS
python -I -B impl/cohort_driver.py verify --bindings B_PROD
python -I -B impl/cohort_driver.py run --bindings B_PROD --pass A --out RUN --max-seconds 540
python -I -B impl/cohort_driver.py status --out RUN
python -I -B impl/cohort_driver.py aggregate --bindings B_PROD --out RUN
```

The specification's step 2 omits the `--maps` argument that `build_case_table.py` requires. That is an error in the
specification text; the implementation follows the bindings note ("maps: written by build_case_table.py"). After the case
table is built, its hash goes into `B_PROD`, and `verify` then checks every binding.

**Pass order:** A, then B, then C, then D. Each pass is repeated in chunks until `status` shows no remaining task, then
`aggregate`. Exit codes: 0 done or ok; 2 bindings refused; 3 aggregation not accepted; 4 store corruption.

**Resources** [estimate, protocol §11]:
- time: A under 1 h, B 3–8 h, C under 2 h, D about A + B; 24 h approved;
- disk under 2 GB; memory as the harness.

On fixtures, A took 70 s for 50 members, B 5 s, C 4 s and D 72 s. Fixture models are small, so this does not predict
the cohort. The cloud workspace stops background programs soon after a reply, so production runs as foreground chunks
of at most 9 minutes, each resumable. The Mac's VM lacks RoadRunner and COPASI and is not a target.

**Transfer** from the Mac:
- the snapshot `biomodels_cache_ebi_full/` (1,058 files, 15.5 MB compressed);
- the 495 Julia sources (0.5 MB);
- the two `predictions.json`.

**Stopping conditions:**
- the 24 h budget is spent: stop and report coverage;
- a wrapper defect: stop and go to the owner;
- a binding mismatch: refused at start;
- store corruption: stopped;
- one retry only after a lost process; nothing corrected silently; no result-dependent exclusion.

## 8. Limits

- **Not independent.** One author. Agreement between records and direct calls shows dispatch and transfer, not the
  correctness of any component.
- **L1-H cannot be formed for cohort models** with the frozen harness. The 76 census models with an
  `initialAssignment` stay PARTIAL on L1-H and cannot reach rows 7–8.
- **Unreachable cases.** "No row applies" and "status not determined by R5" cannot arise from the frozen components.
  They are qualified by mocks only.
- **Bounded Layer 1 outcome counts.** The rounding and term-scaled split are bounds from harness counters. They do not
  move the summary row.
- **The cohort case table is qualified on data only.** Its first use on cohort sources is in production.
- **Paths.** The qualification bindings hold setup paths relative to `driver_v1/qsetup`, so the qualification must run
  from there. Production bindings should use absolute paths.
- **One machine.** Determinism and timing are shown in this cloud workspace only.

## 9. For the owner

1. Accept or reject the decision: PASS of record, with S1 closing the Q3 gap.
2. Rule on the mock reading in §5 (K9, K10, K12).
3. Note the specification's missing `--maps` in step 2 (§7). Correcting it is a documentation erratum.
4. Production stays unauthorised. D6 §F's stop holds.

## 10. Files

Listed with hashes in `DELIVERABLES_DRIVER_v1.sha256`:
- the frozen specification and record schema, attached as frozen: `COHORT_DRIVER_SPECIFICATION_v1.md` and
  `RECORD_SCHEMA_v1.1.json`;
- the coverage matrix, the bindings, the expectations and errata E1 and E2;
- `IMPLEMENTATION_MANIFEST_DRIVER_v1.md`, `CHANGE_LEDGER_DRIVER_v1.md` and `POST_RUN_INTEGRITY_DRIVER_v1.md`;
- the run of record and S1 outputs.
