# Reproduction package: *From prediction gain to measurement choice in budget-one metabolite reconstruction*

Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco
([ORCID 0009-0000-2920-622X](https://orcid.org/0009-0000-2920-622X)).

The paper asks when a better rule for choosing one additional metabolite measurement actually lowers reconstruction
loss. It reports two frozen synthetic studies (NOVA-D and G1-R) and a fixed-choice evaluation in NHANES serum fatty
acids, developed on 2011–12 and evaluated once on 2013–14.

This repository holds every protocol, script, frozen record and saved result behind the paper's numbers, and one
command, `reproduce.py`, that checks them. Package version 1.19.2 goes with manuscript version 1.19. No frozen
protocol, script, record or result has changed since package version 1.12.0; [`docs/CHANGELOG.md`](docs/CHANGELOG.md)
lists what has.

## Layout

```
acquisition-selector/
├── reproduce.py           one command: Level A checks and Level B replays
├── requirements.txt       NumPy, SciPy and pandas versions recorded by the 2013–14 evaluation
├── study_files/           protocols, scripts, frozen records and saved results — index in study_files/README.md
│   ├── nhanes_fa/frozen/                          the two frozen selector modules shared by every study
│   ├── nova_d_out/, g1r_out/                      freeze records, replicate logs and results of the synthetic studies
│   ├── nhanes_fa_out/, nhanes_fa_stab_out/        aggregate outputs of the NHANES development and stability runs
│   ├── Development_only/                          two 2011–12 diagnostics run before the evaluation protocol was frozen
│   ├── CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/   two SI tables read by the population audit
│   ├── gate3a_out/, paper4_*/                     legacy archive records, not reported since manuscript version 1.15
│   └── protocols, result records, runners and post hoc scripts
├── checks/                scripts that check saved results, with the review checks' saved outputs
├── docs/                  REPRODUCTION_GUIDE.md (every computation, step by step) and CHANGELOG.md
├── MANIFEST.csv           role, SHA-256, source and licence of every file
├── SHA256SUMS.txt         SHA-256 of every file, by its path from the repository root
├── LICENSE.md             which licence covers which file; LICENSE_MIT.txt and LICENSE_CC_BY_4.0.txt hold the texts
└── CITATION.cff           how to cite this package
```

[`study_files/README.md`](study_files/README.md) lists every study file by study and paper section, and marks the
files the paper's S1 Table lists by hash.

> **Do not move or rename anything inside `study_files/`.** The scripts there check their inputs by relative path
> and SHA-256 and refuse to run otherwise. The folder keeps the relative paths that S1 Table gives.

## Quick start

```bash
git clone https://github.com/Anas-Enoch/acquisition-selector.git
cd acquisition-selector
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # numpy 2.4.4, scipy 1.17.1, pandas 3.0.2

python3 -I -B reproduce.py verify        # about 10 seconds: saved outputs only
python3 -I -B reproduce.py replay        # 5 to 14 minutes: reruns analyses in a temporary copy
```

Every line ends PASS or FAIL, and the exit status is 0 only if all checks pass. `--report FILE` writes a JSON summary.
Neither command reads participant-level data, downloads anything or changes a file in the package. `replay` copies
the study files to a temporary directory and deletes it afterwards, unless `--keep` is given.

To include the G1-R timing check, which needs the research repository's git history, add
`--research-repo PATH`. Here `PATH` is a clone of
[Anas-Enoch/Pathway_Identifiability](https://github.com/Anas-Enoch/Pathway_Identifiability), which contains commit
`833c072`.

To check the files without Python: `sha256sum -c SHA256SUMS.txt` from the repository root.

## What the two commands establish

| Command | What it does | What a pass shows |
|---|---|---|
| `verify` | Checks the SHA-256 of all 118 files listed in `SHA256SUMS.txt`, and the hashes in `MANIFEST.csv`. Recomputes 49 printed numbers, including the reported results in Tables 1, 2 and 4 (`checks/paper_number_check_v0.1.py`; two of the 49 are legacy archive figures). Runs the saved-result checker for the 2013–14 evaluation (`checks/h_result_check.py`). Recomputes 18 further figures from Table 3 and Sections 4.2–4.3. Runs the two review check scripts, compares their outputs with the saved ones and checks 15 figures printed in Sections 2.3, 4.2, 4.5 and 5 and in S1 Appendix against them. Checks 3 legacy archive figures against their saved records. | The numbers printed in the paper follow from the saved outputs, and the saved outputs are the files whose hashes the paper lists in S1 Table. |
| `replay` | Reruns the NOVA-D and G1-R analyses from their saved replicate logs, the NOVA-D population diagnostics, four post hoc scripts and two stability checks, using the frozen code unchanged. It then compares every output with the saved file. | The saved results follow from the saved simulation logs and the code. |

Neither command regenerates the simulations from their seeds or reruns the NHANES analyses.
The section "What is not rerun" below lists what is needed for those.

## Where each result in the paper comes from

Section numbers are those of manuscript version 1.19, which are the same as in version 1.18.

| Paper | Saved source | Checked by |
|---|---|---|
| §2.3 Fixed-pair power bound (7.42%); S1 Appendix S1.3 | [`checks/REVIEWER_VALIDITY_CHECKS_v0.1.json`](checks/REVIEWER_VALIDITY_CHECKS_v0.1.json) | `verify`, recomputed by `checks/reviewer_validity_checks_v0.1.py` with two quadrature routes |
| §3.1 NOVA-D; Table 1, rows 1–2 | [`study_files/nova_d_out/`](study_files/nova_d_out): `nova_d_result.json`, `replicates.jsonl`, `exact_ordering_alpha_n.json` | `verify`, number check. `replay`, NOVA-D re-analysis and population diagnostics. |
| §3.2 G1-R; Table 1, rows 3–4; Table 2 | [`study_files/g1r_out/`](study_files/g1r_out): `g1r_result.json`, `selftest.json` | `verify`, number check. `replay`, G1-R re-analysis, after which the number check is rerun on the new outputs. |
| §4.1 Objective dependence | None. The section states a mathematical property and reports no numerical result. | — |
| §4.2 NHANES 2011–12 development | [`study_files/nhanes_fa_out/FAS_G_development_v04_result.json`](study_files/nhanes_fa_out/FAS_G_development_v04_result.json) and its [redacted reading copy](study_files/NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json) | `verify` |
| Abstract, §4.2, §4.4, §5 G1's pick did not vary across refits within either cycle | 2011–12: [`study_files/NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json`](study_files/NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json), five fold picks per block. 2013–14: [`study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`](study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json), `observed_refit_disagreement`. | `verify`. 2011–12: identical fold picks in 5 of 5 blocks. 2013–14: 0 disagreements among 50 within-block pairs (number check). The 2013–14 record holds counts only, so nothing here shows which candidates those refits selected or whether they matched the 2011–12 choices. |
| §4.2 Target roles (50 positions over 28 analytes) | [`study_files/nhanes_fa_blocks_v0.4.json`](study_files/nhanes_fa_blocks_v0.4.json) | `verify`, recomputed by `checks/nhanes_simple_rule_and_residual_checks_v0.1.py` |
| §4.3 Stability simulations; Table 3 | [`study_files/nhanes_fa_prediction_v0.4.json`](study_files/nhanes_fa_prediction_v0.4.json), [`study_files/nhanes_fa_stab_out/`](study_files/nhanes_fa_stab_out), `study_files/nhanes_fa_stability_*_result*.json` | `verify`, 16 figures. `replay`, independent integer check and Gaussian margin check. |
| §4.4 NHANES 2013–14 evaluation (E1, E2, E3); Table 4 | [`study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`](study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json), with its authorisation, attempt and timestamp records | `verify`, number check and `checks/h_result_check.py` |
| §4.5 Fixed choice versus the average candidate; S1 Appendix S1.4 | `study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json` → [`checks/REVIEWER_VALIDITY_CHECKS_v0.1.json`](checks/REVIEWER_VALIDITY_CHECKS_v0.1.json) | `verify`, recomputed by `checks/reviewer_validity_checks_v0.1.py` |
| §4.5 Simple selection rules; §5 candidate residual correlations; S1 Appendix S1.4 | `study_files/nhanes_fa_stab_out/dev_fit.json`, `study_files/nhanes_fa_blocks_v0.4.json`, `study_files/NHANES_FA_ADJACENT_CYCLE_H_RESULT.json` → [`checks/NHANES_SIMPLE_RULE_AND_RESIDUAL_CHECKS_v0.1.json`](checks/NHANES_SIMPLE_RULE_AND_RESIDUAL_CHECKS_v0.1.json) | `verify`, recomputed by `checks/nhanes_simple_rule_and_residual_checks_v0.1.py` |
| §4.5 Dependence of the NHANES choices on shrinkage; S7 Table | [`study_files/NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json`](study_files/NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json) | `replay` |
| §4.5 Benchmark sensitivity and loss excess; S1 Appendix S1.5 | [`study_files/POSTHOC_E1_SENSITIVITY_v0.1.json`](study_files/POSTHOC_E1_SENSITIVITY_v0.1.json) | `verify`, number check. `replay`. |
| S1 Appendix S1.5 Recovery by population-ordering status; fixed-population limit of the floor | [`study_files/METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json`](study_files/METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json), [`study_files/METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json`](study_files/METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json) | `replay` |
| §3.2 Timing of the Objective A tables | [`study_files/G1R_EVIDENCE_TIMING_CHECK_v0.1.json`](study_files/G1R_EVIDENCE_TIMING_CHECK_v0.1.json) | `replay` with `--research-repo` |
| S1 Table (file identities) | [`MANIFEST.csv`](MANIFEST.csv), [`SHA256SUMS.txt`](SHA256SUMS.txt) | `verify`, hashes. All 89 S1 Table hashes match the files in `study_files/`, whose relative paths are those S1 Table gives. Files added since package version 1.18.0 are not in S1 Table; `MANIFEST.csv` lists them. |
| S2–S8 Tables, S1 Fig | The sources listed in [`docs/REPRODUCTION_GUIDE.md`](docs/REPRODUCTION_GUIDE.md) §15 | The numbers the paper quotes from them are in the number check. The export scripts are not included. |
| *Legacy, manuscript v1.12–v1.14 only:* Paper IV benchmark | `study_files/paper4_heldout_evaluation/`, `study_files/paper4_primary_inference/`, `study_files/p4e_scale_sensitivity.json` | `verify`, marked legacy. These are saved records; the archive is not included. |
| *Legacy, manuscript v1.12–v1.14 only:* REML, N2, Gate 3A | `study_files/PAPER3_REML_CORRECTION.md`, `study_files/N2_RESULT_RECORD.md`, `study_files/gate3a_out/gate3a_summary.json` | `verify`, marked legacy. Gate 3A is recomputed from its saved summary. The REML and N2 figures are checked as transcriptions of their records. |

[`docs/REPRODUCTION_GUIDE.md`](docs/REPRODUCTION_GUIDE.md) describes each study's computation step by step, with file
roles and the commands for full reruns. Its commands run from `study_files/`.

**What the review checks do not show.** Both scripts are post hoc. They read the saved 2011–12 covariance and the
saved 2013–14 gains and contrasts; they refit nothing. The six simple rules were not prespecified, the fixed choice
had the largest saved gain in every block so no rule could score above it, and the intervals are conservative,
pointwise, unadjusted for the number of rules and treat fitted predictions as fixed.

## Verification record

- **Linux, package version 1.19.2 (new layout), 14 December 2026:** `reproduce.py all --research-repo …` from a
  fresh clone, same software as below. All 38 checks passed, with the same result line for every check as the last
  run of the flat layout apart from the two file counts (118 and 117 files now). Level B took about 9 minutes. A clone
  made with `core.autocrlf=true` passes all 118 hashes.
- **Linux, package version 1.19.0, 10 December 2026:** `reproduce.py all --research-repo …` from a fresh clone on
  Linux x86_64, with Python 3.13.18, NumPy 2.4.4 (scipy-openblas), SciPy 1.17.1 and pandas 3.0.2, the versions pinned
  in `requirements.txt`. All 38 checks passed: 10 at Level A, which took under 10 seconds, and 28 at Level B. The
  same 38 passed in two runs of package version 1.18.0, where Level B took 12.5 to 14 minutes.
- **Line-ending test, package version 1.19.1, 10 December 2026:** a clone made with `core.autocrlf=true` passes the
  hash list (116 of 116) and `verify` (10 of 10). The same clone of version 1.19.0 failed 106 hashes. The test ran
  on Linux with the Windows setting. The package has not been run on a Windows machine.
- **macOS, package version 1.14.0, 9 December 2026:** `reproduce.py replay`, run by the author on macOS arm64 (Apple
  silicon), with Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and pandas 3.1.0. All 26 Level B checks passed in about
  5.5 minutes. The timing check was not requested in this run. The replayed analyses are the same in package
  versions 1.18.0 to 1.19.2. The two review check scripts, which run at Level A and are new in 1.18.0, have not been
  run on macOS.

| Rerun | Linux x86_64 | macOS arm64 |
|---|---|---|
| Review check scripts (Level A, new in 1.18.0) | First output: every value identical; only the recorded input path differs. Second output byte-identical. All 15 printed figures agree. | Not run |
| NOVA-D integrity check and analysis | Both outputs byte-identical | Both outputs byte-identical |
| G1-R integrity check | Byte-identical report, after the 1-ulp tolerance described below | Byte-identical report; the frozen checker passed unmodified |
| G1-R analysis | Equal except 6 floats (at most 3.2 × 10⁻¹⁶ relative) | Equal except 2,239 floats (at most 1.4 × 10⁻¹³ relative) |
| 49-number check on the re-analysed G1-R outputs | 0 mismatches | 0 mismatches |
| NOVA-D exact ordering, both shrinkage settings | Winners identical; floats within 1.7 × 10⁻¹² | Winners identical; floats within 3.5 × 10⁻¹² |
| Population audit | Winners, counts and flags identical; floats within 1.2 × 10⁻¹² | Every compared value identical |
| Shrinkage check | Values identical to within 9.8 × 10⁻¹⁵ | Byte-identical |
| Operative summary; stability independent check; Gaussian margin check | Byte-identical | Byte-identical |
| E1 sensitivity | Every value identical; only the recorded SciPy version differs | Every value identical; only the recorded versions differ |
| G1-R timing check | Byte-identical | Not run |

In both runs, the selected candidates, decisions and counts agreed with the saved results, and the raw G1-R
interval bounds agreed within the stated floating-point tolerance.
Floating-point comparisons exclude the fields that measure round-off. They also exclude the population audit's
covariance hashes, which hash floating-point bytes.

**Platform note.** The one-ULP rejection was observed on the tested Linux x86_64 stack with NumPy 2.4.4, where
the unmodified frozen G1-R integrity checker rejected 3,631 of 360,000 records. There, `np.logspace` computes one ridge-penalty grid value, 10^−0.8, one unit in the last
place (1 ulp) away from the value stored in the log, and the checker tests exact set membership. On macOS arm64 the
checker passes unmodified. When the checker fails, `reproduce.py` confirms that this is the only problem, reruns the
checker with the grid widened by one ulp in memory and says so in its output; no file is changed. The analysis itself
always runs unmodified.

## What is not rerun

- **Full synthetic reruns from seeds.** G1-R took about 20 minutes of recorded chunk time and NOVA-D about 145
  CPU-hours. The commands are in [`docs/REPRODUCTION_GUIDE.md`](docs/REPRODUCTION_GUIDE.md) §5.2 and §7.2; neither
  was executed for this package.
- **NHANES analyses.** These need the CDC public-release files `FAS_G`, `DEMO_G`, `FAS_H` and `DEMO_H`, which are not
  redistributed here. Their pinned hashes and the replay commands are in the guide's §2.2 and §10–§13.
  Participant-level outputs must stay local; `.gitignore` blocks the known ones.
- **Legacy archive studies.** Paper IV, the REML correction, N2 and Gate 3A need the 186-record development archive
  and its loader, which are not included; the pipeline that built the archive from public sources is not public.
  The manuscript has not reported these results since version 1.15. Their saved records are kept and checked.
- **Review checks beyond the saved aggregates.** The simple-rule comparison and the residual correlations use the
  saved 2011–12 covariance and the saved 2013–14 gains. Nothing was refitted, and no survey-weighted or
  participant-level recomputation was made for them.
- **Other figures.**
  - The detection-limit counts in §4.2 (1,862 of 3,873 and 1,531 of 3,931) come from the CDC codebooks. They are
    recorded in [`study_files/NHANES_FA_PROTOCOL_v0.4.md`](study_files/NHANES_FA_PROTOCOL_v0.4.md).
- **Software versions.** These were recorded only for the 2013–14 evaluation and the E1 sensitivity script.

## Licences and citation

Code (`*.py`) is under the MIT License ([`LICENSE_MIT.txt`](LICENSE_MIT.txt)). Protocols, records, reports and
aggregate results are under CC BY 4.0 ([`LICENSE_CC_BY_4.0.txt`](LICENSE_CC_BY_4.0.txt)). The two RFC 3161 timestamp
receipts (`*.tsr`) keep their issuer's terms. NHANES data are not redistributed. [`LICENSE.md`](LICENSE.md) and
`MANIFEST.csv` give the licence of each file.

Please cite the paper. To cite this package, use [`CITATION.cff`](CITATION.cff) (GitHub's "Cite this repository").
