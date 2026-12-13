# Production aggregation v1 — minimal correction C1 (ruling D6 A and B)

12 December 2026. Declared and hashed **before** any code is changed. The qualified v1 code in `aggregation_v1/impl/`
(`AGGREGATION_v1_PRE_RUN.sha256`, `c03963fb…`) stays as it is. The corrected copy goes in `aggregation_v1/impl_c1/`.
Nothing in this correction changes a count, a population, a status, an interval or a percentage of the qualified
aggregation. It adds labels and retained evidence, and it splits one class that was folded into "matches".

## 1. Changes

| # | Ruling | Change | Effect on the v1 synthetic output |
| --- | --- | --- | --- |
| 1 | A: every standalone v4.5 table retains the R1 limitation | a `label` key holding the R1 text in `per_model.v4.5`, `summary_rows.v4.5`, `evidence.v4.5`, `layer1.v4.5`, `manifest.v4.5` and `steady.v4.5`; key `v4.5_column_label` in `l1g` | seven keys added, nothing else (section 2) |
| 2 | A: missing required provenance is never a match | a constructed historical instance whose extraction record carries no `sha256` is counted "not recorded" (key present when non-zero). The record's own `sha256` stays required by validation, as in v1 | none (no synthetic record lacks it) |
| 3 | B2 and I8 | a model to which no row of the frozen §8.2 table applies gets `no_row_applies`: the reason (the Layer 1 blocks that FAIL with references disagreeing) and the six columns A–F. `summary_rows[e]["no row applies"]` lists `{file, reason}`. The output check (I8) accepts an unclassified row only when it is listed with its reason, and flags any other missing row as silent omission | none |
| 4 | B1 | a model whose reconstruction record is not completed keeps evidence level "not computed". When the record carries `execution.available` (E-levels the driver could form before the failure), the per-model row shows them as `evidence_available`; they enter no count | none |
| 5 | B3 | instances with status "status not determined by R5" are also listed under `comparator.not_determined_by_R5` with their construction, Layer 3 verdicts and domain flag (key present when non-empty) | none |
| 6 | A: error rows against failed instances | `inventory.historical_error_accounting(paths)`: per family, error rows, instances with an error, models with an error. `counts()` is unchanged | none (new function) |

Column F for a model (change 3) lists the comparator instances whose file name starts with the model's BIOMD
identifier and `_S_`, with their provenance and mathematical status. Readings that need no code: auxiliary targets
already enter P2 (`in_scope ∪ auxiliary_in_scope`), and identically zero movement is already counted apart and never as
a movement.

## 2. Declared differences (`C1_DECLARED.json`)

On the frozen synthetic set the corrected output differs from the v1 output of record (`SYNTHETIC_AGGREGATION_OUTPUT.json`,
`17132b74…`) by exactly the seven added keys of change 1, each holding the R1 text. Two typed cells of the expectations
change shape accordingly, `["summary_rows","v4.5"]` and `["l1g"]`. Their amended values are declared here and the frozen
expectations file is not edited.

## 3. Regression test (`impl_c1/regress_c1.py`)

1. The corrected output on the synthetic set, compared path by path with the v1 output: the differences are exactly the
   declared ones.
2. The 82 cells with the two declared amendments, the 31 per-model rows (the `label` key excluded from the model set), and the invariants and
   structural rules: no problem.
3. The 19 input mutations: the same outcome as in the v1 run of record (refusal class or accepted with the same cells).
4. The 12 output mutations, plus OM-C1 (a per-model row set to no row without being listed): every one rejected. The
   unmutated output passes.
5. Four controls with typed outcomes (`C1_DECLARED.json`): K1 missing extraction hash; K2 a Layer 1 FAIL with references
   disagreeing; K3 a reconstruction record that crashed with available E-levels; K4 a Layer 3 profile outside R5.
6. `historical_error_accounting` on the frozen files: the typed counts.
7. The v1 inventory and rank parts are rerun with the corrected code and must give the v1 results.

No partial pass.
