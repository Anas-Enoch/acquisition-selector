# TORUS cohort driver v1 — change ledger (D6 round)

Every change in this round, in order. "Before freeze" means before `COHORT_FREEZE_v1.0_SUPPLEMENT_D6_DRIVER.txt`
(verified on the Mac 20:11:14Z). "Before pre-run" means before `DRIVER_PRE_RUN.sha256` (20:51:55Z). Nothing in this
ledger touched a frozen component, the manuscript or git history.

## A. Aggregation v1 correction C1 (separately recorded, hashed and regression-tested)

| # | Change | Record |
| --- | --- | --- |
| A1 | Aggregation v1 → v1 + C1: R1 labels on every standalone v4.5 table; "not recorded" provenance; "no row applies" with reason and columns; `evidence_available`; `not_determined_by_R5`; I8 explicit accounting; S2 for every v4.5 table; historical error accounting (rows vs distinct failed instances) | `aggregation_v1/C1/AGGREGATION_v1_CORRECTION_C1.md` `0cea4ca1…`; pre-run `C1_PRE_RUN.sha256` (Mac 19:51:51Z); regression PASS 19:51:52–55Z; supplement D6_C1 |

## B. Specification and setup, before freeze

| # | Change | Reason |
| --- | --- | --- |
| B1 | v4.5 `_worker(path, seed, q, ack)` protocol (guard message, ack, then result) written into §4 and the setup | v4.5 differs from v4.3 and v4.4 |
| B2 | setup: end of file from a dead child treated as a crash | `r` was left unset |
| B3 | four fixture files without `initialAssignment` (F01, F11 × L2V4, L3V1) added to the population | Q6 had no NOT APPLICABLE branch |
| B4 | `make_bindings_v1.py`: placeholder hash check (`or True`) replaced by the harness-manifest check | the placeholder passed everything |

## C. Errata after freeze, before any driver code

| # | Erratum | Record |
| --- | --- | --- |
| C1 | E1: Q11 dry-run entries 494 → 492; local copies mapped from their originals' dry-run maps; model from the dry-run `sbml` field | `DRIVER_v1_ERRATUM_E1.md` `731e41b4…`, `QUAL_EXPECTATIONS_DRIVER_v1_ERRATUM_E1.json` `1fee2967…`; Mac 20:12:37Z |
| C2 | E2: `dirs.runner_sources`; a runner path resolves to `runner_sources/basename` | `DRIVER_v1_ERRATUM_E2.md` `876d4299…`, `B_QUAL_E2.json` `fc6104c5…`; Mac 20:14:47Z |

## D. Driver, during development (before pre-run)

| # | Change | Found by |
| --- | --- | --- |
| D1 | `_reconstruction`: corrected inputs expression | development run |
| D2 | `_prepare` moved before data verification (comparator hash checks need the case table) | development run |
| D3 | case-table panel line corrected | data check |
| D4 | MOCK label set only on the attempt where the mock acts | K4 identities would otherwise differ from an uninterrupted run, by the label alone |

## E. Qualification scripts, during development (before pre-run)

| # | Change | Found by |
| --- | --- | --- |
| E1 | two dead lines removed | reading |
| E2 | output directory made absolute | dev run 1 failed at Q9 (the driver runs from `qsetup`) |
| E3 | claim keys re-serialised to the script's own key form | dev run 1 failed K4 and K13: claim keys and record keys were serialised differently in the script, not in the driver |
| E4 | dry-run and population files hash-checked against the freeze (`09fda787…`, `7d64f424…`) | reading |
| E5 | K7 counts changed bytes (must be 1) | reading against §9 "one byte changed" |
| E6 | expectations (`8d9da42b…`) and `results_v3.json` (`9254103a…`) pinned | dev run 3 showed both unpinned |

Development runs `dev_runs/q1` (K4 and K13 fail: E3), `q2` (PASS) and `q3` (PASS) are kept in the cloud workspace and are not transferred to the Mac or listed in the deliverables manifest.

## F. After the run of record

| # | Change | Record |
| --- | --- | --- |
| F1 | Supplement S1, declared and hashed before it ran: closes the gap between the frozen §9 text and the qualification script of record (Q3 comparator payloads, Q2 comparator order, K4 duplicates, Q7 runner hash). The run of record and its decision were not changed. | `S1/DRIVER_QUALIFICATION_SUPPLEMENT_S1.md` `07c94b86…`, `S1_PRE_RUN.sha256` `396954b8…` (Mac 21:03:59Z); result 5/5 |
| F2 | S1 script: the decision of record is read only if present | dev check on `dev_runs/q3`, before S1's pre-run hash |

## G. Open, not changed

| # | Item |
| --- | --- |
| G1 | Specification §10 step 2 omits `--maps`, which `build_case_table.py` requires. This is a documentation erratum and is not corrected here. |
| G2 | On the Mac, `fixture_qualification_v3/julia_extraction_v3.jsonl` sits at the folder top, not where `HARNESS_v3.sha256` names it (`extraction/`); the content hash is equal. Left as found. |
| G3 | Qualification bindings use paths relative to `driver_v1/qsetup`. |
