# Symmetry-breaking measurement selection for pathway models (scaling-torus selector)

Status: derived and verified on 2026-10-11 with exact rational arithmetic (sympy) on four pathway motifs. Novelty is unverified; see Prior art.

## Why Lie theory does not improve the statistical G1 selector

Conditioning a Gaussian on X_j and then on X_k gives the same result as conditioning on both in either order: Schur-complement updates commute. The static acquisition problem is therefore a set function with no non-commutative structure, so Baker–Campbell–Hausdorff and other Lie-algebraic tools have nothing to act on.

Its symmetries also leave G1 unchanged:
- orthogonal transformations of the targets (O(p));
- invertible linear changes of the observed panel (GL(q));
- per-feature affine recalibration.

These explain why G1 is invariant. They do not create new value.

## Where Lie theory does act: structural identifiability of pathway dynamics

**Model.** A mass-action network: dx/dt = N diag(k) x^Y, with species x, rate constants k, stoichiometric matrix N and reactant complexes y_r.

**Scaling group.** Consider the one-parameter group x_i ↦ e^{t a_i} x_i, k_r ↦ e^{t b_r} k_r, time ↦ e^{t g}·time. It is a symmetry if and only if:
- **dynamic data:** a_i − g = b_r + y_r·a for every (i, r) with N_ir ≠ 0, with g = 0 when time units are known;
- **steady-state data:** b_r + y_r·a = s_i for every (i, r) with N_ir ≠ 0, with s_i free (each steady-state equation equals 0, so it may rescale).

The solutions form 𝔤, the Lie algebra of the maximal scaling torus. It is abelian, and its weights live in the lattice of the reactant complexes.

**Measurements.** Each measurement is a monomial y = c·x^μ, possibly multiplied by a rate constant k_r in the case of a flux.
- **Known scale c** (absolute quantification, a ratio of comparably calibrated signals, or a tracer flux): the output is invariant only if the functional v_μ(w) = μ·a(w) (+ b_r(w) for a flux) vanishes. This gives one linear functional on 𝔤.
- **Unknown scale c** (relative, untargeted intensity): c absorbs the scaling, so there is no constraint.

## Theorem A — symmetry breaking is a linear matroid; greedy is exactly optimal

After measuring a set S, the residual symmetry algebra is 𝔤_S = {w ∈ 𝔤 : v_μ(w) = 0 for all μ ∈ S}, and

dim 𝔤_S = dim 𝔤 − rank{v_μ : μ ∈ S}.

The rank function is that of the linear matroid represented by the vectors {v_μ} in 𝔤*. Consequences:
1. Greedy, which adds any measurement that raises the rank, attains max_{|S| ≤ B} rank(S) = min(B, rank(all)) for **every** budget B.
2. The minimum number of measurements that breaks all scaling symmetries reachable by the candidate pool is rank(all).
3. Relative intensities contribute nothing. Hence:

**Corollary A′ (structural limit of untargeted metabolomics).** Relative-intensity data cannot break any scaling symmetry, however many metabolites are measured.

For steady-state data, even absolute quantification of every species leaves the joint flux-scale symmetry; one measured flux removes it. Verified on the branch pathway: all four concentrations leave parameter-acting dimension 1, and one flux brings it to 0.

**Proof.**
1. 𝔤_S is the annihilator in 𝔤 of span{v_μ : μ ∈ S}, so its dimension is dim 𝔤 minus the rank of that span.
2. Rank functions of vector configurations are matroid rank functions.
3. In a matroid every maximal independent subset of a set has the same size, and greedy builds an independent set until it is maximal or the budget is reached. □

## Proposition B — the parameter-only objective is not submodular

Let K = {w ∈ 𝔤 : b(w) = 0} be the symmetries that act on states only. Then

dim b(𝔤_S) = dim b(𝔤) − [rank(S) − rank_K(S)],

where rank_K is the rank of the functionals restricted to K. This objective admits synergy, and greedy can stall.

