# Reproduction package: *Sensitivity of discovery calls to kinetic fit choice in the AutoDRY yeast screen*

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.
Package prepared 8 December 2026. The manuscript itself is not part of this package.

This directory is self-contained. Nothing outside `autodry/` belongs to it.

> **Release candidate 1.0.0-rc1, not released.** No tag, release or DOI exists. The package holds the separate
> recomputation of 7–8 December 2026 in full and nine archives of the primary analysis. The archived compute release
> (180 MB) is not in the repository. Two reported checks cannot be traced from this package. See [Known gaps](#6-known-gaps).

---

## 1. What the study is

A computational reanalysis of the public AutoDRY yeast autophagy screen (Chica et al., *Nat Cell Biol* 2026;
data and code at <https://doi.org/10.5061/dryad.cfxpnvxdh>). It asks how sensitive the screen's hit calls are to the
choice of kinetic fit, under the published model, bounds and scoring rule. It reports computational decisions only.
It makes no claim about autophagy biology.

## 2. Who ran what

Every computation in this package was executed by AI tools under the author's direction. None of it is independent
human replication. `EVIDENCE_STATUS.md` gives the status of every analysis reported in the manuscript.

| Part | Run by | Relation to the primary analysis |
|---|---|---|
| `archives/paper3_strengthening_2026-12-06.zip` | Claude | Primary: per-well bootstrap (recorded run), tied-fit rescoring, enrichment entry point |
| `archives/paper3_downstream_2026-12-06.zip` | Claude | Primary: enrichment and PCA with bootstrap-defined cohorts |
| `archives/paper3_ms_v09_build_2026-12-06.zip` | Claude | Figure scripts for Figs 3 and 4 |
| `recomputation_21/` | Claude (Fable 5.2) | Separate implementation, written without access to the archived analysis code |
| `median_tie/` | Claude (Fable 5.2) | Separate implementation |
| `final_qualification/` | Claude (Fable 5.2) | Separate implementation |

The separate implementation had read the manuscript drafts, the audit records and the original AutoDRY scripts.
It did not read the archived analysis code or its output tables until the recomputation was finished, with one exception
stated in its report: a per-well table of recorded bootstrap p-values was read while the second bootstrap was running.

## 3. Layout

```
archives/                  verbatim archives; SHA-256 in SHA256SUMS.txt
release_v0.6_records/      README, human verification checklist and checksums of the v0.6 compute release
recomputation_21/          the 21 affected wells and two improved non-hits (protocol 1)
  PROTOCOL_INDEPENDENT_21_FROZEN.md
  code/  logs/  out/  wells/
median_tie/                median-tie rules for the expanded interval
final_qualification/       perturbation means, extended domain, cohort, second bootstrap (protocol 2)
  PROTOCOL_FINAL_QUALIFICATION_FROZEN.md
  code/  logs/  out/  outB/  wellsB/
supporting_information/    S1–S4 Tables and S1 File, with the script that builds them
figures/                   Figs 1–4 (TIFF, 300 dpi, and PDF masters), make_figs.py and its small source tables
EVIDENCE_STATUS.md         status of every reported analysis
FINAL_CLAIM_EVIDENCE_MATRIX.csv
RELEASE_NOTES.md  ZENODO_METADATA_DRAFT.json
MANIFEST.csv  SHA256SUMS.txt  requirements.txt  CITATION.cff  LICENSE.md
```

The three extracted directories are the contents of the matching archives in `archives/`, file for file. Each keeps
its own `MANIFEST.txt`.

## 4. Input data

The input is `Data_File_S2.xlsx` from the AutoDRY Dryad deposit, 52,670,822 bytes, SHA-256
`a016f8b36468dba0a737fcf7e485a63918338d4dad49a0ef2481419a37dfb240`. It is not redistributed here.
`recomputation_21/wells/` and `final_qualification/wellsB/` hold small extracts for the wells analysed.

`recomputation_21/code/s2_map.py` converts the workbook to one CSV per sheet. All other scripts read those CSV files.

## 5. Running the scripts

The scripts are archived exactly as they were run, so that they match their logs and manifests. Two consequences:

- Several scripts load one another by the absolute path `/home/claude/p3/code/`. To rerun, place the union of the
  three `code/` directories there, or edit those lines.
- Inputs and outputs are passed as arguments. The header of each script gives its usage line.

Order of execution, with `S2CSV` the directory written by `s2_map.py`:

| Step | Script | Writes |
|---|---|---|
| Global checks and well export | `a01_global_checks_and_export.py` | `wells/` |
| Recovery of deposited fits, sicegar refits, reruns of the original call | `a02_fits.R` | `out/fits_R*.csv`, `out/curves_R*.csv` |
| Own model, 61 starts | `a03_python_fits.py` | `out/candidates.csv` |
| Scoring and frozen checks | `a06_score.py` | `out/evidence_table.csv` and two more |
| Post hoc: solver behaviour, expanded interval | `a07`–`a11` | `out/posthoc_*.csv` |
| Tie rules | `a14`, `a16` | `median_tie/` |
| Domain evidence, extended domain | `a17`, `a18`, `a19` | `final_qualification/out/` |
| Cohort, threshold, asymptotic test | `b01` | `outB/lr_asymptotic.csv` |
| Bootstrap, second run | `b02` | `outB/bootstrap_*.csv` |
| Constrained rescoring and comparison | `b03`–`b06` | `outB/` |

Versions used: Python 3.13.18 with the packages in `requirements.txt`; R 4.3.3 with sicegar 0.2.4 and minpack.lm 1.2-4.
The bootstrap takes about 35 minutes per threshold on two cores. Everything else takes seconds to minutes.

**Figures.** `python3 figures/make_figs.py <output directory>` rebuilds Figs 1–4 from files inside this package and
needs no path edits. On 8 December 2026 it reproduced the four TIFF files byte for byte in the originating environment.
Figure text uses Liberation Sans, which has the metrics of Arial.

**Checked when this package was built.** In the originating environment, `a06_score.py` regenerated
`evidence_table.csv`, `descriptor_detail.csv` and `all_candidates_scored.csv` byte for byte. The archives match the
SHA-256 values cited for them. No script was rerun in a fresh environment.

## 6. Known gaps

1. **The archived compute release is not in the repository.** `Paper_III_reproducibility_v0.6.zip` is 179,532,241
   bytes, SHA-256 `39220eaca6fb2f99019e6c1e1879803cad055d6f9be8d17c222591546ab25156`. GitHub does not accept files
   above 100 MB, and the archive bundles the two Dryad workbooks and the original R code. Its README, its human
   verification checklist and its checksum file are in `release_v0.6_records/`. Its evidence-only companion,
   `Paper_III_v0.6_review_evidence.zip`, is in `archives/`.
2. **Two checks cannot be traced from this package:** the equal-budget rerun with the tied-candidate check, and the
   calibration simulations of the conditional test. Their records are in the compute release or in later check
   records that are not here.
3. **Three claims are traced in part.** The archived-replay census is in the review evidence archive; the fresh-search
   counts are not. The annotation audit is here for the map set sizes; the count of 337 of 390 directional terms is
   not. The TORC1 results and rankings are here; the R script that produced them is in the compute release.
4. The record of the earlier 199-replicate bootstrap check is not here.
5. There is no one-command rerun of the analysis. See section 5. The figure script is self-contained.
6. **Independent human verification has not been done.** `release_v0.6_records/HUMAN_VERIFICATION.md` is the
   checklist written for it. Every check recorded in this package was run by an AI tool.

`FINAL_CLAIM_EVIDENCE_MATRIX.csv` marks each claim with the file that supports it, or with "not in this package".

## 7. Licences

See `LICENSE.md`. In short: code under MIT, records and result tables under CC BY 4.0, extracts of the AutoDRY
deposit under the deposit's own terms. `MANIFEST.csv` gives the licence of every file.
