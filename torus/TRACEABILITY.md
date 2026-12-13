# Claim-to-artifact traceability

Each row groups the claims of one part of the manuscript and gives:
- the records the claims rest on (paths in this package);
- the record-level check that reconstructs them, with its outcome when this version was built. The checks that read
  the manuscript text were run with the final manuscript sources supplied through `--tex`; readers without the sources
  see them as SKIPPED;
- how the computation could be re-executed, and when it last was;
- what cannot be reproduced.

The finer, number-by-number mapping is in the claim–evidence ledgers:
- `torus_paper/review_2026-12-13_d16a1/CLAIM_EVIDENCE_LEDGER_D16A1.md` (with the D15 and D16 ledgers it incorporates);
- the outputs of the checkers named below.

Outcome codes:

| Code | Meaning |
|---|---|
| **PASS** | The record-level check passed. |
| **PASS\*** | Every value matches its record, but some phrases searched by a checker written for an earlier manuscript state were reworded. They are adjudicated in the table at the end. |
| **none** | No record-level check in this package covers the claim. |

| # | Manuscript part | Claims | Records | Record-level check (outcome when this version was built) | Re-execution (not run for this version) | Cannot be reproduced / limits |
|---|---|---|---|---|---|---|
| 1 | Sect. 4.2, Table 2 | 1058 files, 626 analysed; reasons for not analysing | `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl`; `lie/runs/ebi_user_full_v43/`; `torus_paper/review_2026-11-30/v44_guard_scan.jsonl` | `v120_records`: census figures, 62 lines identical to `tests/expected/` (run-time line excluded); v4.4-derived records rebuilt byte for byte (PASS) | `./reproduce.sh --full` (census rerun with v4.3, guard scan); last run 1 Dec 2026, Linux: 1056 of 1058 records agree, BIOMD 579 and 723 time out | October 2026 macOS run: package versions not recorded; time-limit outcomes depend on the machine |
| 2 | Sect. 5.1–5.4, 5.6, Table 3 (formal census), Discussion | Prevalence, floors, panels, selection, synergy, stalls | as row 1 | `v120_records` (PASS); `census_text`: 29 facts, 25 phrases found, 4 reworded (PASS\*) | as row 1 | as row 1 |
| 3 | Sect. 4.4, 5.2 | Validity gates (gate 1 in 615 models, all its conditions in 618; trajectories; controls) | as row 1 | `census_text` (PASS\*: "exactly in 615" reworded in D16) | as row 1 | Gate verdicts of BIOMD 704, 985 and 182 differ on Linux; the steady-state numeric dimension of BIOMD 385 differs |
| 4 | Sect. 2.3 | Exact rational recomputation of the six integers per model and regime: exact and floating-point values agree in every analysed model (7,536 of 7,536 integers in the record) | `torus_paper/review_2026-11-30/exact_census*`, `EXACT_CENSUS_RESULT_v0.1.md`, `FREEZE_2026-11-30.txt` | none | `./reproduce.sh --only exact` (about 3 min); last run 11 Dec 2026, Linux: summary identical | — |
| 5 | Sect. 2.4, 5.3 | Units comparison: scalings that no change of units produces in at least 329 of 625 models (dynamic) and at least 566 (steady state) | `torus_paper/review_2026-11-30/units_v44/` | none | `./reproduce.sh --only units`; last run 11 Dec 2026: identical | — |
| 6 | Sect. 4.5, 6.1, Table 4 | Exception audit BM2-A (12 models, 60-digit arithmetic) | `lie/bm2/EXCEPTION_REGISTER.json`, `SYMMETRY_CERTIFICATES.json`, `BM2A_REPORT.md` | none | `lie/bm2a_exceptions.py` (`docs/v1.2.0/README.md` Sect. 4); `light385.py`, `light426.py` need their absolute paths edited | The original run used the mirror files, which are not included |
| 7 | Sect. 4.6, 6.2 | ODE-level comparison: 487 rational models; equality in 482; gaps in BIOMD 320, 321, 463 and 863; BIOMD 239 unresolved; desr cross-check | `torus_paper/review_2026-12-01/ode_scaling_results.jsonl`, `desr_check.jsonl`, summaries, `FREEZE_ITEM3*.txt` | `odelevel_text`: 24 facts, all found (PASS) | `./reproduce.sh --only ode` (about 5 min) and `--only desr`; last run 1 Dec 2026 (desr) and 11 Dec 2026 (ode), Linux | The code versions v0.2 and v0.3 hashed in `FREEZE_ITEM3_A1.txt` are not preserved. One state of the specification hashed there is not a prefix of the final text: the freeze record says the text was corrected after a partial summary had been read. |
| 8 | Sect. 4.7, 6.3, Table 5 | BM2-B with StructuralIdentifiability.jl: no contradiction (H1); completeness 41/58, 37/42 runs (H2); BIOMD 863 inconclusive | `bm2b_sijl/` (Julia inputs, verdicts, comparison), `lie/bm2/BM2B_*` | `v120_records`: totals identical, one known message difference for BIOMD 863 (PASS) | `cd bm2b_sijl && python3 run_bm2b_resume.py` (needs Julia and SI.jl v0.5.34) | Raw logs of the second batch were deleted; BIOMD 863 timed out |
| 9 | Sect. 4.8, 6.4 | BM3: A1 2337 of 2337 panels; B1 0 contradictions in 447 runs; **B2 failed, 124 of 149**; B3 0 exceptions | `lie/bm3/`, `bm3_sijl/` (inputs, verdicts, comparison, logs) | `v120_records`: comparison and summary identical (PASS); `bm3_text`: 14 facts, all found (PASS); `patch13_text`: values 447, 124 of 149, 97 and 25 present, phrases reworded in D15–D16 (PASS\*) | Part A: `./reproduce.sh --only bm3_exact` (last run 2 Dec 2026); Part B: `bm3_sijl/run_bm3.py` with Julia (about 3 h) | Julia version of the tool runs not recorded; BIOMD 863 timed out in all three scenarios |
| 10 | Sect. 4.1 (status), Suppl. S4–S5 | CA-1 and engine v4.5: acceptance R1 failed (BIOMD 579), R2–R4 passed; 625 completed v4.5 records; BIOMD 579 facts | `tests_v4_5/acceptance/`, `lie/runs/ebi_user_full_v45/`, `lie/runs/diag_*`, `torus_paper/review_2026-12-11/TORUS_V4_5_ACCEPTANCE_REPORT_*`, `TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0*.md` | `patch13_text`: 99 checks, 97 OK; the 2 failures are phrases reworded in D15–D16 (PASS\*); `manuscript_hashes`: the CA-1, engine, v4.5-record and acceptance hashes of Table S3 resolve (PASS) | v4.5 full run on the Mac (`README.md` Sect. 4) | R1 failure on the Mac's timing; float shifts in 211 files unexplained; the 1800 s cloud run of BIOMD 579 is exploratory and excluded |
| 11 | Suppl. S2–S3 (formal steady-state counts and selection), Table 3 (reduced pool) | Formal versus reduced-pool counts on the same 625 models; 608 and 323 as exact formal counts | v4.4-derived and v4.5 records | `patch13_text` (PASS\*) | as rows 1 and 10 | Observational counts are lower bounds conditional on existence (as stated in the manuscript) |
| 12 | Suppl. S7, Table S3 | Exact census v0.2: blocked sets equal in 625 of 625 (R3); reduced rank and floor equal in 625 of 625 | `torus_paper/review_2026-12-11/exact_census_v0_2/` | `patch13_text` (PASS\*); `manuscript_hashes`: four Table S3 hashes resolve (PASS) | `exact_census_v0_2_r3.py run …`, `exact_census_v0_2_reduced.py run …` | R3 is implementation consistency only; the reduced check depends on the shared model translation; the run command lines were not recorded |
| 13 | Sect. 6.4, Suppl. S7 | BM3 Part A on the reduced pool: 621 and 620 panels; A1 620 of 620; A2 470 computed, 466 agree; 475 equal, 145 different panels | `torus_paper/review_2026-12-11/bm3_partA_reduced/` | `patch13_text` (PASS); `manuscript_hashes`: protocol and results resolve (PASS) | `bm3_partA_reduced.py run …` | A2 not evaluated for 138 non-rational models, 11 bound-only models and BIOMD 239 |
| 14 | Suppl. S6 | Exploratory steady-state extension: strictly larger algebra in 253 of 626 | `torus_paper/review_2026-12-11/census_probe.jsonl`, `TORUS_REVIEW_CHECK_2026-12-11.md` | `patch13_text`: probe note and output hash prefixes (PASS); `manuscript_hashes`: `d7ed7ace…`, `fdac33d3…` resolve | `torus_paper/review_2026-12-11/*probe*.py` (exploratory, unfrozen) | Exploratory; not adopted |
| 15 | Sect. 4.9, 6.5, 7.3, Table 6, Suppl. S8, Tables S4–S5, abstract | Semantic and modelling-contract audit: K-IA(a) 562/254 (89.8%, 40.6%); K-IA(b); Layer 1 609 of 624; manifest 346 rows in 110 models; Layer 3 492/485/479; L3-F 44 in 14; B2 strata 107/14/1/2 | `semantic_verification/cohort_protocol/production/`: `AGGREGATION_OUTPUT.json`, the report and its erratum, the integrity manifest, the pass archives, `d10_*`, `d11_*`, `d13_*/D1_CLOSURE_RECORD.md`, `d16_*`, D1 kit archive | `audit_numbers`: 93 of 93 entries match when the withheld reviewer file is supplied; SKIPPED without it. `manuscript_hashes`: Table S5, 16 resolve and 2 withheld | Production: 10,310 tasks under driver v1.1 (`README.md` Sect. 4) | Historical execution fidelity not established; L3-F: 3 failures unexplained (BIOMD 966); BIOMD 183 and 966 unresolved; reviewer's files withheld |
| 16 | Code and Data availability (Declarations) | Version 2.0.0 of this package; hashes of engines v4.3, v4.4, v4.5, of CA-1 and of this package's `SHA256SUMS.txt` | `lie/biomodels_torus.py`, `biomodels_torus.py`, `biomodels_torus_v4_5.py`, CA-1, `SHA256SUMS.txt` | `manuscript_hashes` (PASS) | — | The reviewer's checker and results (Table S5) are withheld; Data availability says they are available on request |

