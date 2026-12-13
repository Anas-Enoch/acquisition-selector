# TORUS-BM3 — structural measurement benchmark (item 5; specification, frozen before any run)

Written 2 December 2026, on the owner's decision "structural". Nothing of BM3 has been run. Inputs already known when
this was written: the census records (panels, dimensions, floors), the item-3 ODE-level results and the BM2-B results.
Scope: structural identifiability only. No claim about cost, feasibility or practical identifiability.

## Question
Do the measurements TORUS selects break the scaling symmetries they target?
1. exactly, in the reaction-wise algebra (A1);
2. exactly, in the full ODE-level scaling algebra of the observed system (A2);
3. as judged by an independent identifiability tool, StructuralIdentifiability.jl (B).

## Objects
- **Targeted symmetries.** The parameter-acting directions of 𝔤 (dimension d_π). A panel aims to lower d_π to the
  floor of its pool: the residual parameter-acting dimension after every candidate of the pool.
- **Panels.** The census's myopic greedy panels (`greedy_set`), unchanged: `param_selection_conc` (concentration pool)
  and `param_selection_conc_flux` (concentrations and fluxes), in both regimes, wherever the census reports one
  (models with d_π above the floor). Source: `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` (SHA-256 7a3cfdfc…).
- **Exact constraints.** An absolute concentration of x_i imposes w_{x_i} = 0. An absolute flux of reaction r imposes
  c_r(w) = 0, where c_r is the weight of v_r. Rows are built exactly by `exact_census.exact_system` (FLINT, rationals).
  For a set S: residual d_π(S) = rank[L_S K; P K] − rank[L_S K], with K an exact basis of 𝔤 and P the parameter rows.

## Part A (exact, all 626 analysed models; cloud)
- **A1.** For every panel: exact d_π(panel) equals the exact floor of its pool.
  **Pass: all panels.** A failure is an engine error, reported before anything else.
- **A2.** For every rational model (item 3), the scaling algebra of the observed system is computed by the Hubert–Labahn
  method, independently of the weight calculus: 𝔤_ODE (item-3 constraints, FLINT) intersected with w_{x_i} = 0 for
  each panel concentration and, for each panel flux, the conditions that v_r is weighted-homogeneous of degree 0
  (its lowest-terms numerator and denominator homogeneous, with equal degree). Its parameter-acting dimension is
  compared with the A1 residual.
  **Pass: equal in every model with 𝔤_T = 𝔤_ODE established by item 3.** In the 4 gap models (BIOMD 320, 321, 463, 863)
  no prediction is made; the result is reported (does the panel also break the missed directions?). Models where item
  3 did not compute tier 1 are covered by its certificate (𝔤_T = 𝔤_ODE) or reported as unresolved (BIOMD 239).
  Non-rational models are outside A2.

## Part B (StructuralIdentifiability.jl; run by the owner on his Mac)
- **Cohort (metadata only).** Rational (item 3) with rational coefficients (no logarithm, exponential or other
  transcendental constant, which StructuralIdentifiability.jl rejects), no explicit time dependence, ≤ 8 dynamic
  species, ≤ 20 unknown parameters (global, local, boundary; the BM2-B size limits, now over the whole curated range),
  and a dynamic concentration panel that is non-empty and smaller than the set of all species (otherwise S_panel is
  S_rel or S_abs). Dynamic regime only. This gives 150 models (153 meet the size and panel conditions; BIOMD 12, 615
  and 900 have non-rational constants), 450 runs.
- **Translation.** The declared ODE dx_i/dt = Σ_r N_ir v_r / V_i, with exact literals, exact stoichiometry and exact
  compartment sizes (item-3 construction), exponent parameters fixed as in the engine. All initial conditions unknown.
- **Scenarios.** S_rel: y_i = c_i x_i for every species. S_panel: y_i = x_i for panel species, y_j = c_j x_j for the
  others. S_abs: y_i = x_i for every species. c_i are unknown output scales.
- **TORUS predictions (written before any SI.jl run).** Non-identifiable: every parameter with a non-zero weight in
  the residual algebra of the scenario (S_rel: 𝔤; S_panel: 𝔤_panel; S_abs: 𝔤 after all concentrations), and c_j for
  every relatively measured species moved by it. For the gap models, the parameters moved by the A2 residual are added
  as negative-control predictions.
- **Targeted parameters T.** Parameters moved by 𝔤 but not by 𝔤_panel.
- **Runs.** StructuralIdentifiability.jl v0.5.34 (as BM2-B), `assess_identifiability` with defaults, one Julia process
  per run, 300 s wall-clock limit (`run_bm3.py`, 2 runs at a time by default). Timeouts and errors are reported, not
  retried. BM2-B's completed runs took at most 37 s.

Endpoints and pass criteria:
- **B1 (soundness gate).** No contradiction in any completed run: a predicted non-identifiable parameter that SI.jl
  calls locally or globally identifiable. **Pass: zero.** Any contradiction is investigated before anything else.
- **B2 (breaking; primary).** In every model where S_panel and S_abs both completed, the set of model parameters that
  SI.jl calls identifiable is the same under S_panel as under S_abs. **Pass: equality in every such model.** Each
  exception is reported with its parameters. Descriptive companions: the share of T that SI.jl calls identifiable
  under S_panel, and under S_rel (expected 0 by B1).
- **B3 (negative control).** Every parameter moved by a symmetry that survives the panel (𝔤_panel, and the A2 residual
  in gap models) is non-identifiable under S_panel. **Pass: no exception.** (For 𝔤_panel this is part of B1; the A2
  part is separate.)

## Order and freezing
0. Before freezing, the code was tested on 8 models (BIOMD 3, 13, 15, 27, 320, 321, 463, 863) for Part A and on the
   generated files with a stand-in `julia` for Part B. Those Part A outputs were seen; no criterion was changed after.
1. This file and the scripts are hashed (`BM3_FREEZE.sha256`) before Part A runs.
2. Part A runs; the Julia files, `predictions.json` and the runner for Part B are generated from its output and hashed
   (`BM3_FREEZE_B.sha256`) before any SI.jl run.
3. Results are reported whichever way they come out. Any change after a run is an amendment with reason and hash.
