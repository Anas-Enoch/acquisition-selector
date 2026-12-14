# Detailed reproduction guide: *From prediction gain to measurement choice in budget-one metabolite reconstruction*

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.
This guide is part of package version 1.19.2. It documents every study's computation, file roles and replay
commands in detail. Start with `README.md` at the repository root, which explains what the paper's numbers rest on and runs the checks with
one command (`reproduce.py`). Section numbers in this guide are its own. Section numbers in parentheses, such as
(§3.1), refer to manuscript version 1.19. Version 1.19 changes two phrases in the Discussion of version 1.18 and
no number or section number.

Manuscript version 1.15 stopped reporting the results recorded on an earlier archive of public study records
(§8 and §9 of this guide). Their saved records stay in the package unchanged and are still checked, as legacy items.
Version 1.18 moved two of the post hoc analyses, and the full benchmark-sensitivity and loss-excess calculations,
from §4.5 to S1 Appendix S1.5; §14 of this guide says which.

**Where things are.** Since package version 1.19.2 the repository has three folders. `study_files/` holds the
study files; this guide calls it the *package root*, and every command below runs from there (`cd study_files`).
`checks/` holds the four scripts that check saved results (`paper_number_check_v0.1.py`,
`h_result_check.py` and the two review checks of §14.1) with the review checks' saved outputs; from the package root
they run as `python3 -I -B ../checks/SCRIPT …`. This guide is in `docs/`. `reproduce.py`, `MANIFEST.csv` and
`SHA256SUMS.txt` are at the repository root, and the two hash lists give every path from there. File names in this
guide without a folder are relative to the package root.

