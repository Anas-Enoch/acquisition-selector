# TORUS cohort semantic audit — production aggregation v1: qualification report

12 December 2026. Owner ruling D5. **Decision: PASS** (`QUALIFICATION_DECISION_AGGREGATION_v1.json`), with one amended expected
value (erratum E1, section 2). This qualifies an aggregation of records. It does not qualify a cohort driver, runs no cohort model,
and verifies no mathematics independently. Record checks compare records with their own fields and the inventory.

## 1. Sequence

| UTC | Step | Evidence |
| --- | --- | --- |
| 19:23:16 | Freeze D5 (specification v0.2, record schema, synthetic records, expectations, coverage matrix, D5 record) verified on the Mac, 11/11; no aggregation code existed | `COHORT_FREEZE_v1.0_SUPPLEMENT_D5.txt` `d4a3e4d4…` |
| 19:27:56 | Erratum E1 to the expectations verified on the Mac, 1/1; no aggregation code existed | `COHORT_FREEZE_v1.0_SUPPLEMENT_D5_E1.txt` `d7bfa5a8…` |
| — | Implementation; three development runs kept (`dev_runs/`) | section 5 |
| 19:34:37 | Implementation and decision script hashed | `AGGREGATION_v1_PRE_RUN.sha256` `c03963fb…` |
| 19:34:50 | Those hashes verified on the Mac, 6/6 | — |
| 19:34:53–55 | One run of record (2.6 s), then the decision script; implementation hashes 6/6 before and after | `qualification_run/`, `POST_RUN_INTEGRITY_AGGREGATION_v1.txt` |

## 2. The one amended expected value (erratum E1)

While I was writing the inventory reader, before any aggregation code or output existed, I found that the frozen expectation
"BM2-B historical errors" was incomplete. I had typed only the two BIOMD 12 rows. The frozen BM2-B result file (`ef996036…`)
holds five `__error__` rows: the two BIOMD 12 LoadErrors plus three timeouts (863 abs, 863 rel, 076 abs). Specification §3.1 records every error row. Erratum E1 corrects the value and adds the three BM3 timeout rows (`a2ec3ac8…`), which no
typed cell covered. Both were frozen on the Mac before any code existed. The expectations file is unchanged. **Under the cell as
originally typed, the inventory part fails on this one key**; the decision records that (`erratum_E1_original_typed_cells`).

## 3. Results of the run of record

| Part | Criterion | Result |
| --- | --- | --- |
| Inputs | expectations, erratum, synthetic inventory and records, v0.3 run of record, input-building payloads are the frozen files | 6/6 |
| 1 Inventory | builder reproduces each frozen count from the frozen files only (TSV, populations record, census JSONLs v4.3/v4.5, item-3 results, both historical result files), each hash-checked | 19/19 keys, with E1 |
| 2 Ranks | exact rank of the parameter rows of `g`, and of `g ∩ {w_x = 0}`, equals the record's projected `g` in both regimes | 380/380 blocks (v0.3 acceptance 176, targeted 116, corrective 80, input building 8), 0 mismatches |
| 2 Empty domain | no-admissible blocks at their hand values (B3a, C2b, B6c under b; both SBML levels, both engines, both contracts) | 20/20 at `[2, 0]` |
| 3 Synthetic | accepted; 82 typed cells, 31 per-model rows, invariants I1–I11, structural rules S1–S3 | 0 problems |
| 4 Input mutations | expected refusal class or expected counts | 19/19 |
| 5 Output mutations | rejected by the output check; unmutated output passes | 12/12; passes |

Refusal classes observed, one each as expected: conflict (IM02), population (IM03, IM11), hash (IM04), payload (IM05–IM08,
IM14–IM16, IM18), engine (IM10), schema (IM13), producer (IM17). Accepted as expected: IM01 (a removed record stays in every denominator
as missing), IM09 (changing the frozen L2-C field leaves the output byte-identical), IM12 (a removed BIOMD 12 record keeps its
denominator), IM19 (a second identical duplicate is counted once). Output mutations caught by typed cells and invariants together, except
OM06 (an unresolved block dropped from an untyped stratum) and OM12 (a pooled interval inconsistent with its sums in an untyped table),
which only the invariants catch, as designed. OM04 (percentages over P2 removed) and OM11 (frozen L2-C value written) are caught by
structural rules S1 and S3.

