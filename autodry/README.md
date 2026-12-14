# Reproduction package: *Sensitivity of discovery calls to kinetic fit choice in the AutoDRY yeast screen*

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.
Version 1.0.0, 14 December 2026. The manuscript itself is not part of this package.

This directory is self-contained. Nothing outside `autodry/` belongs to it, except `.zenodo.json` at the root of the
branch, which holds the archive metadata.

> **Version 1.0.0, not yet tagged or archived.** No tag, GitHub release or DOI exists. The package holds the separate
> recomputation of 7–8 December 2026 in full, a runner that reruns it from the Dryad workbook (section 5), and nine
> archives of the primary analysis. The archived compute release (180 MB) and its two supplements are not in the
> repository. Two reported checks cannot be traced from this package. See [Known gaps](#6-known-gaps).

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
| `reproduce/` and its replay record | Claude (Opus 5.5) | Runner and fresh-environment replay of the separate implementation |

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
figures/                   Figs 1–4 (TIFF, 300 dpi; PDF masters for Figs 1–3), their two scripts and small source tables
reproduce/                 integrity check, runner, difference diagnosis, environment records, replay record
EVIDENCE_STATUS.md         status of every reported analysis
FINAL_CLAIM_EVIDENCE_MATRIX.csv
RELEASE_NOTES.md  MANIFEST.csv  SHA256SUMS.txt  requirements.txt  CITATION.cff
LICENSE.md  LICENSE_MIT.txt  LICENSE_CC_BY_4.0.txt
```

The three extracted directories are the contents of the matching archives in `archives/`, file for file. Each keeps
its own `MANIFEST.txt`.

## 4. Input data

The input is `Data_File_S2.xlsx` from the AutoDRY Dryad deposit, 52,670,822 bytes, SHA-256
`a016f8b36468dba0a737fcf7e485a63918338d4dad49a0ef2481419a37dfb240`. It is not redistributed here.
`recomputation_21/wells/` and `final_qualification/wellsB/` hold small extracts for the wells analysed.
(`recomputation_21/S2.sha256` records the path of the copy used on 7 December 2026; the runner checks the hash itself.)

`recomputation_21/code/s2_map.py` converts the workbook to one CSV per sheet. All other scripts read those CSV files.

## 5. Checking and rerunning

### 5.1 Integrity

```
python3 -I autodry/reproduce/verify_integrity.py
```

checks every file against `SHA256SUMS.txt` with Python alone and reports files that are missing, changed or not listed.
`.gitattributes` at the root of the branch stops Git from converting line endings, so the check also holds for clones
made with `core.autocrlf=true`.

### 5.2 Environments

- Python 3.13 with `requirements.txt` (exact versions; `reproduce/python-freeze.txt` lists every package of the replay).
- R 4.3.3 with minpack.lm 1.2-4 and sicegar 0.2.4: `reproduce/environment-r.yml` (conda-forge), with sicegar installed
  from <https://github.com/cran/sicegar>, tag 0.2.4, as the frozen protocol names it. `reproduce/r-env-explicit-linux-64.txt`
  pins every package of the replay's R environment by URL and MD5.
- Figures use Liberation Sans (metric-compatible with Arial).

### 5.3 The runner

The scripts are archived exactly as they were run, so that they match their logs, their `MANIFEST.txt` files and their
archives. They load one another from `/home/claude/p3/code` and use `/tmp/_a09_scratch`. Do not edit them; run

```
python3 -I autodry/reproduce/run_pipeline.py --xlsx Data_File_S2.xlsx --work /some/new/dir \
        --rscript /path/to/Rscript --python /path/to/python3
```

The runner checks the workbook's hash, copies the scripts into the work directory, replaces the two path prefixes in the
copies only (each replacement is listed in `staging.csv`), runs every step in the recorded order and compares every output
and every log with the archived file of the same name. It writes nothing into the package. Logs are compared after
removing elapsed-time lines. Results: `comparison.csv` and `SUMMARY.txt` in the work directory.
`reproduce/diagnose_differences.py WORKDIR` explains the outputs that are not byte-identical.

| Step | Script | Writes |
|---|---|---|
| Workbook to CSV | `s2_map.py` | one CSV per sheet |
| Global checks and well export | `a01_global_checks_and_export.py` | `wells/` |
| Recovery of deposited fits, sicegar refits, reruns of the original call | `a02_fits.R` | `out/fits_R.csv`, `out/curves_R.csv` |
| Own model, 61 starts | `a03_python_fits.py` | `out/candidates.csv` |
| sicegar polishing of the Python candidates | `a02_fits.R` with `candidates.csv` | `out/fits_R_with_python.csv`, `out/curves_R_with_python.csv` |
| Median probes | `a04`, `a05` | `out/median_cells.csv` |
| Scoring and frozen checks | `a06_score.py` | `out/evidence_table.csv` and two more |
| Post hoc: solver behaviour, expanded interval, audit figure | `a07`–`a11`, `a13` | `out/posthoc_*.csv`, `out/per_well_audit_figure.png` |
| Tie rules | `a14`–`a16` | `median_tie/` |
| Domain evidence, extended domain | `a17`, `a18`, `a19` | `final_qualification/out/` |
| Compiled-model check | `b00` | log |
| Cohort, threshold, asymptotic test | `b01` | `outB/lr_asymptotic.csv` |
| Bootstrap, second run (only with `--with-bootstrap`) | `b02` | `outB/bootstrap_*_shard*.csv` |
| Cohort export, constrained descriptors and rescoring, comparison, report | `b03`–`b06`, `c01` | `outB/`, `wellsB/`, report |
| Supporting information | `supporting_information/make_si.py` | S1–S4 Tables, S1 File |
| Figures | `figures/make_figs.py` (Figs 1–3), `figures/make_fig4_r2.py` (Fig 4) | TIFF files |

Without `--with-bootstrap` the archived bootstrap results are copied in as inputs of the later steps; the bootstrap takes
about 35 minutes per threshold on two cores. `out/evidence_table_full.csv`, `out/evidence_table.md` and the a12 summary
log were written by code that is not in the package; the runner copies `evidence_table_full.csv` in, because `make_si.py`
reads it. `make_figs.py` also writes the Fig 4 of 1.0.0-rc1, which the Fig 4 of `make_fig4_r2.py` replaces.

### 5.4 Replay of 14 December 2026

A fresh clone of commit `9024443`, new Python and R environments, every step except the second bootstrap
(`reproduce/replay_2026-12-14/REPLAY_RECORD.md`). Of 106 compared outputs, 89 are byte-identical, among them the
recovered and refitted sicegar fits, the extended-domain results that give 17 robust losses and 4 borderline cases,
the tie conventions, the constrained rescoring and S1, S3 and S4 Tables. The other 17 differ in the last digits of
optimiser results (the improved fits agree to 1.2 × 10⁻⁷), in parameters that the likelihood does not identify, or in
font rendering of the figures. No interval, call, class or rejection count changes; for POL5 the replay picks the
polished instead of the raw copy of the same fit (log-likelihoods equal to ten decimals). The replay ran on a Linux cloud
container of the same kind as the originating one, by an AI tool; it is not independent human replication.

## 6. Known gaps

1. **The archived compute release and its two supplements are not in the repository.**

   | Archive | Bytes | SHA-256 |
   |---|---|---|
   | `Paper_III_reproducibility_v0.6.zip`, compute release | 179,532,241 | `39220eaca6fb2f99019e6c1e1879803cad055d6f9be8d17c222591546ab25156` |
   | `Paper_III_reproducibility_v0.7_trackA_supplement.zip`, 18-ranking and 17-case analyses | 45,896,218 | `16b5facf35d20c3a69275b168890b31b97b3a06f7f0f127f855f7ea443a30aa6` |
   | `Paper_III_reproducibility_v0.8_clean_replay.zip`, same-environment replay of v0.7 | 392,542 | `fe3aabe082a88df131c4cfc649935128d5c5ca5678a40fa84c69bd583f1561de` |

   GitHub does not accept files above 100 MB, and v0.6 bundles the two Dryad workbooks and the original R code. Its
   README, its human verification checklist and its checksum file are in `release_v0.6_records/`. Its evidence-only
   companion, `Paper_III_v0.6_review_evidence.zip`, is in `archives/`. Supplements v0.7 and v0.8 name the package
   1.0.0-rc1 as their prerequisite: the zip with SHA-256 `a04f7b1ccc12a69f2fed5473e2122c508f4e2940872382f36dc14e52097313a4`
   (31,711,990 bytes). Its files are those of `autodry/` at commit `901bd9c` of this branch.
2. **Two checks cannot be traced from this package:** the equal-budget rerun with the tied-candidate check, and the
   calibration simulations of the conditional test. Their records are in the compute release or in later check
   records that are not here.
3. **Three claims are traced in part.** The archived-replay census is in the review evidence archive; the fresh-search
   counts are not. The annotation audit is here for the map set sizes; the count of 337 of 390 directional terms is
   not. The TORC1 results and rankings are here; the R script that produced them is in the compute release.
4. The record of the earlier 199-replicate bootstrap check is not here.
5. `out/evidence_table_full.csv`, `out/evidence_table.md` and the a12 summary log have no script in the package.
6. The submitted S1 File adds a cross-reference block to the S1 File in `supporting_information/`, which is the file
   that `make_si.py` writes.
7. **Independent human verification has not been done.** `release_v0.6_records/HUMAN_VERIFICATION.md` is the
   checklist written for it. Every check recorded in this package was run by an AI tool.

`FINAL_CLAIM_EVIDENCE_MATRIX.csv` marks each claim with the file that supports it and says where that file is: in this
package, in an archive, in a supplement, or in the submission folder.

## 7. Licences

See `LICENSE.md`. The author confirmed the terms on 14 December 2026: code under MIT, records and result tables under
CC BY 4.0, extracts of the AutoDRY deposit under the deposit's own terms (CC0). `MANIFEST.csv` gives the licence of
every file.