**Exact criterion.** All parameter symmetries are broken if and only if K^⊥ ⊆ span{v_μ : μ ∈ S}.

**Realised example (calibration transfer).**
- Module 1 is X1 → X3; module 2 is 0 → X2 → 0.
- The absolute measurement [X1] alone leaves the parameter symmetry intact, and so does the ratio [X2]/[X1] alone.
- Together they break it. Verified: 1, 1 → 0.

Biologically, a ratio to an absolutely quantified internal reference transfers calibration across modules. This is the structural analogue of the XOR synergy in the statistical setting.

## Verification (`verify_torus.py`)

Greedy matched brute force at every budget for all four motifs:
- Michaelis–Menten (dynamic): dim 𝔤 = 1;
- branch pathway with a bimolecular step (dynamic): dim 𝔤 = 1;
- branch pathway (steady state): dim 𝔤 = 5;
- calibration-transfer network.

The flux and calibration-transfer statements are verified exactly.

## Scope

- Covers scaling (torus) symmetries only. Translation, linear-combination and other non-abelian Lie symmetries need the full generator computation, as in Massonis & Villaverde.
- Structural identifiability is necessary for practical identifiability but not sufficient.
- Requires a mechanistic network with stoichiometry. `biomodels_torus.py` extends it from mass-action to general SBML rate laws (Michaelis–Menten, Hill, rational, transcendental) through homogeneity, i.e. dimensional analysis. It computes the reaction-wise algebra, which is a subalgebra of the ODE's scaling symmetries when contributions cancel across reactions. It does not apply to the static cross-sectional benchmark archive, except through Corollary A′.

## Prior art (quick search; full check needed)

- Massonis & Villaverde (2020), "Finding and breaking Lie symmetries: implications for structural identifiability and observability in biological modelling", *Symmetry*: finding symmetries and breaking them by adding measurements.
- Castro & de Boer (2020), scaling-based identifiability testing (PLoS Comput Biol), and the 2021 follow-up debate on the limits of simple scaling methods.

What may be new here, pending a check: the linear-matroid formulation with greedy-exactness, measurement-type awareness (absolute vs relative, ratios, fluxes), Corollary A′, and the non-submodular parameter objective with its exact containment criterion.

## BioModels test (TORUS-BM1, 2026-10-11/12; exploratory, not preregistered)

Code `biomodels_torus.py` v4.2 (SHA-256 8032cd1b…); spec and amendment log in `TORUS_SPEC.md`; full write-up in
`TORUS_BM1_RESULTS.md` (project copy: `claude/torus_bm1_results.md`). SBML comes from the sys-bio/temp-biomodels
mirror of curated BioModels. Of BIOMD 1–100, 72 were analysed; of all 1021 mirror models, 605.

**EBI replication.** The user reran 1–100 with v4.1 on EBI files, which differ byte-wise from the mirror in all 100.
Results were identical in 99/100 models. The exception (BIOMD42) exposed a rank-tolerance bug in which the
parameter floor and selection depended on round-off. v4.2 fixes it and leaves 𝔤 unchanged everywhere; 54 of 605
models change. With v4.2 the user's EBI run is identical to the mirror run in 100/100 models (BIOMD 1–100); the models that changed between versions were exactly the three predicted (42, 63, 91). BIOMD 101+ has been run on the mirror only.

**Validity (v4.1 checks; they carry over because 𝔤 is unchanged).**
- BIOMD 1–100: the numeric Lie algebra equals the symbolic one in 72/72 models in both regimes; the trajectory
  identity holds in 71/71; the parse check passes.
- One negative control is weak: BIOMD72.
- All 605 models: 7 have additional exact ODE-level symmetries from cancellation across reactions, so counts
  there are lower bounds. 3 sensitive models exceed the 1e-5 trajectory threshold. 7 trajectory checks are vacuous.

