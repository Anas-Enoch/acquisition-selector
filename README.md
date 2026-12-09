# Reproduction package: *From prediction gain to measurement choice in budget-one metabolite reconstruction*

Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco
([ORCID 0009-0000-2920-622X](https://orcid.org/0009-0000-2920-622X)).

The paper asks when a better rule for choosing one additional metabolite measurement actually lowers reconstruction
loss. It reports two frozen synthetic studies (NOVA-D and G1-R), results recorded on an earlier 186-record archive,
and a fixed-choice evaluation in NHANES serum fatty acids, developed on 2011–12 and evaluated once on 2013–14.

This repository holds every protocol, script, frozen record and saved result behind the paper's numbers, at the
relative paths the scripts expect. It also includes one command, `reproduce.py`, that checks them. Package version
1.14.0 goes with manuscript version 1.14. The reported numbers are identical in manuscript versions 1.12 to 1.14. No
frozen protocol, script, record or result has changed since package version 1.12.0.

> **Do not move or rename files.** Many scripts check their inputs by path and SHA-256 and refuse to run otherwise.

## Quick start

```bash
git clone https://github.com/Anas-Enoch/acquisition-selector.git
cd acquisition-selector
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # numpy 2.4.4, scipy 1.17.1, pandas 3.0.2

python3 -I -B reproduce.py verify        # about 10 seconds: saved outputs only
python3 -I -B reproduce.py replay        # about 10 minutes: reruns analyses in a temporary copy
```

Every line ends PASS or FAIL, and the exit status is 0 only if all checks pass. `--report FILE` writes a JSON summary.
Neither command reads participant-level data, downloads anything or changes a file in the package. `replay` copies
the package files to a temporary directory and deletes it afterwards, unless `--keep` is given.

To include the G1-R timing check, which needs the research repository's git history, add
`--research-repo PATH`. Here `PATH` is a clone of
[Anas-Enoch/Pathway_Identifiability](https://github.com/Anas-Enoch/Pathway_Identifiability), which contains commit
`833c072`.

## What the two commands establish

| Command | What it does | What a pass shows |
|---|---|---|
| `verify` | Checks the SHA-256 of all 112 files listed in `SHA256SUMS.txt`, and the hashes in `MANIFEST.csv`. Recomputes 49 printed numbers, including the reported results in Tables 1, 2 and 4 (`paper_number_check_v0.1.py`). Runs the saved-result checker for the 2013–14 evaluation (`h_result_check.py`). Recomputes 20 further figures from Table 3 and Sections 4.1–4.3. | The numbers printed in the paper follow from the saved outputs, and the saved outputs are the files whose hashes the paper lists in S1 Table. |
| `replay` | Reruns the NOVA-D and G1-R analyses from their saved replicate logs, the NOVA-D population diagnostics, four post hoc scripts and two stability checks, using the frozen code unchanged. It then compares every output with the saved file. | The saved results follow from the saved simulation logs and the code. |

Neither command regenerates the simulations from their seeds, reruns the NHANES analyses or reruns the archive studies.
The section "What is not rerun" below lists what is needed for those.

## Where each result in the paper comes from

| Paper | Saved source | Checked by |
|---|---|---|
| §3.1 NOVA-D; Table 1, rows 1–2 | `nova_d_out/nova_d_result.json`, `nova_d_out/replicates.jsonl`, `nova_d_out/exact_ordering_alpha_n.json` | `verify`, number check. `replay`, NOVA-D re-analysis and population diagnostics. |
| §3.2 G1-R; Table 1, rows 3–4; Table 2 | `g1r_out/g1r_result.json`, `g1r_out/selftest.json` | `verify`, number check. `replay`, G1-R re-analysis, after which the number check is rerun on the new outputs. |
| §4.1 Paper IV benchmark | `paper4_heldout_evaluation/`, `paper4_primary_inference/`, `p4e_scale_sensitivity.json` | `verify`. These are saved records; the archive is not included. |
| §4.2 Archive context (REML, N2, Gate 3A) | `PAPER3_REML_CORRECTION.md`, `N2_RESULT_RECORD.md`, `gate3a_out/gate3a_summary.json` | `verify`. Gate 3A is recomputed from its saved summary. The REML and N2 figures are checked as transcriptions of their records. |
| §4.2 NHANES 2011–12 development | `nhanes_fa_out/FAS_G_development_v04_result.json` and its redacted reading copy | `verify` |
| §4.3 Stability simulations; Table 3 | `nhanes_fa_prediction_v0.4.json`, `nhanes_fa_stab_out/`, `nhanes_fa_stability_*_result*.json` | `verify`, 16 figures. `replay`, independent integer check and Gaussian margin check. |
| §4.4 NHANES 2013–14 evaluation (E1, E2, E3); Table 4 | `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`, with its authorisation, attempt and timestamp records | `verify`, number check and `h_result_check.py` |
| §4.5 Post hoc analyses | `METHOD_ENHANCEMENT_*`, `NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json`, `POSTHOC_E1_SENSITIVITY_v0.1.json`, `G1R_EVIDENCE_TIMING_CHECK_v0.1.json` | `verify`, number check. `replay`, every script; the timing check needs `--research-repo`. |
| S1 Table (file identities) | `MANIFEST.csv`, `SHA256SUMS.txt` | `verify`, hashes. All 89 S1 Table hashes match the files here. |
| S2–S8 Tables, S1 Fig | The sources listed in `REPRODUCTION_GUIDE.md` §15 | The numbers the paper quotes from them are in the number check. The export scripts are not included. |

`REPRODUCTION_GUIDE.md` describes each study's computation step by step, with file roles and the commands for full reruns.

## Verification record

Both runs were made on 9 December 2026.

- **Linux:** `reproduce.py all --research-repo …` on Linux x86_64, with Python 3.13.18, NumPy 2.4.4 (scipy-openblas),
  SciPy 1.17.1 and pandas 3.0.2, the versions pinned in `requirements.txt`. All 34 checks passed. Level B took about
  8.5 minutes.
- **macOS:** `reproduce.py replay`, run by the author on macOS arm64 (Apple silicon), with Python 3.14.7, NumPy
  2.5.4, SciPy 1.18.1 and pandas 3.1.0. All 26 Level B checks passed in about 5.5 minutes. The timing check was not
  requested in this run.

| Rerun | Linux x86_64 | macOS arm64 |
|---|---|---|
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
  CPU-hours. The commands are in `REPRODUCTION_GUIDE.md` §5.2 and §7.2; neither was executed for this package.
- **NHANES analyses.** These need the CDC public-release files `FAS_G`, `DEMO_G`, `FAS_H` and `DEMO_H`, which are not
  redistributed here. Their pinned hashes and the replay commands are in `REPRODUCTION_GUIDE.md` §2.2 and §10–§13.
  Participant-level outputs must stay local; `.gitignore` blocks the known ones.
- **Archive studies.** Paper IV, the REML correction, N2 and Gate 3A need the 186-record development archive and its
  loader, which are not included. These results are reported from their saved records.
- **Other figures.**
  - The power figure in §2.3 (7.42% at ν = 389) is derived in S1 Appendix (0.0741555), not by a package script.
  - The detection-limit counts in §4.2 (1,862 of 3,873 and 1,531 of 3,931) come from the CDC codebooks. They are
    recorded in `NHANES_FA_PROTOCOL_v0.4.md`.
- **Software versions.** These were recorded only for the 2013–14 evaluation and the E1 sensitivity script.

## Repository layout

| Location | Contents |
|---|---|
| `reproduce.py` | The entry point described above. It is new in package version 1.14.0 and calls the frozen scripts unchanged. |
| `REPRODUCTION_GUIDE.md` | The detailed computation guide: algorithms, file roles, Level B and C commands |
| `nhanes_fa/frozen/` | The two frozen selector modules shared by every study |
| `nova_d_out/`, `g1r_out/` | Freeze records, replicate logs and results of the synthetic studies |
| `nhanes_fa_out/`, `nhanes_fa_stab_out/` | Aggregate outputs of the NHANES development and stability runs |
| `gate3a_out/`, `paper4_*` | Aggregate outputs of the archive studies |
| `Development_only/` | Two 2011–12 diagnostics run before the evaluation protocol was frozen |
| Top level | Protocols, result records, runners, checks and post hoc scripts |
| `MANIFEST.csv`, `SHA256SUMS.txt` | Role, SHA-256, source commit and licence of every file |

## Licences and citation

Code (`*.py`) is under the MIT License (`LICENSE_MIT.txt`). Protocols, records, reports and aggregate results are under
CC BY 4.0 (`LICENSE_CC_BY_4.0.txt`). The two RFC 3161 timestamp receipts (`*.tsr`) keep their issuer's terms. NHANES
data are not redistributed. `LICENSE.md` and `MANIFEST.csv` give the licence of each file.

Please cite the paper. To cite this package, use `CITATION.cff` (GitHub's "Cite this repository").