This package contains every protocol, script, frozen record and saved result that the manuscript's numbers rest on. It
also includes the scripts needed to recompute those numbers, and nothing else. Every study file sits in `study_files/`
at the same relative path it had in the research repository, [Anas-Enoch/Pathway_Identifiability](https://github.com/Anas-Enoch/Pathway_Identifiability),
because the scripts hard-code those paths and check many inputs by SHA-256. `MANIFEST.csv` gives each file's role,
SHA-256 and source commit. `SHA256SUMS.txt` verifies every package file except itself and the three repository
metadata files, `CITATION.cff`, `.gitignore` and `.gitattributes`.

> **Do not move or rename files inside `study_files/`.** Several scripts refuse to run when a pinned input has a
> different hash or path.

---

## Contents

1. [What can be reproduced, and how](#1-what-can-be-reproduced-and-how)
2. [Setup](#2-setup)
3. [Rules for running anything](#3-rules-for-running-anything)
4. [Shared frozen machinery](#4-shared-frozen-machinery)
5. [NOVA-D: nonlinear acquisition recovery (§3.1)](#5-nova-d-nonlinear-acquisition-recovery-31)
6. [NOVA-D population diagnostic (§3.1)](#6-nova-d-population-diagnostic-31)
7. [G1-R: finite-sample decision regret (§3.2)](#7-g1-r-finite-sample-decision-regret-32)
8. [Legacy archive result: Paper IV benchmark](#8-legacy-archive-result-paper-iv-benchmark)
9. [Legacy archive results: REML, N2, Gate 3A](#9-legacy-archive-results-reml-n2-gate-3a)
10. [NHANES 2011–12 development run (§4.2)](#10-nhanes-201112-development-run-42)
11. [Whole-cycle stability simulations (§4.3)](#11-whole-cycle-stability-simulations-43)
12. [Development-only diagnostics (§4.4)](#12-development-only-diagnostics-44)
13. [NHANES 2013–14 evaluation (§4.4)](#13-nhanes-201314-evaluation-44)
14. [Post hoc analyses (§4.5)](#14-post-hoc-analyses-45)
15. [Supporting Information tables and figure](#15-supporting-information-tables-and-figure)
16. [Known gaps](#16-known-gaps)
17. [Licences](#17-licences)
18. [Checks run when this package was built](#18-checks-run-when-this-package-was-built)

---

## 1. What can be reproduced, and how

| Level | What it does | Studies | Time | Needs |
|---|---|---|---|---|
| **A. Number check** | Recomputes 49 headline numbers and Tables 1, 2 and 4 from the saved outputs | All | Seconds | This package |
| **B. Re-analysis** | Reruns each study's frozen analysis on its saved replicate log | NOVA-D, G1-R | Minutes | This package |
| **C. Full rerun** | Regenerates the data and results from code and seeds | NOVA-D, G1-R, population diagnostics, post hoc | Population diagnostics and post hoc: seconds to minutes. G1-R recorded about 20 minutes of chunk wall time. NOVA-D recorded about 145 CPU-hours across four partitions. | This package. The timing check also needs Git history (§14). |
| **C. Full rerun** | Regenerates the data and results from code and the public CDC files | NHANES development, stability, development-only, 2013–14 evaluation | Minutes to hours | Public CDC files with the pinned hashes (§2.2) |
| **D. Saved results only (legacy)** | Results recorded on the 186-record development archive. Printed in manuscript versions 1.12 to 1.14 only | Paper IV, Paper III REML, N2, Gate 3A | n/a | Archive not in this package (§16) |

Start with Level A:

```bash
cd study_files
python3 -I -B ../checks/paper_number_check_v0.1.py .
```

It prints each manuscript value next to the value recomputed from the saved file, with OK or MISMATCH. The script
exits 0 only if all 49 checks agree. It reads saved results only. Two of the 49 concern the archive results that the
manuscript no longer prints (the G1 minus RIG contrast and the Gate 3A agreement count). The script is unchanged
since package version 1.12.0, so it still labels them 4.1 and 4.2.

`reproduce.py verify` runs this check together with the hash checks, the 2013–14 result checker, the two review
check scripts (§14.1) and 36 further figures. `reproduce.py replay` runs the Level B commands below, plus the population diagnostics and post hoc
scripts, in a temporary copy (README, "Verification record").

---

## 2. Setup

### 2.1 Software

The 2013–14 evaluation recorded Python 3.14.7, NumPy 2.4.4, pandas 3.0.2 and SciPy 1.17.1. The post hoc E1 script
recorded Python 3.13.18 and SciPy 1.18.1. Other runs did not record versions. `requirements.txt` pins the versions
recorded for the evaluation:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

pandas is needed only to read the CDC XPT files. All scripts use `python3 -I` (isolated mode). Several also use `-B`.

### 2.2 Public NHANES files (not redistributed here)

The NHANES scripts use the CDC public-release XPT files. Put the files required for each replay in a directory named
`nhanes_data` next to the package folder (for `study_files/` itself, at the repository root), using the exact names below. Run the examples from the working copy’s
package root so that `../nhanes_data` resolves to that directory. The development-only diagnostics in §12 use
that sibling directory directly.

| File | Content | Pinned SHA-256 | Source page |
|---|---|---|---|
| `FAS_G.xpt` | 2011–12 serum fatty acids | 5a8a907c9797b00d4f9d4dfbf0613e68d14d833d332f2aa3d9dfbedb3525063b | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/FAS_G.htm |
| `DEMO_G.xpt` | 2011–12 demographics and design variables | eaf0525d1952626885af3e935415a1f66ad62c18698080e7354789c125af252d | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DEMO_G.htm |
| `FAS_H.xpt` | 2013–14 serum fatty acids | 2a1ffa185c4276b4b549ff9949bc07c5bdb38e5cf5b06b36edfac35f0ad54d8f | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/FAS_H.htm |
| `DEMO_H.xpt` | 2013–14 demographics and design variables | f8f0cbb3085a323d4cde22349b164878fea1e64dbc404e65b5815c7816b547d7 | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DEMO_H.htm |

These SHA-256 values identify the files used in November 2026. The adjacent-cycle and development-only diagnostics
enforce the file digests. Before using the development or stability runners in §§10–11, compare the two 2011–12
file hashes against this table. Those runners record the raw input digests, so this comparison establishes that the
inputs match the recorded run.

Participant-level tables derived from these files, such as joined rows or per-participant losses, are never committed.
Scripts that write such a file mark it as local.

### 2.3 Layout

| Location | Contents |
|---|---|
| `nhanes_fa/frozen/` | The two frozen selector modules shared by every study (§4) |
| `nova_d_out/`, `g1r_out/` | Freeze records, replicate logs and results of the two synthetic studies |
| `nhanes_fa_out/`, `nhanes_fa_stab_out/` | Saved aggregate outputs of the NHANES development and stability runs |
| `gate3a_out/`, `paper4_*` | Saved aggregate outputs of the archive studies |
| `Development_only/` | The two 2011–12 diagnostics run before the evaluation protocol was frozen |
| `CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/` | The two Supporting Information tables read by the population audit at a hard-coded path |
| Top level | Protocols, result records, runners, checks and post hoc scripts |

---

## 3. Rules for running anything

1. **Work in a copy.** Several commands write fixed output names, and some remove or refuse existing files:
   - `nova_d_run.py analyze` rewrites `nova_d_out/nova_d_result.json`.
   - `g1r_integrity.py` deletes `g1r_out/integrity.json` before writing a new one.
   - `g1r_run.py analyze` rewrites `g1r_out/g1r_result.json`.
   - The `freeze` commands refuse to run if outputs exist.
   - `nhanes_fa_run.py dev` refuses if its result exists.
   - The 2013–14 runner writes its attempt record with exclusive create.
   
   Use separate working copies for workflows that regenerate files. In particular, the stability fit rewrites
   `dev_fit.json`, which the adjacent-cycle and development-only diagnostics require at its original hash. Compare
   byte-for-byte outputs with `SHA256SUMS.txt`. Compare numerical fields when outputs include new timestamps or
   environment metadata.
2. **Check outputs by hash.** The saved outputs are the as-executed record. A rerun reproduces the result if the new
   file's hash, or the numbers the manuscript uses, match.
3. **Freezes bind files by hash.** The NOVA-D and G1-R runners check the protocol and their own hashes against the
   freeze record before `run` and `analyze`. Editing any bound file, even its whitespace, makes them refuse.
4. **Use local inputs for the replays.** The prerequisites are the installed dependencies, the relevant CDC files,
   and a Git checkout with the historical commit for the timing check in §14.

---

## 4. Shared frozen machinery

Every selection decision in every study is made by two modules that have not changed since October 2026. Each caller
checks their SHA-256 before importing them.

### 4.1 `nhanes_fa/frozen/p5_gate3a.py` (SHA-256 4600e2f3…)

**G1 rule, `g1_pick(O, T, P)`.** This is the comparator throughout the paper. Inputs: observed panel `O` (n × o),
targets `T` (n × t) and candidates `P` (n × m).

1. Stack `Z = [O, T, P]` and standardise each column with mean and ddof-1 SD. An SD ≤ 1e-12 is replaced by 1.
2. `S = cov(Z)` with ddof 1. With `d = o + t + m`, set the shrinkage weight `α = min(1, max(0.05, d/(d+n)))`.
3. Shrink: `S ← (1−α) S + α (tr S / d) I`.
4. Add the ridge `10⁻⁶ I` to the observed block, `S_OO`.
5. Schur quantities: `C = S_TP − S_TO S_OO⁻¹ S_OP` and `v = diag(S_PP − S_PO S_OO⁻¹ S_OP)`.
6. Score each candidate as `s_j = Σ_k C_kj² / max(v_j, 10⁻¹²)`.
7. Return `argmax_j s_j`; NumPy argmax gives the lowest index on ties.

Manuscript §2.2 rewrites this score as a ridge-regularised Schur score with an added variance term. The algebra is in S1
Appendix.

**Outer folds, `folds_for(subjects, seed)`.** The distinct subject IDs are sorted and permuted with
`numpy.random.default_rng(seed)`. A subject's fold is its permutation index mod 5. Rows sharing a subject always share a
fold.

**Log rule, `LogRule`.** It is fitted on training rows only, per feature:
- a feature with any negative value is left unchanged;
- a feature with no positive value is dropped;
- any other feature becomes `log(x + c)`, where `c` is half its smallest positive value.

**Predictor families.**
- `P0`: standardised linear ridge.
- `P1`: ridge after the log rule.
- `P2`: quadratic and interaction features.
- `P3`: RBF kernel ridge, using the median-distance bandwidth heuristic.

The `run` and `secondary` commands implement Gate 3A on the archive (§9).

### 4.2 `nhanes_fa/frozen/p6_n2.py` (SHA-256 681ce852…)

This module checks `p5_gate3a.py` by hash, then provides the nonlinear machinery.

- **Prediction grid, `predict_grid("rbf", …)`.** Kernel ridge regression on the log-rule-standardised inputs `[O]` or
  `[O, x_j]`. The kernel is `exp(−‖a−b‖² / (2 (bw·m)²))`, where `m` is the median pairwise training distance. The grid
  is `bw ∈ {0.5, 1, 2}` × `λ ∈ {10⁻², 10⁻¹, 1, 10, 10², 10³, 10⁴}`, 21 settings.
- **Cross-fitted scores, `inner_scores`.** These are computed on the outer-training rows only.
  1. Make 5 inner folds (`permutation(n) mod 5`, seed `20261019 + k`).
  2. Record the held-out squared loss of the base model and of each augmented model at every grid setting.
  3. Choose each model's setting by its inner total loss.
  4. Compute per-row scores `ψ_ij = l_i(O) − l_i(O ∪ {j})`. This is the orthogonal score of the cross-fitted design.
- **The three NOVA picks.**
  - `NOVA-V = argmax_j mean_i ψ_ij`.
  - `NOVA-U = argmax_j (mean − 1·SE)`.
  - `NOVA-S` uses NOVA-V's pick only when the paired mean of `ψ_{i,jV} − ψ_{i,jG1}` exceeds 2 of its standard errors.
    Otherwise it uses the G1 pick.
- **Target scale.** Each target is divided by `max(sd_t, 0.01 × median_t sd_t)`, the FLOOR rule.
- **Bounded loss.** Each squared target error is capped at 25 (`CAP`).

---

## 5. NOVA-D: nonlinear acquisition recovery (§3.1)

**Question.** When a candidate carries a planted nonlinear advantage, does the frozen NOVA-S gate recover it? Does a
near-tie screen help?

**Files.**
- Protocol: `NOVA_D_PROTOCOL_v0.3.md`, frozen 2026-11-05T21:11:39Z.
- Code: `nova_d_calib.py` (calibration) and `nova_d_run.py` (runner).
- Integrity check: `nova_d_integrity.py`.
- Outputs: `nova_d_out/selftest.json`, `FREEZE.json`, `replicates.jsonl` (7,200 records), `integrity.json` and
  `nova_d_result.json`.
- Record: `NOVA_D_RESULT_v1.2.md`.

### 5.1 Computation

1. **Calibration (`nova_d_calib.build`).** All quantities are population quantities.
   - The candidate gains are `G_1 = 1`, `G_2 = 1 − Γ` and `G_j = (1 − Γ) r^{j−2}` for 20 candidates.
   - A nonlinear value `H` is added to one designated candidate.
   - The noise variance is fixed by the irreducible-noise share `ψ = d_T σ_ε² / R_∅ = 0.25`.
   - `r` is found by bisection and `H` in closed form, so that `A = V_{jG}/R_∅` and
     `ρ_pop = (V_{j*}/V_{jG} − 1)/(1 − A)` hit their targets exactly.
   - Both identities are exact, using Pythagoras for squared-error Bayes risk.
   - `python3 -I nova_d_calib.py` writes `nova_d_calibration_sweep.json`.
2. **Grid (`conditions()`).** There are 72 conditions:
   - 8 mechanism–advantage cells: M1 Gaussian null with Γ = 0.20; M3 near-tie null with Γ = 0.02; M2 with the
     advantage on the Gaussian runner-up, Γ = 0.02 and ρ_pop ∈ {0.05, 0.10, 0.40}; M4 with the advantage on rank 7,
     Γ = 0.20 and the same ρ_pop values;
   - crossed with `n ∈ {128, 512, 1024}` and `A ∈ {0.05, 0.15, 0.20}`.
   
   The primary condition is index 31 (M2, ρ_pop = 0.10, n = 512, A = 0.15). The positive control is index 43 (M2,
   ρ_pop = 0.40, n = 1024, A = 0.15).
3. **Distribution (`structure`, `sample`).** Each condition's structure is seeded by SHA-256 of the salt
   `NOVA-D-SYNTH-V03|` plus the condition fields.
   - The observed panel is `O ~ N(0, Σ)`, with `Σ_ab = 0.5^{|a−b|}` and 20 variables.
   - The candidates are `X = aO + u`, with `u ~ N(0, 0.5 I)`.
   - The targets are `T = bO + λu + ν h(u/√0.5) + ε`, where `h(z) = (z² − 1)/√2` is the second Hermite polynomial.
   - Marginal target variances are equal. A moment self-test checks the sampler against the closed forms.
4. **One replicate (`replicate`, `fold_loop`).**
   - Draw `n` design rows and 5,000 evaluation rows from separately seeded streams, and standardise targets with the
     FLOOR rule using design SDs.
   - For each of the 5 outer folds, on the training rows:
     - compute the G1 pick and the observed G1 relative top-two gap `Γ_obs`;
     - compute the NOVA-V, NOVA-U and NOVA-S picks (§4.2);
     - refit each picked candidate's model and the base model, and score them on the 5,000 evaluation rows;
     - record the oracle regret `(V_{j*} − V_j)/R_∅`.
   - The near-tie policy at threshold γ uses NOVA-S when `Γ_obs ≤ γ`, and G1 otherwise, for
     γ ∈ {0.02, 0.05, 0.10, 0.25, ∞}.
5. **Analysis (`analyze`).** For each arm, pool the loss sums over the replicates.
   - `A = 1 − L_G1/L_∅`, `Δ = 1 − L_arm/L_G1`, `ρ = Δ/A` and `κ = ρ/ρ_pop`.
   - Draw 2,000 bootstrap resamples of replicates, keeping each replicate's 5 folds together, seeded by the analyze
     salt.
   - Lower bounds are 5th percentiles and two-sided intervals are 2.5–97.5th percentiles.
   - Prespecified decisions: positive-control viability needs `ρ_lcb95 > 0.10` at index 43, and primary recoverability
     needs `ρ_lcb95 > 0` at index 31.
   - The validity check flags any M1 or M3 condition with `ρ ≥ 0.10`.
   - A near-tie screen is effective where the paired ρ difference against unscreened NOVA-S has an interval above
     zero.

### 5.2 Commands

```bash
# Level B: re-analysis of the saved replicate log (in a working copy)
python3 -I -B nova_d_integrity.py &&
python3 -I -B nova_d_run.py analyze
```

```bash
# Level C: full rerun (in a separate working copy with an empty nova_d_out/)
python3 -I -B nova_d_run.py selftest &&
python3 -I -B nova_d_run.py freeze &&
python3 -I -B nova_d_run.py run &&
python3 -I -B nova_d_integrity.py &&
python3 -I -B nova_d_run.py analyze
```

Run each level separately. The default `run` covers all 72 conditions and 7,200 replicates. To run in chunks, use
`python3 -I -B nova_d_run.py run --cond a:b` after a successful self-test and freeze. Use the four half-open ranges
`0:18`, `18:36`, `36:54`, and `54:72` in sequence, with one process writing the replicate log at a time.
Run the integrity check and analysis after all chunks finish. With the same freeze and an intact partial log,
repeating an interrupted run skips previously recorded condition and replicate pairs.

On the same software stack, compare the Level B result hash with `SHA256SUMS.txt`. For Level C, compare the
replicate records apart from their `sec` field and compare the numerical results. The new freeze timestamp also
changes the result file, which embeds the freeze. Different NumPy or BLAS builds can affect low-order digits in
kernel solves and, rarely, a near-tied pick.

### 5.3 Manuscript numbers

| Manuscript | Source field |
|---|---|
| 0/500 NOVA-S departures, ρ = 0 and lower bound 0 (Table 1) | `nova_d_result.json` conditions 31 and 43: `p_dep` and `arms["NOVA-S"]` |
| No effective near-tie threshold; 18 intervals wholly below zero | `decisions.near_tie_effective_conditions` and `paired_screen_gain` |
| NOVA-V disagreements 75 and 83; largest paired statistics 1.19 and 1.03; optimum-pick rates | `replicates.jsonl` fields `picks`, `t` and `jstar`; recomputed by `paper_number_check_v0.1.py` |

---

## 6. NOVA-D population diagnostic (§3.1)

**Question.** Applied to the exact population covariance, does the frozen G1 rule pick the same winner as the
unregularised Gaussian score?

**Files.**
- `nova_d_exact_ordering.py` uses the floor, α = 0.05, and writes `nova_d_out/exact_ordering.json`.
- `nova_d_exact_ordering_alpha_n.py` uses the operative α and writes `nova_d_out/exact_ordering_alpha_n.json`.
- Note: `NOVA_D_EXACT_ORDERING_NOTE_v1.2.md`.

**Computation.**
1. For each of the 72 conditions, rebuild the structure with `nova_d_run.structure`. This draws no sample.
2. Form the exact covariance of `[O, T, X]`:
   - `Σ_OP = Σa′` and `Σ_OT = Σb′`;
   - `Σ_PP = aΣa′ + s² I` and `Σ_TP = bΣa′ + s²λ`;
   - `Σ_TT = bΣb′ + s²λλ′ + νν′ + σ_ε² I`.
3. Apply the G1 algebra of §4.1 to that matrix. The second script uses
   `α_n = min(1, max(0.05, 60/(60 + ⌊0.8n⌋)))`, which is 0.370 at n = 128, 0.128 at n = 512 and 0.068 at n = 1024.
4. Compare the resulting argmax with the Gaussian argmax of `G` and with the nonlinear optimum `j*`.

**Commands.** In a working copy, run `python3 -I -B nova_d_exact_ordering.py` and
`python3 -I -B nova_d_exact_ordering_alpha_n.py` for the two variants. Each rewrites its own JSON in
`nova_d_out/` and uses no external data.

**Numbers.**
- Manuscript: 27 of 72 changes; 24 of 36 at the 2% gap and 3 of 36 at the 20% gap; gaps of 3.2% and 4.1%.
- Source: `exact_ordering_alpha_n.json` `summary`, fields `n_flips_at_alpha_n`, `flips_at_alpha_n_by_gamma_rel`,
  `primary_31.top2_relgap` and `positive_control_43.top2_relgap`.
- The statement that both actual fold-training sizes give the same winner is checked in the population audit (§14.3).

---

## 7. G1-R: finite-sample decision regret (§3.2)

**Question.** In a purely Gaussian setting, does replacing G1's joint shrinkage with residual scoring after a
GCV-tuned ridge reduce decision regret? Does it avoid harm where G1's population winner is already right?

**Files.**
- Protocol: `G1_REGULARISATION_PROTOCOL_v0.5.md`, frozen 2026-11-07T22:21:00Z.
- Code: `g1r_run.py` and `g1r_integrity.py`.
- Outputs in `g1r_out/`:
  - `selftest.json`, which holds the pre-run Objective A tables;
  - `FREEZE.json`;
  - `replicates.jsonl.gz`, 360,000 records;
  - `integrity.json` and `g1r_result.json`;
  - `SHA256SUMS_G1R_v1.0.txt`.
- Records: `G1R_RESULT_v1.1.md` and `S6A_FROZEN_OBJECTIVE_A_v0.1.csv`.

### 7.1 Computation

1. **Grid.** 360 conditions:
   - training size `n ∈ {102, 410, 820, 1640, 3280}`;
   - × AR correlation `φ ∈ {0, 0.5, 0.8, 0.95}` of the 20 observed variables;
   - × relative top-two gap `Γ ∈ {0.02, 0.05, 0.20}`;
   - × `A ∈ {0.05, 0.15, 0.20}`;
   - × equal (0.5) or heterogeneous (0.25–0.75, permuted) candidate residual variances.
   
   Each structure comes from `nova_d_calib.build("M1", …)`, so there is no nonlinear term. It is seeded by salt
   `G1R-V02|` and the condition string.
2. **Replicate.** There are 1,000 per condition. Draw `n` training rows; there is no evaluation sample. On the
   standardised sample covariance `S`, compute the picks of eight arms:

   | Arm | Rule |
   |---|---|
   | A0 | Frozen `g1_pick` |
   | A2 | Multivariate ridge of the targets and candidates on `O`. λ is chosen by GCV over `{0} ∪ logspace(−6, 2, 81)` (82 values). Candidates are scored with the covariances of the ridge residuals (`residual`), with no variance floor. |
   | A2S | Schur form at the same λ (`schur`) |
   | A2′ (`A2p`) | Unregularised Schur form, λ = 0 |
   | A3 | Frozen algebra with the shrinkage weight not floored, `α = d/(d+n)` |
   | A4 | Ledoit–Wolf shrinkage intensity, then the Schur form with ε = 10⁻⁶ |
   | A2_b0.5, A2_b1 | A2 with candidate variances pooled toward their mean by β = 0.5 and 1 |

   Gates stop the run on any non-finite value, on a mirror mismatch with A0, or on a failure of the A1 equivalence gate
   (relative tolerance 10⁻¹²).
3. **Regret.** Each pick's regret is exact: `r(j) = (G_{j*} − G_j)/R_0`, from the known population.
4. **Designation, fixed at freeze.**
   - D1 is the first condition in a fixed 2%-gap list whose population winner changes under the frozen rule. It is
     index 110 (φ = 0.8).
   - D2 is the first 20%-gap condition whose population winner does not change. It is index 104 (φ = 0.5).
   - Both have n = 410, equal variances and A = 0.15.
5. **Analysis (`analyze`).** It requires a passing `integrity.json` bound to the log, freeze and checker hashes. For
   each condition and arm it records:
   - mean regret and optimum-pick rate;
   - a Clopper–Pearson upper bound on the misselection probability;
   - bootstrap contrasts against A0, with 2,000 resamples of replicates: `mean(f·r_A0 − r_arm)`, using `f = 1`,
     `f = 0.9` (Q1) and `f = 1.1` (Q2).
   
   - **H1:** the Q1 lower bound (5th percentile) at D1 is above 0.
   - **H2:** the Q2 lower bound at D2 is at least 0.
   - A contrast is unassessable if either arm has fewer than 10 replicates with positive regret.
   - Secondary contrasts: `r_A2 − r_A2S` (form) and `r_A2 − r_A2p` (tuning).

### 7.2 Commands

```bash
# Level B (in a working copy without an existing decompressed log)
gunzip -k g1r_out/replicates.jsonl.gz &&
python3 -I -B g1r_integrity.py &&
python3 -I -B g1r_run.py analyze
```

```bash
# Level C (in a working copy with an empty g1r_out/ directory)
python3 -I -B g1r_run.py selftest &&
python3 -I -B g1r_run.py freeze &&
python3 -I -B g1r_run.py run &&
python3 -I -B g1r_integrity.py &&
python3 -I -B g1r_run.py analyze
```

Run each level separately. The decompressed Level B log has SHA-256 `ea33587e…`, listed in
`g1r_out/SHA256SUMS_G1R_v1.0.txt`. That historical manifest lists an older report outside this package, so use its
entry for the log. The integrity checker also binds its report to the log, checker and freeze.

By default, `run` covers all 360 conditions (indices 0 through 359), with 1,000 replicates per condition.
To run in chunks, complete `selftest` and `freeze` first, then call `python3 -I -B g1r_run.py run --cond a:b`
once per range, in sequence: `0:72`, `72:144`, `144:216`, `216:288`, and `288:360`. The upper endpoint is
excluded. Run the integrity check and analysis after all five chunks finish. The chunks share one append-only
log, so run one at a time. To resume with the same freeze and an intact partial log, repeat the interrupted
`run` command. The runner skips condition and replicate pairs already recorded.

These Level B commands were executed for package v1.14.0 (README, "Verification record"). On Linux x86_64 with
NumPy 2.4.4, `g1r_integrity.py` rejects 3,631 records because one grid value, 10^−0.8, from `np.logspace`
differs by one unit in the last place from the value stored in the log, and the checker tests exact membership.
`reproduce.py replay` detects this case, reruns the checker with the grid widened by one ulp in memory, and then
runs the unmodified `g1r_run.py analyze`. The resulting integrity report is byte-identical to the saved one.
On macOS arm64 with NumPy 2.5.4, the checker passes unmodified.

### 7.3 Manuscript numbers

| Manuscript | Source |
|---|---|
| Table 1 rows D1 and D2; hit rates; mean regrets | `g1r_result.json` conditions 110 and 104: `arms`, `contrasts_vs_A0.A2.Q1` and `Q2` |
| Objective A counts: 38, 24, 20, 16, 19 and 38, 24, 20, 14, 7 | `g1r_out/selftest.json`, exported to `S6A_FROZEN_OBJECTIVE_A_v0.1.csv`; provenance checked by `g1r_evidence_timing_check_v0.1.py` (§14.4) |
| Secondary contrasts; 301 and 302 assessable | `g1r_result.json` `secondary`, exported to `S8_PRESPECIFIED_SECONDARY_CONTRASTS_v0.1.csv` |
| Analogous bar 0.01257 (20.5% and 9.9%) and **Table 2** | Computed from `g1r_result.json` by `paper_number_check_v0.1.py`. Per condition, `A_G1 = A − r̄_A0` and `bar = 0.10·A_G1·(1 − A_G1)`; recovery is `r̄_A0 − r̄_A2`. Interval counts use the `contrasts_vs_A0.A2.plain` two-sided intervals of assessable conditions. |

---

## 8. Legacy archive result: Paper IV benchmark

> **Not reported since manuscript version 1.15.** Manuscript versions 1.12 to 1.14 printed these figures in §4.1.
> The archive pipeline is not public, so the figures cannot be regenerated from public inputs, and the manuscript now
> states only that earlier exploratory archive analyses took place. The records below are unchanged.

**Saved results.**
- `paper4_heldout_evaluation/p4e_primary_descriptive.json` gives the mean G1 minus RIG contrast, 0.0193, with 51
  positive, 38 negative and 97 zero.
- `paper4_primary_inference/p4g_structural_zero_audit/p4g_structural_zero_audit.json` gives the equal-study bootstrap
  interval [−0.0303, 0.0942] and the structural-zero audit.

**Post hoc sensitivity: `p4e_scale_sensitivity.py`.**
- Input: the archive's `record_results.csv` (SHA-256 a4428575…), which is not in this package (§16).
- Step 1: it reproduces the archived primary exactly and stops if it cannot.
- Step 2: it applies two exclusion rules that look only at RMSE levels, never at the contrast:
  - A: maximum RMSE above 10⁹;
  - B: maximum RMSE above 10.
- Output: `p4e_scale_sensitivity.json`. Rule B gives the mean of −0.012 quoted in manuscript versions 1.12 to 1.14, and
  the dropped record contributes +5.82.

---

## 9. Legacy archive results: REML, N2, Gate 3A

> **Not reported since manuscript version 1.15.** Manuscript versions 1.12 to 1.14 printed these figures in §4.2.

These results come from the 186-record development archive. The package holds their saved records.

| Result | Record | Code | Note |
|---|---|---|---|
| Converged REML, +0.00867 [0.00659, 0.01075] | `PAPER3_REML_CORRECTION.md` | Check script named in the record; not in this package | A numerical correction of the frozen estimator |
| NOVA-S acquisition contrast, +0.112% [0.029%, 0.221%], below 0.29% | `N2_RESULT_RECORD.md`, `N2_REPLAY_RECORD.md` | `nhanes_fa/frozen/p6_n2.py run --bench … --protocol N2_PROTOCOL_v1.0.md` | Raw outputs (`n2_summary.json`, 4662e9c9…) are not public |
| Gate 3A refit agreement, 3,376 of 4,760 | `gate3a_out/gate3a_summary.json`, with `gate3a_secondary.json` and `gate3a_run_manifest.json` | `nhanes_fa/frozen/p5_gate3a.py run --bench …` | `g1_fold_vs_full_design_agreement` |
| Claim–evidence summary | `SELECTOR_CLAIM_EVIDENCE_MATRIX_v0.4.md` | — | Secondary source for the Gate 3A and NOVA-S figures |

The archive runners bind the archive's own loader by hash (`AUDIT_SHA`, `PREDICTOR_SHA` in `p5_gate3a.py`). They need
`--bench` pointing at that archive.

---

## 10. NHANES 2011–12 development run (§4.2)

**Files.**
- Protocol: `NHANES_FA_PROTOCOL_v0.4.md`.
- Runner: `nhanes_fa_run.py` (SHA-256 f85d5235…).
- Inputs: `nhanes_fa_analytes.json` (29 analytes), `nhanes_fa_block.json` (v0.3 block 1) and
  `nhanes_fa_blocks_v0.4.json` (the five blocks, e3e1d8ac…).
- Freeze hashes: `NHANES_FA_FREEZE_HASHES_v0.4.txt`.
- Output: `nhanes_fa_out/FAS_G_development_v04_result.json` (f7f9f5ca…).
- Reading copy: `NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json`.
- Record: `NHANES_FA_RESULT_v1.1.md`.

### 10.1 Computation

1. **Block allocation (`alloc`, `alloc5`).**
   - Order the analytes by class (SFA, MUFA, PUFA), then by the SHA-256 of salt plus variable name.
   - Assign roles in rotation O, T, P. This gives 10 observed, 10 target and 9 candidate analytes per block.
   - Block 1 uses salt `NHANES-FA-v0.2|`, and blocks 2–5 use `NHANES-FA-v0.4|k|`.
2. **Loading and eligibility (`load_cycle`).**
   - Join FAS_G to DEMO_G on SEQN; duplicate SEQNs or missing design variables stop the run.
   - Eligible participants are aged at least 12, have a positive `WTFAS2YR` and have all 29 analytes non-missing:
     1,725 participants.
3. **Scaling.** Targets are standardised by the FLOOR rule (§4.2). The scales are saved in `standardisation`.
4. **Fitting (`mirror_block`).** Every block uses the same five outer folds (seed 20261103). For each block and fold, the
   frozen calls of §4.2 give the G1, NOVA-V, NOVA-U and NOVA-S picks and their per-participant held-out losses, plus the
   base model alone. A self-test checks that this loop equals the frozen `run_block`.
5. **Design-based ratio (`ratio_linearised`).**
   - The gain is `Σ w (L_base − L_G1) / Σ w L_base`, pooled over the 5 blocks per participant. Weights are
     `WTFAS2YR`; ineligible records contribute zero.
   - The variance is Taylor-linearised, with stratified with-replacement PSUs (`SDMVSTRA`, `SDMVPSU`), and
     `df = PSUs − strata = 17`.
   - The lower bound is one-sided 97.5% with a t multiplier.
6. **Feasibility gate.** GO requires all three of: n ≥ 1,500, at least one NOVA-S departure, and a minimum detectable
   effect of at most 0.30 pp.
   - The result was NO-GO, with 0 departures, so the planned evaluation by this runner never ran.
   - The G1 gain `delta_g1_base` = 15.77% (SE 1.25 pp) is the reference for the 2013–14 benchmark.

**Command (in a working copy, with a new output directory).** Verify the two 2011–12 inputs against §2.2 first.

```bash
python3 -I -B nhanes_fa_run.py dev --fas ../nhanes_data/FAS_G.xpt --demo ../nhanes_data/DEMO_G.xpt \
    --blocks nhanes_fa_blocks_v0.4.json --out replay_dev_out
```

The runner refuses to overwrite an existing development result in the output directory. It writes the aggregate result
and a per-participant loss table (`*_participants.csv`) there. Keep the loss table local.

**About the saved result's SEQN hashes.** The saved result contains `seqn_sha256_list`, the unsalted SHA-256 of each
eligible SEQN, which the runners use to check that the two cycles do not overlap. These hashes can be recovered by
enumerating the public SEQN range. `NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json` replaces the list with one digest
and is the copy to read. The original is kept because the 2013–14 runner and the post hoc scripts pin its exact bytes.

---

## 11. Whole-cycle stability simulations (§4.3)

**Files.**
- Protocol: `NHANES_FA_STABILITY_PREDICTION_PROTOCOL_v0.4.md`. It was uncommitted at execution (see manuscript).
- Runner: `nhanes_fa_stability.py`.
- Outputs: `nhanes_fa_stab_out/dev_fit.json`, `nhanes_fa_prediction_v0.4.json` and `nhanes_fa_stab_out/screen_v0.4.json`.
- Checks: `nhanes_fa_stability_independent_check.py` (+ `_result.json`) and `nhanes_fa_stability_margin_check.py`
  (+ `_result.json`, `_result_local.json`).
- Records: `NHANES_FA_STABILITY_CLOSEOUT_v0.4.md` and `NHANES_FA_STABILITY_CLOSEOUT_ADDENDUM_v0.4_r1.md`.

### 11.1 Computation

1. **Fit (`fit`).**
   - From the 1,725 eligible 2011–12 participants, save the mean and ddof-1 covariance of the 29 analytes, plus the
     full-fit G1 picks and scores and the development fold picks, in `dev_fit.json`.
   - The eligible rows themselves (`dev_rows.npy`) stay local.
2. **Models.**
   - `MG` (Gaussian): draw `n` rows from `N(mean, cov)`.
   - `ME` (empirical): resample participant rows with replacement.
3. **Simulated cycle.**
   - Draw `n` rows and assign hash-based folds (seed 20261104), shared by all blocks.
   - In each block, take the G1 pick on each of the 5 training sets with the frozen scoring.
   - `c_b` is the number of disagreeing pairs among the 10 fold pairs. It can take the values 0, 4, 6, 7, 8, 9 and 10.
   - The cycle's count is `C = Σ_b c_b`.
4. **Prediction table (`predict`, `assemble`).** For both models and every integer `n` from 1,200 to 2,400, run 2,000
   cycles. Save the histogram of `C` and the 2.5% and 97.5% prediction limits.
5. **Screen (`screen`).** The sharpness criterion needs the Gaussian upper limit to be at most 5. No size passed; the
   limit was 6 at all 1,201 sizes. So `freeze` and `run-ext` were never executed.
6. **Independent check.** It recomputes every limit from the saved integer histograms with integer arithmetic,
   `L = min{c : 40·cum(c) ≥ B}` and `U = min{c : 40·cum(c) ≥ 39B}`, and found five empirical upper limits affected by a
   floating-point comparison (S1 Appendix Table B).
7. **Margin check.** This is post hoc.
   - (a) It fits a binomial GLM, logit and quadratic in n, to the 1,201 Gaussian counts with `C ≤ 4`, and gives the
     shortfalls and crossing chances quoted in §4.3.
   - (b) It reproduces the cycles at n = 1,725 and attributes disagreements by block. The Gaussian replay needs the
     runner and the aggregate fit. The empirical replay also needs the local participant rows.

**Commands for the saved table and Gaussian attribution.**

```bash
python3 -I -B nhanes_fa_stability_independent_check.py nhanes_fa_prediction_v0.4.json \
    nhanes_fa_stab_out/screen_v0.4.json nhanes_fa_stab_out/dev_fit.json --out NEW_check.json
python3 -I -B nhanes_fa_stability_margin_check.py nhanes_fa_prediction_v0.4.json \
    nhanes_fa_stab_out/dev_fit.json --runner-dir . --out NEW_margin_MG.json
```

The margin checker always runs part (a). The option `--runner-dir .` also runs part (b) for the Gaussian model.
For empirical attribution, keep that option and add `--rows PATH_TO_DEV_ROWS`, substituting the local
`dev_rows.npy` from the same development inputs and choosing a different output filename.

**Full rerun.** Use a separate working copy without saved prediction parts at `nhanes_fa_stab_out/parts/`.
Verify the two 2011–12 inputs against §2.2 first.

```bash
python3 -I -B nhanes_fa_stability.py fit --fas ../nhanes_data/FAS_G.xpt --demo ../nhanes_data/DEMO_G.xpt &&
python3 -I -B nhanes_fa_stability.py predict --workers 8 &&
python3 -I -B nhanes_fa_stability.py assemble &&
python3 -I -B nhanes_fa_stability.py screen
```

The default prediction grid covers every size from 1,200 through 2,400 at 2,000 cycles for each model.
The predictor skips existing parts by filename. Resume only with parts from the same fit and settings.
The fit writes `dev_rows.npy` and `dev_ids.json` under `nhanes_fa_stab_out/`. Keep both files local.

**Manuscript numbers.**
- Cycles with any disagreement (272 Gaussian, 746 empirical), cycles matching development on all 25 picks (85.0% and
  58.1%), and the per-block attribution. Source: `b_reproduction_and_attribution_at_n_dev` in
  `nhanes_fa_stability_margin_check_result.json`, which holds the Gaussian model, and in `…_result_local.json`, which
  holds both models (the empirical one needed the local rows).
- Table 3 reversal rates: `ds_reversal_prob` in the n = 1,725 entries of `nhanes_fa_prediction_v0.4.json`. For
  example, the Gaussian block 2 rate is 0.063, printed as 6.30%. The closeout addendum tabulates both models.
- Histograms and limits: `hist_C`, `L` and `U` in the same entries. S3 Table and S1 Fig are exported from them (§15).

---

## 12. Development-only diagnostics (§4.4)

The development diagnostics ran on 2011–12 data before the evaluation protocol was frozen. For raw data, they
read the two pinned 2011–12 files in the sibling `nhanes_data` directory. They also check package inputs, including
the original saved `dev_fit.json`, and print aggregate JSON.

| Script | Output | What it computes |
|---|---|---|
| `Development_only/nhanes_value_transport_dev_gate.py` | `Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.1.json` | Fixed-choice gain with a matched affine predictor: 11.46% [4.57%, 18.35%]. Judged too wide. |
| `Development_only/nhanes_value_transport_affine_rank_interval.py` | `Development_only/NHANES_VALUE_TRANSPORT_AFFINE_RANK_v0.2.json` | Rank-agreement interval for the affine instrument |
| `Development_only/nhanes_value_transport_dev_gate_v02.py` | `Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.2.json` | Reproduces the frozen RBF gain of 15.77% (SE 1.25 pp) and estimates the conditional uncertainty of E2 rank agreement |

Run from the working copy’s package root. The positional argument `.` points to that package and the scripts
resolve their data directory as its parent’s `nhanes_data`.

```bash
python3 -I -B Development_only/nhanes_value_transport_dev_gate.py . > replay_affine_gain.json
python3 -I -B Development_only/nhanes_value_transport_affine_rank_interval.py . > replay_affine_rank.json
python3 -I -B Development_only/nhanes_value_transport_dev_gate_v02.py . > replay_rbf_gain.json
```

The planning record `NHANES_VALUE_TRANSPORT_E1_PLANNING_v0.1.md` describes the benchmark and interval rule.

---

## 13. NHANES 2013–14 evaluation (§4.4)

**Files.**
- Protocol: `NHANES_FA_ADJACENT_CYCLE_PROTOCOL_v0.1.md`.
- Runner: `nhanes_fa_adjacent_cycle.py`.
- Dry run: `NHANES_FA_ADJACENT_CYCLE_DRY_RUN_v0.1.json`.
- Opening records: `NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.{txt,tsr}` (protocol timestamp),
  `NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json` and `NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json`.
- Result: `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`, with its timestamp `NHANES_FA_ADJACENT_CYCLE_H_TIMESTAMP_v0.1.{txt,tsr}`.
- Check: `h_result_check.py`.

### 13.1 Computation (`evaluate`)

1. **Pinned inputs.** The runner checks six inputs by SHA-256: the development runner, the two frozen modules, the
   block file, `dev_fit.json` and the original development result.
2. **Fixed choices and scales.**
   - The choices are the five 2011–12 full-fit G1 picks, `dev_fit.json` `full_fit_picks`: LBXTSA, LBXEPA, LBXDTA,
     LBXEPA and LBXDTA.
   - The target scales are the 2011–12 FLOOR scales from the development result.
3. **Opening guard (`--cycle H` only).**
   - The runner matches the protocol and runner hashes and requires a recorded commit and timestamp receipt digest.
   - The runner checks the recorded timestamp against the authorisation and download start times. The saved-result
     checker also checks the full recorded chronology, including authorisation before downloads.
   - The attempt record is then written with exclusive create before either file is hashed.
   - The downloaded files must match the recorded hashes.
4. **Data.** Load and check the cycle code (`SDDSRVYR = 8`), then apply the development eligibility rule: 2,035
   participants, 30 PSUs and 15 strata.
5. **Fitting (`block_losses`).**
   - Folds use seed 20261104 and are shared by all blocks.
   - For each block and outer fold: take the G1 pick (used only to count refit disagreements); choose each model's RBF
     setting by `inner_scores`; fit the base model and all 9 augmented models on the training folds; and score
     squared and bounded loss on the test fold.
6. **E1 primary.**
   - The gain is `Σ w (L_base − L_choice) / Σ w L_base`, pooled over blocks and targets.
   - The design SE comes from Taylor linearisation, and the interval is `estimate ± t_{0.975,15}·SE`.
   - The class is `exceeded` when the lower limit is above the benchmark `0.11828095881172637`, which is 0.75 × 15.77%.
7. **Secondary outputs.**
   - Per-block gains and bounded-loss sensitivity.
   - E2: the within-block Spearman correlation between the 2011–12 scores and the 2013–14 realised gains. Its
     percentile range comes from 5,000 rescaled PSU bootstrap draws within strata (seed 2026111002).
   - E3: survey-ratio contrasts for adjacent-rank pairs and for leader-versus-alternative pairs.
   - The refit disagreement count.
8. **Development replay (`--cycle G`).** It asserts that the frozen development picks are reproduced, along with
   15.77% and its SE (relative tolerance 10⁻⁷), 1,725 eligible participants and df = 17.

### 13.2 Commands

**Check the saved evaluation.**

```bash
python3 -I -B ../checks/h_result_check.py NHANES_FA_ADJACENT_CYCLE_H_RESULT.json \
    NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json .
```

Inspect the printed `OK` and `MISMATCH` labels. The checker can print `MISMATCH` and still exit successfully.

**Replay the two cycles.** Use the matching inputs from §2.2 and retain the original pinned development result and
fit in each working copy. For H, prepare its own working copy with the saved attempt record set aside. The H runner
must create a new `NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json` there before it hashes either CDC input. Run the H
command with the recorded authorisation and use new output filenames.

```bash
python3 -I -B nhanes_fa_adjacent_cycle.py --cycle G --data-dir ../nhanes_data --out NEW_G.json
python3 -I -B nhanes_fa_adjacent_cycle.py --cycle H --data-dir ../nhanes_data --out NEW_H.json \
    --authorisation NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json
```

Compare the replayed numerical fields. The new H attempt record has the replay’s own timestamp, and the result
records the replay’s software versions.

**Numbers.** E1, the design figures, bounded loss, Table 4, E2, the E3 counts and margins, and the zero refit
disagreements all come from `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`. `paper_number_check_v0.1.py` recomputes each of
them.

---

## 14. Post hoc analyses (§4.5)

The five scripts read existing package inputs and create a new output JSON exclusively. They open no raw participant
file. Run them from the package root with `python3 -I -B` before the script and arguments in the table.
The first four take `--project` and `--out`. The E1 sensitivity script takes three positional file paths.
Use original saved inputs and a distinct, unused output path for each command.

| Script | Output | Computes |
|---|---|---|
| `method_enhancement_population_audit_v0.1.py --project . --out replay_population_audit.json` | `METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json` (the saved Markdown report is separate) | Exact population covariances of all G1-R and NOVA-D structures; frozen-rule winners at both fold-training sizes; the fixed-population limit of the floor (0.001098 versus saved 0.001451 at n = 3,280, in `g1r.summary_by_training_size["3280"]`). Imports `nova_d_run`, `nova_d_exact_ordering` and `g1r_run` structure code. |
| `method_enhancement_operative_summary_v0.2.py --project . --out replay_operative_summary.json` | `METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json` | Recovery grouped by whether the operative population winner was reordered. It is the source of `S6B_POSTHOC_RECOVERY_v0.1.csv`; for example, 0.003123 versus 0.000257 at n = 820. |
| `nhanes_shrinkage_invariance_check_v0.1.py --project . --out replay_shrinkage_check.json` | `NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json` | On the saved 2011–12 covariance, the five winners at the frozen weight, with no floor and with zero joint shrinkage; the top-two gaps. It is the source of `POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv`. |
| `g1r_evidence_timing_check_v0.1.py --project . --out replay_g1r_timing.json` | `G1R_EVIDENCE_TIMING_CHECK_v0.1.json` | Confirms the Objective A tables in `g1r_out/selftest.json` match the freeze hash and the bytes committed at `833c072`, before the run. Identifies the protocol section that prespecified the secondary contrasts. Recomputes the SE threshold. This check needs the git history of the research repository and does not run in a package without it. |
| `posthoc_e1_sensitivity_v0.1.py H_RESULT DEV_RESULT NEW.json` | `POSTHOC_E1_SENSITIVITY_v0.1.json` | Benchmark-fraction cutoffs: 1.047 with the development estimate fixed; 0.969 with both SEs propagated, `t₁₅`. Loss-excess limits: Bonferroni over the 40 leader-versus-alternative contrasts, one-sided 95%, clipped at 0. |

For the timing check, Git must resolve `833c072` from the package root passed as `--project`. A working copy nested
in a checkout containing that commit can use the command above directly. A standalone copy without the history
can use the saved timing record.

For the last row, use `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json` as `H_RESULT` and either
`NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json` or `nhanes_fa_out/FAS_G_development_v04_result.json` as
`DEV_RESULT`. Supply an unused path for `NEW.json`.

**Hash-only inputs.** The population audit hashes `METHOD_ENHANCEMENT_FROM_REFERENCE_LIBRARY_v0.1.md`,
`enhance_e1_e2.py`, `enhance_e3.py` and `enhance_e4.py`. The shrinkage check hashes `nhanes_shrinkage_invariance.py`.
Both check that these files exist and are unchanged, but do not otherwise use them. They are included so that the two
scripts run. These five files are first published in this package.

`CONSOLIDATED_PAPER_POSTHOC_INTEGRATION_v0.2.md` records how these analyses were separated from the frozen results.

**Where these five sit in manuscript version 1.18.** The shrinkage check is in §4.5. The E1 sensitivity results
(both benchmark cutoffs and the five loss-excess limits) are in §4.5, with their construction in S1 Appendix S1.5.
The operative summary (recovery by population-ordering status) and the population audit's fixed-population limit are
in S1 Appendix S1.5. The timing check supports the statement in §3.2 that the Objective A tables predate the run.

### 14.1 Checks added in response to review (manuscript versions 1.16 to 1.18)

Two scripts were written on 10 December 2026, after external review of the manuscript. Both are post hoc and
descriptive. They read saved aggregate files only, fit no model and use no random numbers. Each checks its inputs
against pinned SHA-256 values and writes one JSON file. They are new in package version 1.18.0; no frozen file was
changed to add them.

| Script | Output | Computes |
|---|---|---|
| `../checks/reviewer_validity_checks_v0.1.py NHANES_FA_ADJACENT_CYCLE_H_RESULT.json NEW.json` | `../checks/REVIEWER_VALIDITY_CHECKS_v0.1.json` | **Fixed choice versus the average candidate (§4.5; S1 Appendix S1.4).** The mean of a block's nine saved 2013–14 candidate gains is the expected gain of a uniformly random choice. The fixed-minus-average difference is one ninth of the sum of the block's eight saved fixed-choice-versus-alternative contrasts. Its conservative standard error is one ninth of the sum of their saved standard errors, an upper bound for the linearised estimator. Equal-block means: 18.37% against 7.04%, difference 11.33 points, conservative 95% interval 7.51 to 15.15 (`t`, 15 df). **Fixed-pair power bound (§2.3; S1 Appendix S1.3).** Checks the boundary-population algebra and recomputes the Neyman–Pearson power at a 2% gap and ν = 389 by two quadrature routes: 0.0741555. |
| `../checks/nhanes_simple_rule_and_residual_checks_v0.1.py . NEW.json` | `../checks/NHANES_SIMPLE_RULE_AND_RESIDUAL_CHECKS_v0.1.json` | Reads `nhanes_fa_stab_out/dev_fit.json` (the saved 2011–12 covariance of the 29 analytes and the G1 picks), `nhanes_fa_blocks_v0.4.json` and the 2013–14 result. **Simple selection rules (§4.5; S1 Appendix S1.4).** Six rules each pick one candidate per block from the 2011–12 covariance and are scored with the saved 2013–14 gains. The closest target-blind rule reaches 14.51%, 79% of G1's 18.37%; the difference is 3.86 points, conservative 95% interval 2.70 to 5.02, and arises in blocks 3 and 5 only. **Candidate residual dependence (§5; S1 Appendix S1.4).** Absolute residual correlations among a block's nine candidates after linear adjustment for the ten observed analytes: block medians 0.115 to 0.189, block maxima 0.575 to 0.640. The G1-R populations set these to zero. **Target roles (§4.2; S1 Appendix S1.4).** The 50 target positions cover 28 of the 29 analytes. |

`reproduce.py verify` runs both scripts with the output directed to a temporary directory, compares each new output
with the saved one and compares 15 printed figures with the new outputs. The saved output of the first script
records the absolute input path it was given; that field is ignored in the comparison.

These checks do not rerun any NHANES analysis. They cannot show how the rules would have ranked had they been
prespecified, and the intervals treat fitted predictions as fixed, are pointwise and are unadjusted for the
comparison of several rules.

---

## 15. Supporting Information tables and figure

| SI item | Content | Derived from |
|---|---|---|
| S1 Table | File identities, hashes, commits and freeze status | `MANIFEST.csv` carries the same identities |
| S2 Table | 2,880 rows: 360 conditions × 8 G1-R arms | `g1r_out/g1r_result.json` (copy at `CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S2_Table.csv`) |
| S3 Table | 2,402 rows: 1,201 sizes × 2 stability models | `nhanes_fa_prediction_v0.4.json` |
| S4 Table | 45 candidate gains and development ranks | `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json` `E2` with `dev_fit.json` scores |
| S5 Table | 80 signed contrasts | `NHANES_FA_ADJACENT_CYCLE_H_RESULT.json` `E3` (copy at `CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S5_Table.csv`) |
| S6 Table | Panel A frozen Objective A; panel B post hoc recovery | `S6A_FROZEN_OBJECTIVE_A_v0.1.csv` joined by training size to `S6B_POSTHOC_RECOVERY_v0.1.csv` |
| S7 Table | Shrinkage dependence of the NHANES choices | Byte copy of `POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv` |
| S8 Table | Secondary G1-R contrasts | Byte copy of `S8_PRESPECIFIED_SECONDARY_CONTRASTS_v0.1.csv` |
| S1 Fig | Stability histograms | `nhanes_fa_prediction_v0.4.json` histograms |

---

## 16. Known gaps

- **Archive inputs.** The 186-record development archive and its loader are not included, and the pipeline that
  built the archive from public sources is not public. They would be needed to rerun Paper IV, Gate 3A, N2 and the
  Paper III REML correction. Manuscript version 1.15 removed those results for that reason; the package keeps their
  saved aggregate records (§8, §9).
- **SI export scripts.** The scripts that exported S2–S5 Tables, joined S6 Table and drew S1 Fig are not in this
  package. Each item is a transcription of the source named in §15, and `paper_number_check_v0.1.py` recomputes the
  numbers the manuscript quotes from them.
- **Timing check.** `g1r_evidence_timing_check_v0.1.py` needs the research repository's git history (commit `833c072`).
- **Software versions.** These were recorded only for the 2013–14 evaluation and the post hoc E1 script. Reruns on
  other versions should reproduce the decisions. Floating-point-sensitive fields, such as bootstrap percentiles, may
  differ in the last digits.
- **Stability protocol.** Protocol v0.4 was uncommitted at execution. The manuscript and S1 Appendix document this.

---

## 17. Licences

- **Code.** Project-authored code (`*.py`) is under MIT (`LICENSE_MIT.txt`).
- **Records and results.** Protocols, reports, records and aggregate results are under CC BY 4.0
  (`LICENSE_CC_BY_4.0.txt`).
- **Timestamp receipts.** The two `.tsr` files keep their issuer's terms.
- **NHANES data.** CDC data are not redistributed.

See `LICENSE.md` and `MANIFEST.csv`.

---

## 18. Checks run when this package was built

The package was assembled on 19 November 2026 by `build_reproduction_package_v1_12.py`, which is kept with the
author's records.

**Sources.**
- Most files were read from public commit `ab90106221f906557fdc635f3005d5ecb29d515a`. Every file cited in S1 Table
  was checked against its S1 Table hash.
- `h_result_check.py` and the two SI tables came from the hash-checked manuscript v1.12 bundle.
- The five hash-only inputs came from the author's files. Each was checked against the full SHA-256 recorded by the
  script that hashes it.

**Checks** (run in the flat layout of that version, before `study_files/`, `checks/` and `docs/` existed).
1. `sha256sum -c SHA256SUMS.txt`: all files OK.
2. `python3 -I -B paper_number_check_v0.1.py .`: 49 checks, 0 mismatches.
3. `h_result_check.py` on the 2013–14 result: every chain, design, interval, block, E2 and E3 line OK.
4. A static check of 75 inputs, with no script executed: each was present with the expected hash. The inputs checked
   were:
   - the inputs recorded by the five post hoc outputs;
   - the six inputs pinned by the 2013–14 runner;
   - the files bound by the NOVA-D, G1-R and NHANES v0.4 freezes;
   - the stability runner's pins;
   - the G1-R binding of `integrity.json` to the decompressed replicate log.

**Replay review.** The Level B and C commands were documented from the source at package build. For v1.12.2 they
were checked against the command-line parsers, output paths and required inputs. No study or re-analysis command
was executed for this documentation revision.

Package v1.14.0 added `reproduce.py` and executed the replays it runs; see the README's "Verification record".

Package v1.18.0 added the two review check scripts and their saved outputs (§14.1), extended `reproduce.py verify`
to run them, and relabelled the archive checks as legacy. No protocol, frozen script, record or saved result that
was in package v1.14.0 has changed; `MANIFEST.csv` carries the same hashes for all of them.

Package v1.19.0 goes with manuscript version 1.19. It changes `README.md`, this guide, `CITATION.cff` and the hash
lists, and adds one Level A figure to `reproduce.py verify`: in 2011–12, G1's five fold picks are identical in each
of the five blocks (from `per_block[*].inference.picks` of the saved development result). Together with the 0
disagreements among 50 within-block refit pairs recorded for 2013–14, this is the evidence for the manuscript's
statement that G1's pick did not vary across refits within either cycle. The saved 2013–14 record holds counts only;
it does not show which candidates the 2013–14 refits selected.

Package v1.19.2 reorganises the repository into `study_files/`, `checks/` and `docs/`. Every file kept its bytes;
only its location changed, and `study_files/` keeps the relative paths the scripts expect. `reproduce.py`, this
guide, `README.md`, `LICENSE.md`, `CITATION.cff` and the hash lists were updated for the new locations, and two
files were added: `study_files/README.md`, an index of the study files, and `docs/CHANGELOG.md`.

Package v1.19.1 adds `.gitattributes` (`* -text`), so that Git never converts line endings. A checkout with
`core.autocrlf=true` previously changed 106 of the 116 hashed files. No script, record or saved result changed.
