# TORUS-BM2-B — independent structural-identifiability check (specification, frozen before any run)

Written 2026-10-12, before any StrikePy run on a BioModels model. The only run made so far is StrikePy's own bundled
example (Karin 2016 model 1C), used to confirm the installation; it reproduced the published result. This is an
exploratory validation, not a preregistered confirmatory study.

## Question
Does an independent, established method agree that the parameters and initial conditions TORUS places in a scaling
orbit are structurally non-identifiable? The direction tested is soundness, not completeness.

## Independent tool
- StrikePy: the Python implementation of STRIKE-GOLDD's FISPO algorithm (Villaverde group).
  - Repository github.com/afvillaverde/StrikePy, commit 26386200d116077158d37f5ade7bea1c219d8692.
  - Runs under Python 3.11 with sympy 1.14 and symbtools 0.4.1.
- FISPO builds the generalised observability–identifiability matrix from Lie derivatives of the outputs and tests
  generic rank, then classifies each parameter and initial condition. It shares no code or method with TORUS.
- Options (identical for every run):
  - `checkObser = 1`;
  - `maxLietime = 60` s per Lie derivative;
  - `nnzDerU = [inf]`, `nnzDerW = [inf]`, no inputs;
  - `prev_ident_pars = []`;
  - 600 s wall time per run.

## Model translation (fixed)
- **Source.** TORUS engine v4.3 (SHA-256 f50f5049…) parses the SBML; the BIOMD files are the mirror copies
  (`cache_all`). Their analysed content matched the EBI files in every model analysed on both sources.
- **States.** The TORUS dynamic species.
- **Unknown parameters.** Every non-compartment symbol in the rate laws: global parameters, local parameters and
  boundary species. Compartment sizes are substituted as known numbers, and exponent parameters are fixed at their
  model values, as in TORUS.
- **ODE.** dx_i/dt = Σ_r N_ir v_r / V_i, with V_i = 1 for amount species. All initial conditions are unknown.
- **Scenario S_rel.** Relative data: y_i = c_i·x_i for every dynamic species, with unknown output scales c_i.
- **Scenario S_abs.** Absolute data: y_i = x_i for every dynamic species.

## TORUS predictions (computed from the engine's 𝔤, dynamic regime, before running StrikePy)
- **S_rel** (the residual algebra is all of 𝔤):
  - predicted non-identifiable: every parameter with a non-zero weight in some direction of 𝔤, and c_i whenever x_i has a non-zero weight;
  - predicted non-observable: every x_i with a non-zero weight.
- **S_abs** (residual algebra 𝔤_S after all absolute-concentration functionals): every parameter with a non-zero weight in 𝔤_S is predicted non-identifiable.
- **Support tolerance.** |entry| > 1e-9 × max |entry| of the basis.

## Cohort (fixed from metadata only; no StrikePy output was seen)
- **Stratum A.** Every TORUS-analysed model in BIOMD 1–100 without explicit time dependence, with ≤ 8 dynamic
  species and ≤ 20 unknown parameters (global, local and boundary). 22 models: 3, 4, 5, 12, 27, 29, 31, 36, 39, 43,
  44, 45, 54, 60, 68, 72, 76, 79, 84, 92, 98, 99.
- **Stratum B.** The BM2-A exception models that meet the same size limits. 4 models:
  - 321 and 863 (certified exact symmetries missed by TORUS);
  - 385 (numeric-check artifact, with 𝔤 certified);
  - 1022 (near-symmetry).

That is 26 models × 2 scenarios = 52 runs.

## Criteria
- **H1, soundness (gate).** Among completed runs, zero contradictions. A contradiction is a TORUS-predicted
  non-identifiable parameter or non-observable state that StrikePy classifies as identifiable or observable.
  - An "identifiable" verdict from StrikePy is final even when the run is incomplete, so partial runs count for H1.
  - Any contradiction triggers investigation. Neither tool's output is altered.
- **H2, completeness (descriptive).** Per scenario, the share of StrikePy-non-identifiable parameters that TORUS
  predicts. Extra StrikePy findings are expected from non-scaling symmetries and from scaling symmetries outside
  𝔤_rxn, and are reported.
- **H3, stratum B (descriptive, with stated expectations).**
  - 321 and 863: the parameters in the certified missed directions should be non-identifiable under S_rel, even
    though TORUS's 𝔤_rxn does not predict them.
  - 1022: TORUS 𝔤_rxn = 0 and the extra numeric direction is only a near-symmetry, so its parameters should be
    identifiable under S_rel unless some other non-identifiability is present.
  - 385: TORUS's certified 𝔤 should be confirmed (H1).
- **Inconclusive runs** (timeout, error, or "more Lie derivatives needed") are reported. Only their final
  "identifiable" verdicts count toward H1.

## Amendment 1 (2026-10-12; operational, decided before any comparison result existed)
StrikePy timed out at 600 s on both BIOMD0000000003 runs (3 states, 13 parameters). At that rate most of the 52
runs would be inconclusive, so the runs were stopped after BIOMD0000000003. No StrikePy verdict had been produced.
- **Rational models** (21 of the 26; 42 runs) go to StructuralIdentifiability.jl, run by the user on macOS. This
  is the tool originally recommended for BM2-B. It uses differential algebra with a probabilistic guarantee, and its
  verdicts are `:globally`, `:locally` or `:nonidentifiable` for every parameter and initial condition.
  - Files: `bm2b_sijl/*.jl`, `run_bm2b.jl`, `manifest.txt`, `predictions.json`, produced by `bm2b_sijl.py generate`.
  - The model translation and the TORUS predictions are the same as in the original specification. Rational
    coefficients are written as exact fractions (`p//q`).
- **Non-rational models** (BIOMD 36, 54, 68, 385, 1022) stay with StrikePy here, which accepts non-rational right-hand
  sides, with the same options and 600 s limit.
- **Criteria H1–H3 are unchanged.** H3 for 385 and 1022 therefore relies on StrikePy, and for 321 and 863 on SI.jl.

## Amendment 2 (2026-10-13; operational, plus H3 expectations written before the H3 runs)
The user's first SI.jl batch (v0.5.34, Julia 1.13) recorded 25 completed runs and 2 errors before Julia was killed.
- The errors are both BIOMD12 runs: the translation leaves a constant `log(...)`, which SI.jl rejects; this is a
  generator limitation.
- Julia was killed after about 20 minutes of specialisation points on BIOMD76_S_abs, consistent with resource
  exhaustion.

Operational change: `bm2b_sijl/run_bm2b_resume.py` skips recorded runs, runs each remaining file in its own Julia
process with a 900 s limit, and records failures instead of stopping. The run order is 321 and 863 first, then the
rest, with BIOMD76_S_abs last. Model files, predictions and criteria are unchanged.

### H3 expectations for the certified missed directions (BM2-A), stated before the runs
These parameters are not in TORUS's frozen predictions; they are expected to be non-identifiable because of the
exact symmetries certified in BM2-A.
- **BIOMD321.**
  - S_rel: p_f_AADC (a pure-parameter direction), p_F_G (with state A_dopa) and p_f_COMT (with states A_dopa and C_dopa).
  - S_abs: p_f_AADC only. The other two directions move states, so absolute measurement breaks them.
- **BIOMD863.** The certified direction is {alpha: −2, U: +1}, where U is a state.
  - S_rel: x_U and c_U are expected to be non-identifiable.
  - S_abs: no expectation, because the direction moves a measured state.
