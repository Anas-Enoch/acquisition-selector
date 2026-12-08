# Paper III v0.6 reproducibility archive

This repository release is the frozen local handoff for human verification of the AutoDRY computational reanalysis. `PaperIII_author_independent_replay.zip` is the original replay archive with its unchanged checksum. It contains S2, S3, the deposited R code, the frozen audit inputs and outputs, raw fit and HMP tables, and both computational entry points. The wrapper adds a check of the selection and rescoring rules. The accompanying manuscript uses the existing enrichment and published-matrix sensitivity results. Historical GSEA stays parked pending the original ranked vectors and gene-set objects.

## Environment

The reference platform is macOS 14.5, arm64. The workbook/table interpreter used Python 3.12.14. The fitting interpreter used Python 3.14.7. Install the pinned dependencies into two environments outside the archive:

```sh
python3.12 -m venv /absolute/path/paper3-io
python3.14 -m venv /absolute/path/paper3-opt
/absolute/path/paper3-io/bin/python -m pip install -r environment/io-requirements.txt
/absolute/path/paper3-opt/bin/python -m pip install -r environment/optimizer-requirements.txt
export PYTHON=/absolute/path/paper3-io/bin/python
export OPTIMIZER_PYTHON=/absolute/path/paper3-opt/bin/python
```

The reference R version is 4.5.3, with sicegar 0.2.4 and minpack.lm 1.2-4. A reviewer with the pinned R library can set `R_LIBS` to it directly. For a new library, the version-pinned source installer in `environment/install_r.R` uses CRAN's package/source archives and verifies every installed version. Source installation requires R build tools, including a Fortran compiler for minpack.lm. Install only into a dedicated reviewer library:

```sh
export PAPER3_R_LIB=/absolute/path/paper3-r
Rscript --vanilla environment/install_r.R .
export R_LIBS="$PAPER3_R_LIB"
```

Use `RSCRIPT` to point to a specific R binary if needed. `environment/r-lock.csv` records the R dependency closure, while the accompanying runtime files record the observed interpreters, architecture and libraries. The archive includes version locks and installation instructions. Download access is needed to provision an empty runtime. The local replay was tested with the recorded installed runtime. Clean provisioning through the installer has not been tested end to end. A different compiler, operating system or numerical library can change floating-point output or optimization paths. Report versions and any such changes.

## Replay

Run from a clean extraction of this release archive. Use new output directories outside it. The wrapper checks this package manifest and the nested replay manifest and the original runner checks the three input hashes. The original archive and the working source tree are separate.

```sh
shasum -a 256 -c SHA256SUMS
sh replay.sh archived /absolute/path/new-archived-run > archived.log 2>&1
sh replay.sh fresh /absolute/path/new-fresh-run > fresh.log 2>&1
```

`archived` re-evaluates the saved candidates on the deposited observations and reruns the 21-case R solver check from both start sets. `fresh` rebuilds the seeded search without saved starts. Both regenerate the case and gain checks. The original archived random-start hash key is unavailable. A reviewer can compare objective categories without requiring the old starts to be reproduced. The wrapper keeps its unpacked inputs in a new sibling temporary directory, printed in the log, so a reviewer can inspect them.

The new checker recomputes the 62 capped, slope-dependent hits from their descriptor-omission rule and confirms the archived disposition (eight better WT-range fits and two off-grid exclusions, leaving 52). The conditional likelihood-ratio counts and biological analyses are verified against the frozen result tables. Re-executing the conditional optimizer and enrichment permutations is outside this wrapper. The scope of all available historical scripts and evidence is documented in the inner archive.

## Manuscript and provenance

- `Paper_III_manuscript_draft_v0.6.docx` corrects the enrichment methods and source attribution. See `evidence/V06_PROVENANCE.md` for the review, seeds and ranking-universe checks.
- `manuscript_source/` contains the manuscript text, figure code and Word builder. To rebuild the figures, unpack the original ZIP and call `Rscript --vanilla manuscript_source/figures.R /path/to/unpacked-original manuscript_source evidence/torc1/torc1_threshold.csv`. Convert each figure PDF to PNG at 240 dpi with Poppler (`pdftoppm -r 240 -png -singlefile figure1.pdf figure1`, repeated for 2–4). With python-docx 1.2.0 available, run `python manuscript_source/build.py /path/to/unpacked-original /path/to/rebuilt.docx`.
- `INPUT_SHA256SUMS` records the original input hashes. The paths are relative to the **inner** archive.
- `evidence/` holds the original re-execution logs and the v0.3 and v0.4 provenance reconciliations, the complete solver outputs, the conditional-cohort checks and the exact local TORC1 run. The evidence ledger is also inside the original archive.
- `HUMAN_VERIFICATION.md` is the acceptance checklist. The external human gate is pending. See `evidence/torc1/README.md` for the ranks, seeds, solver settings and outputs of Figure 4B, including the optional re-execution.

This is a versioned local repository archive. External deposit or publication is a separate action.

## Enrichment evidence and replay scope

The frozen Python/Numba reconstructions supply Table 2, the directional enrichment inputs for both PCA analyses, the conditional enrichment results and the HMP map comparison. Inside `PaperIII_author_independent_replay.zip`, the nested `history/paper3_bio_qualification_2026-12-04.zip` holds the directional engine, main runs, permutation-only reference and frozen output tables. The original directional entry points are `paper3_bio/run_gsea.py` and `paper3_bio/mc_reference.py`. They use seeds 1 + i and 1001 + i, respectively, for the zero-based lexicographic descriptor index. Their historical paths assume an extracted org.Sc.sgd.db 3.15.0 SQLite file, the prepared S2 parameter-statistics pickle and, for scenario runs, the audit tables. The HMP Python work used seeds 7 and 707 and 5,632 ORFs. See B1–B3 and the v0.5 cross-check under `evidence/` and the original replay's `history/` for the frozen record. The archived B2a attribution script also shows HMP seed 7. The main replay wrapper does not provision or re-execute the full Python enrichment workflow.

The separate R fgsea 1.22.0 replay under `evidence/torc1/` regenerates the six archived Figure 4B analyses with seed 1 and 5,630 ORFs. Use the archived seeds and engine when checking numerical p-values. For a small evidence-only download, the companion `Paper_III_v0.6_review_evidence.zip` contains the reviewer report, evidence comparisons, solver and HMP decision tables, and Figure 4B ranks and results. The replay scripts, mapping and R source packages are in this full archive.