## 4. What was implemented

`impl/aggregate.py` is a pure function of inventory and records: validation in the order schema, producer, engine, population, hash,
conflict, payload; populations P1–P4, with three-valued membership, the four scope classes, and the inventory first; the endpoint tables of
§6 per engine, contract and regime; per-model rows with the §8.2 precedence; evidence, Layer 1, manifest, L1-G, steady state,
comparator and engine tables. `impl/agg_ranks.py` computes the ranks in exact rational arithmetic. `impl/inventory.py` builds
the cohort inventory from frozen files only. `impl/check_output.py` is the output check. `impl/qualify.py` and `impl/decide.py` run
and judge the qualification. The aggregator never reads `frozen_l2c`, never applies a cap, and reads the upper ends as recorded.

## 5. Readings made during implementation, and cases not reached

None of these defines a new scientific quantity. Five are readings of record fields. Three cover cases no synthetic record reaches;
there the code reports the case and does not classify it. They are listed so the owner can rule on them before the cohort driver.

- **Dependent targets (§6.8)** = `in_scope`, the coordinate targets of in-scope dependency assignments. This is the only field of
  which the wrapper's `dependent_targets_changing_along_L` is a subset, so "of which changing" holds. Auxiliary targets
  (`auxiliary_in_scope`) are not counted. The typed value (10) was derived before code; it is reproduced.
- **Identically zero movement** = the wrapper's movement value `"identically zero"` (`cw_endpoint.py`).
- **Comparator provenance** "matches" when every hash a record carries equals the inventory hash. A wrong record hash is refused,
  so "differs" can arise only from the extraction's own hash.
- **R1 stamp**: on `endpoint.v4.5`, `engines`, and a top-level `labels` entry naming every v4.5 table. The frozen cell shapes
  of the summary-row and steady tables admit no extra key.
- **Per-content comparator statuses** are reported at `comparator.contents`. The typed `distinct_contents` cell has only the count
  and the conflicting list.
- *Not reached:* a model with no completed reconstruction record gets evidence level **"not computed"** (R4 defines none).
- *Not reached:* a model for which no row of the frozen §8.2 table applies (a Layer 1 FAIL whose references disagree) is
  listed under **"no row applies"**; invariant I8 flags it.
- *Not reached:* a source instance outside every case of R5 gets mathematical status **"status not determined by R5"**.

The qualification driver also changed between development runs 2 and 3. It had matched empty-domain hand values only for
`_L3V1` files; it now matches them per model across both SBML levels, which raised the number of compared blocks from 10 to 20. The
aggregator was not changed by this.

## 6. What this qualification does not show

- That a cohort driver fills the schema correctly. No driver exists; that is the next gate.
- Anything about real Layer 1, manifest, steady-state, reconstruction or L1-G content. Those synthetic values are invented. The
  endpoint payloads are real v0.3 outputs of qualified cases, but none of them is a cohort model.
- Independence. One author (Claude) wrote the specification, the synthetic records, the expectations, the erratum and the code.
  The arithmetic check found four errors in my typed ratio-class cells before the freeze, and the inventory reader found the E1
  defect. Agreement between parts I wrote is not independent verification.
- Mathematical correctness of any endpoint.

## 7. Integrity and scope

Unchanged after the run: draft v0.1 (`0ba0508f…`), D4 (`d2150f9e…`), wrapper v0.3 (7/7), the v0.3 run of record (`96848931…`), engines
v4.3 (`f50f5049…`) and v4.5 (`7cf19f2b…`), harness v3 (8/8), freeze D5 (11/11) and D5-E1 (1/1). Nothing was committed, pushed or
packaged for publication. No cohort model was read or run, and no wrapper, engine, harness or manuscript file was touched. R1 remains failed.
The reviewer's technical approval is not the owner's adoption of D1, D3, D4 or D5; that adoption is still outstanding.