## Text-check items not found, and their adjudication

Each item below was reported as not found by a checker written for an earlier manuscript state. For each, the value
was searched for in the final manuscript sources by hand.

| Checker | Item | Recomputed value | Where the value now stands | Change |
|---|---|---|---|---|
| `census_text` | steady state, fluxes help | 600 (95.8%) | Supplement S2: "600 of 626 is 95.8\%" | Patch 11 moved the formal count from Table 3 to the supplement; the 96% headline was deleted |
| `census_text` | steady state, concentrations eliminate | 18 (2.9%) | Supplement S2: "18 of 626 is 2.9\%" | as above |
| `census_text` | steady-state synergy pairs | 10,568 | Supplement S3 table: "Synergy pairs, total & 10\,568" | Patch 11 moved the count to the supplement table |
| `census_text` | gate 1 agreement | 615 | Results 5.2: "agreed with $\mathfrak g$ in 615 models" | D16 replaced "matched … exactly" (exactness is not claimed for a numerical gate) |
| `patch13_text` | BM3 frozen: 447 completed, B2 124 of 149, 97 parameters, 25 models | 447; 124 of 149; 97; 25 | Results 6.4 ("447 completed … identifiable sets agreed in 124 of 149 evaluable models, while full calibration identified 97 additional parameters across the other 25 models") | The D15 and D16 revisions removed these phrases from the abstract; Results 6.4 states the same values in other words |
| `patch13_text` | abstract length | 252 words | — | The limit of 242 belongs to patch 13. D16 rewrote the abstract to about 250 words, as the D16 decision asked |

No value differs from its record.
