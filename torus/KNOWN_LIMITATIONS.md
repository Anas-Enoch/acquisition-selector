# Known limitations, failures and missing evidence

Read this before using any number from the package. Each item is stated as the frozen records state it. Nothing here
was re-executed to write it. Section numbers refer to the manuscript.

## 1. Failed pre-specified criteria (reported as failures, not reinterpreted)

- **CA-1 acceptance check R1 failed.** Under engine v4.5, BIOMD 579 timed out at the frozen 240 s limit on the Mac.
  - The acceptance run therefore remains a failure under the frozen criteria. R2, R3 and R4 passed.
  - v4.5 is used only as a diagnostic.
  - The census of record is still v4.3 with the v4.4 exclusion (626 models).
  - Reduced-pool quantities come from the 625 completed v4.5 records.
  - The 1800 s exploratory cloud run of BIOMD 579 is excluded from every reported quantity.
  - Record: `torus_paper/review_2026-12-11/TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11*.md`.
- **BM3 primary endpoint B2 failed.** It held in 124 of the 149 evaluable models.
  - For the 25 exceptions, no reconstructed input mismatch explains the failure.
  - The historical identifiability outcomes behind those exceptions were not reproduced.
  - Records: `lie/bm3/BM3_RESULT_v1.0.md`; the D10 Layer 3 supplement; D11 `D3_HISTORICAL_JOIN.json`.

## 2. Incomplete executions

- **Census (v4.3 with the v4.4 exclusion).** Of 1058 files, 626 were analysed and 423 skipped. Seven reached the 240 s
  limit and two crashed libSBML.
- **v4.5 full run.** 625 analysed, 8 at the 240 s limit (BIOMD 579 among them), 2 worker crashes
  (`lie/runs/ebi_user_full_v45/torus_summary.json`).
- **Semantic audit production.** 10,310 terminal records. These tasks did not complete
  (`PRODUCTION_AUDIT_REPORT_2026-12-13.md`, Sect. 2):

  | Model | Task | Outcome |
  |---|---|---|
  | BIOMD 579 | v4.3 reconstruction | time limit |
  | BIOMD 723 | v4.3 and v4.5 reconstruction | time limit |
  | BIOMD 569 | steady state | crash |
  | BIOMD 784 | endpoint and steady state | crash |
  | BIOMD 498 and 739 | Layer 1 | crash |
  | BIOMD 12 | comparator, both instances | crash |
  | BIOMD 863 | comparator, all 7 instances | time limit |

- **BIOMD 863 in the StructuralIdentifiability.jl runs.** It timed out in BM2-B, including the 10,800 s rerun of
  amendment 3a, and in all three BM3 tool scenarios. Its outcome is reported separately as inconclusive.
- **ODE-level comparison.**
  - It covers the 487 rational models only. BIOMD 239 is unresolved.
  - In the recorded desr cross-check, desr completed 421 of the 474 exactly computed models; 53 timed out at 120 s, and
    12 models beyond the size bound were refused.
- **Layer 3 inputs.** Of 492, 485 were rebuilt and 7 were not.
- **BM3 Part A on the reduced pool.** A2 was not evaluated for:
  - 138 non-rational models;
  - 11 models covered only by the certified bound;
  - BIOMD 239.

## 3. Unresolved discrepancies

- **Simulator versions (corrected in the final manuscript).** A frozen state of the manuscript said the production
  records do not record the simulator versions. `RUN/environment.json` in every production archive records
  roadrunner 2.12.0 and COPASI 4.49.313, as reported by the driver at launch. The final text states those versions.
- **v4.5 float shifts.** Rounding-level float shifts appear in 211 v4.5 record files relative to v4.4. Their cause is
  unverified, and no mechanism is claimed.
- **Layer 1.** BIOMD 183 and 966 are unresolved, because the two reference simulators disagree.
- **Layer 3, L3-F.**
  - 44 failing inputs in 14 models; 41 of them, in 13 models, are explained.
  - 3 failures, in BIOMD 966, are unexplained.
  - BIOMD 716 and 717 fail both L3-E and L3-D, so they cannot be counted as validated tests.
- **Fidelity.** Present reconstructed input fidelity is established. Historical execution fidelity is not, because the
  historical construction was not reproduced.
- **BM2-B comparison file.** `bm2b_comparison.json` predates the amendment-3a rerun of BIOMD 863. Recomputing the
  comparison gives the 10,800 s timeout message where the file has 900 s. No count changes.