**Findings (v4.2; 1–100, then all 605).**
- **Corollary A′.** Relative-only time courses leave a parameter-acting scaling symmetry in 71/72 and 562/605.
- **Time-course data.** A median of 1 (1–100) or 2 (all) absolute concentrations breaks every symmetry that
  concentrations can break. Fluxes add nothing (0/605, as the theory predicts).
  - A parameter symmetry survives all concentrations and fluxes in 37/72 and 267/605.
  - About half of these involve boundary inputs. Post hoc, absolute quantification of the inputs resolves 17/37 and 92/267.
- **Steady-state data.** All concentrations still leave a parameter symmetry in 72/72 and 590/605. Fluxes reduce it
  in 72/72 and 582/605. Everything measured still leaves one in 37/72 and 267/605.
- **Proposition B.**
  - Synergy pairs exist: 20/62 and 102/495 steady-state models.
  - Myopic parameter-greedy stalls: 22/71 and 120/584.
  - Greedy misses the brute-force minimum in only 3 steady-state cases, each by one measurement, and in no dynamic case.
- **Theorem A.** Greedy equals brute force in every check.
- **Predictions.** One recorded prediction was wrong: under 30% of models keeping a symmetry after all
  concentrations. The observed share was 51%.

**Additional prior art found:** Anguelova et al. 2012 and Joubert, Stigter & Molenaar 2018 (minimal output sets for
identifiability; no matroid or optimality guarantee), and Merkt, Timmer & Kaschek 2015 (higher-order Lie symmetries).

## TORUS-BM2-A (2026-10-12; exploratory)

**Full EBI run (v4.2).** 697 models; identical substantive results in 372/372 models analysed on both sources.

**Adjudication of the 12 numeric-dimension exceptions in 60-digit arithmetic** (`bm2/BM2A_REPORT.md`):
- **4 certified exact ODE-level symmetries** missed by the reaction-wise algebra (BIOMD 320, 321, 463, 863). The
  mechanism is cancellation across reactions; examples are dose × bioavailability, and a clearance fraction that
  drops out of the ODE.
- **5 near-symmetries** (217, 293, 426, 608 steady state, 1022), violated at 1e-20 to 1e-8 relative.
- **2 numerical artifacts of the check** (246, 385); 𝔤 is certified exact in both.
- **1 unresolved** (1042).

**Two corrections to the framing:**
1. 𝔤_rxn is sound: no false symmetry was found. It is complete only up to cross-reaction cancellation; the
   summed-term algebra 𝔤_sum closes the gap in the 4 certified cases.
2. Double-precision finite tests cannot separate exact symmetries from near-symmetries. Exactness claims need
   high-precision or exact verification.

## TORUS-BM2-B (independent identifiability check; 2026-10-13)

The specification was frozen before any run (`bm2/BM2B_SPEC.md`, amendments 1–2).

**StructuralIdentifiability.jl (v0.5.34, user's Mac).** 37 of 42 runs completed, on 19 models.
- **Soundness gate passed.** SI.jl classified all 212 TORUS-predicted model-parameter instances and all 75 initial
  conditions as non-identifiable, with 0 contradictions.
- **Completeness.** TORUS predicts 212 of SI.jl's 234 non-identifiable model-parameter instances (90.6%). Of the 22 misses:
  - 4 are the BM2-A-certified exact symmetries outside the reaction-wise algebra (BIOMD321);
  - 18 are non-scaling (Km's, v0, and F_G in BIOMD321, all with absolute data).
- **H3 (BIOMD321).** All four pre-stated expectations were met. BIOMD863 is inconclusive (timeouts).
- **Negative direction.** In 8 runs both methods find no parameter non-identifiability.

**StrikePy.** Too slow: 1 of 12 runs completed.

**EBI source audit.** 1005/1005 parseable overlapping models are semantically identical to the mirror copies in every
analysed field, so the earlier mirror results stand for the EBI content. 112 EBI files lack a provenance record.
