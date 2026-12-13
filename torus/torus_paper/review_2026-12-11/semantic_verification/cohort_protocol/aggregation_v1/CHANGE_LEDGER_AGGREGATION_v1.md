# Production aggregation v1 — change ledger

12 December 2026. Append-only. Draft v0.1 (`0ba0508f…`) and D4 (`d2150f9e…`) unchanged.

| # | Item | Change | Before code | Ruling or reason |
| --- | --- | --- | --- | --- |
| 1 | Specification | v0.2 written from draft v0.1 with OC1–OC10 and the D5 additions; 13 entries in its §0 | yes (freeze D5) | D5 A, B |
| 2 | Specification §6.6, §7 | exclusion order, mass source, steady-state classes and the three comparator labels stated before freezing | yes | A2 §3 governs the "constructed" label |
| 3 | Record schema | `RECORD_SCHEMA_v1.json`: seven kinds, keys, producers, applicability, refusal classes | yes | D5 B |
| 4 | Synthetic records | 243 records, 18 inventory models, 10 comparator paths; endpoint payloads verbatim from the v0.3 run of record and two input-building outputs | yes | D5 B (extend the existing population) |
| 5 | Expectations | hand-typed; four ratio-class cells corrected by their own arithmetic check before freezing | yes | — |
| 6 | Expectations, erratum E1 | "BM2-B historical errors" completed (2 → 5 rows); "BM3 historical errors" added (3 rows); original file unchanged; report shows the original cell's outcome | yes (19:27:56Z) | defect found while writing the reader |
| 7 | Coverage matrix | which cell, invariant or rule covers each ruling and mutation; what is not shown | yes | D5 B |
| 8 | Implementation | `impl/`: aggregate, agg_ranks, inventory, check_output, qualify, decide | — | D5 C |
| 9 | Readings | dependent targets = `in_scope`; identically zero = movement value of the wrapper; provenance; R1 stamp placement; per-content statuses at `comparator.contents` | — | report §5 |
| 10 | Not reached | evidence "not computed"; summary row "no row applies"; R5 "status not determined by R5": reported, not classified | — | for the owner before the cohort driver |
| 11 | Qualification driver | empty-domain hand values matched per model over both SBML levels (dev run 2 → 3); 10 → 20 blocks compared | — | stricter check; aggregator unchanged |
| 12 | Integrity record | manifest denominators count file entries only (the wrapper and harness manifests open with an untagged title line) | — | sha256sum reported "improperly formatted", not a failure |
| 13 | Run log | the stdout summary of the run of record was not saved (tee before the folder existed); the results JSON holds every value | — | recorded, not repeated |