- **Platform dependence of gate verdicts.**
  - On Linux, BIOMD 579 and 723 time out.
  - BIOMD 704, 985 and 182 change their gate-2 verdict.
  - The steady-state numeric dimension of BIOMD 385 differs.
  - The census was run on macOS.
- **Manifest rows (D1).**
  - The row-level reconciliation rests on newly written static-reader code (D11/D12).
  - 22 kinetic-law dependence checks are inconclusive.
  - Two flagged rows have no positive-base witness: BIOMD 51 `vPFK::nPFK` and BIOMD 246 `n_ex1`.
  - The original reader was not replayed, and libSBML preprocessing was not reproduced.
  - The reviewer's parser is not qualified and skips non-exact expressions.
- **Exact census v0.2.**
  - The R3 blocked-set check is agreement between separately implemented computations of one frozen definition. It
    shows implementation consistency only: a shared misreading of the definition would survive it.
  - The reduced rank-and-floor check depends on the engine's model translation and weight construction.
- **Blocked set incomplete.** The blocked set does not contain every flux that vanishes at every steady state. TOY_E,
  and 11 reactions in BIOMD 802, 863, 882, 914 and 924, stay in the reduced pool.

## 4. Missing evidence

- **Superseded code and specification states that were not kept anywhere in the research repository.** The freeze
  records in the package hash them, but the bytes are gone:
  - engine versions v2 to v4.2 (`lie/TORUS_FREEZE_v2.sha256` to `lie/TORUS_FREEZE_v4_2.sha256`);
  - three working versions of `ode_scaling.py` and one non-final state of its specification
    (`torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt`).

  The `manifests` check fails on these 11 lines. Engine version 1 is kept in the research repository but is not
  included (`EXCLUDED.tsv`).
- The package versions of the October 2026 census run were not recorded.
- The Julia version of the BM3 tool runs was not recorded.
- The Julia environment files (`Manifest.toml`, `Project.toml`) are not included; only their SHA-256 values are
  recorded.
- The raw logs of the second batch of BM2-B runs were deleted before archiving.
- The mirror SBML files used for the mirror cohort and the source audit are not included.
- The exact date of SBML retrieval is not recorded beyond "October 2026".
- The exact command lines of the exact census v0.2 runs and of the reduced-pool BM3 recomputation were not recorded.
  Neither were the package versions of the v4.5 Mac run.
- There is no independent L2-C validation and no cohort-level L1-H check; L1-H is partial for 75 models.
- Three reviewer-authored files of the D13 audit are withheld (`EXCLUDED.tsv`):
  - The manuscript cites two of them by SHA-256 (Table S5).
  - Without them, the 93-entry audit-number check (`audit_numbers`) cannot run from the package alone.

## 5. Limits of reproducibility

- **What was run when this version was built.** Only integrity checks and record-level reconstruction. No engine, simulator,
  identifiability tool or exact recomputation was re-executed.
- **The original analyses.** Their re-execution checks were run on Linux only, for 1.2.0. The package has never been
  run end to end on macOS or Windows.
- **The material new in 2.0.0** has never been re-executed from this package.
- **No full v4.4 rerun.** The v4.4 records are derived from the v4.3 run.
- **The semantic audit** is not packaged as a one-command run. Its production charged 16,496 s of a 24 h budget on a
  cloud machine.
- **Time limits.** Outcomes that depend on the 240 s limit can differ between machines.
- **The number checkers.** `census_text`, `odelevel_text`, `bm3_text` and `patch13_text` search the manuscript for
  phrases written for earlier manuscript states. A reworded phrase is reported as not found. They, and
  `manuscript_hashes`, need the manuscript sources, which are not included (`--tex DIR`).
- **Authorship.** Most code, records and checks were written with the assistance of an AI model (Claude, Anthropic) and
  reviewed by the author. Agreement between such checks is not independent verification. The only independent check in
  the package's history is the reviewer's static audit of the D1 manifest rows (D13), whose files are withheld.

## 6. Redistribution and privacy

- **Manuscript.** The manuscript (sources, PDFs, snapshots, diffs and edit scripts) is not included before journal
  submission. The claim–evidence ledgers and number checkers are included.
- **Absolute paths.** Frozen records contain absolute paths of the machines that produced them:
  - the owner's macOS home folder, in 26 files;
  - the cloud workspace;
  - a TeX installation.

  They were not edited, because their hashes are frozen.
- **Repository name.** The 1.2.0 release notes (`docs/v1.2.0/RELEASE_NOTES.md`) name the GitHub repository
  Anas-Enoch/acquisition-selector, on which version 1.0.0 was published.
