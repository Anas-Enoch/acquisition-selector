# TORUS-BM3 Part A on the reduced pool — post hoc recomputation: protocol

Written 11 December 2026, before the script exists and before any reduced-pool BM3 quantity has been computed.
Frozen (hashed and saved to the owner's repository) before the run.

## Status

A **post hoc amendment** to BM3 under CA-1 v1.0, section 3 ("Recompute A1 and A2 for the reduced pool as a post hoc
amendment to BM3, reported beside the frozen result, not in place of it. Part B is untouched."). It is post hoc
because the reduced pool was defined by CA-1, after BM3's results were known. The frozen BM3 specification, code,
outputs and result are not changed, and its verdicts stand as reported. Part B (StructuralIdentifiability.jl) is not
rerun, and nothing here says anything about identifiability as judged by SI.jl for the reduced panels.

## Frozen BM3 files (read only; hashes checked before and after the run)

| File (`lie/bm3/`) | SHA-256 |
|---|---|
| `BM3_SPEC_v1.0.md` | `57b7f8e659063dde38985420e6849274740990a7921658f7de0259b971bb6204` |
| `bm3.py` | `76129efb668292ba1acc49154c28cce178fcbdd18343b977d8fe2ca133ee7c46` |
| `bm3_A.jsonl` | `14f01c865b7e262124223f54f6e81af5fee02ead714671ce897c22226b43ddea` |
| `bm3_A_summary.txt` | `c777a5cdb697c70c0487e8be5ba1b0c9924918c6f5f2b0fde8be0bc46ee9c75a` |
| `BM3_RESULT_v1.0.md` | `29109bacf6278d09af4dcf07ec3da01cb6cafecaed81acff9eb432c584f5cfcf` |
| `BM3_FREEZE.sha256`, `BM3_FREEZE_B.sha256` | `35098ee4…`, `59b54726…` |

Modules used through `bm3.py`, as listed in `BM3_FREEZE.sha256`: engine v4.4 (`21131e7b…`), `exact_census.py`
(`857983e2…`), item-3 `ode_scaling.py` (`94003284…`) and `ode_scaling_results.jsonl` (`32af2c28…`).

## Inputs

- v4.5 records `lie/runs/ebi_user_full_v45/torus_results.jsonl` (`502374c2…`), the 625 completed models:
  `steady.param_selection_conc_flux_excl_blocked` (reduced panel), `blocked_reactions` (verified by R3),
  `steady.param_dim_after_all_conc_and_flux_excl_blocked` (engine reduced floor), `sha256` of the SBML file.
- SBML files: each file's SHA-256 must equal the record's `sha256`; otherwise the model is reported as not evaluated.

## Scope

Steady regime, concentration-plus-flux pool only. CA-1 changes the flux candidates of the steady regime and nothing
else, so the dynamic panels and the steady concentration-only panels of BM3 are unchanged and are not recomputed.

## Cohort (read from the records before this protocol was written; no BM3 quantity computed)

- 625 completed v4.5 records; 620 carry a reduced panel; 621 carry a formal panel, and each formal panel equals the
  one BM3 used.
- 475 reduced panels equal the formal panel as sets; 145 differ, all in models with at least one blocked reaction.
- BIOMD 915 has a formal panel and no reduced panel.
- BIOMD 579 is excluded: analysis timeout under v4.5, no reduced panel (Option 1, Addendum A1).

Where a reduced panel equals the formal panel and contains no blocked flux, A1r follows from BM3's A1: the panel's
residual equals the formal floor, the reduced pool is a subset of the formal pool containing the panel, so the reduced
floor lies between the formal floor and the panel's residual. The new test is in the 145 differing panels.

## Method

For each model, the steady concentration-plus-flux branch of `bm3.run_model`, re-implemented in the new script because
`run_model` has no reduced-pool option. The frozen `bm3.py` is imported by path after its hash is checked, and its
functions `mods`, `basis_K`, `residual`, `moved`, `comp_subs_of` and `flux_rows` are used unchanged. The only
differences from `run_model` are:

1. the panel is `steady.param_selection_conc_flux_excl_blocked.greedy_set`;
2. the pool of the floor is every concentration plus the fluxes of the reactions not in `blocked_reactions`;
3. the engine floor compared is `steady.param_dim_after_all_conc_and_flux_excl_blocked`;
4. two flags are recorded: whether the panel contains a blocked flux, and whether it equals the formal panel as a set.

## Endpoints (post hoc; pass criteria mirror BM3 v1.0, Part A)

- **A1r.** For every reduced panel, the exact d_π(panel) equals the exact floor of the reduced pool.
  **Pass: all 620 panels.** A failure is reported before anything else.
  Descriptive companion, as in BM3: exact reduced floor = engine reduced floor.
- **Precondition.** No reduced panel contains a blocked flux. Any that does is listed.
- **A2r.** For every rational model (item 3) with tier 1 computed: the ODE-level scaling algebra of the observed system
  (item-3 steady constraints, w_x = 0 for each panel concentration, weighted homogeneity of degree 0 for each panel
  flux, as `bm3.run_model`), its parameter-acting dimension compared with the A1r residual.
  **Pass: equal in every model with 𝔤_T = 𝔤_ODE established by item 3.** In the gap models no prediction is made; the
  result is reported. Models covered by the item-3 certificate, unresolved models and non-rational models are
  classified as in BM3.
- **BIOMD 915** (formal panel, no reduced panel): exact d_π and exact reduced floor reported, descriptive.

## Reporting beside the frozen result

The frozen BM3 steady concentration-plus-flux results are read from `bm3_A.jsonl` and restricted to the 625 completed
v4.5 models (621 panels: the 620, plus BIOMD 915). They are reported beside the reduced results, with the paired
comparison on the 620 models that have both. The frozen BM3 verdicts are quoted unchanged.

## Execution

1. This protocol is saved to the owner's repository and hashed before the script is written.
2. **Test before the freeze:** the script runs on BIOMD 3, 4 and 5 (no blocked reaction, reduced panel equal to the
   formal panel, item-3 tier 1 computed). Their reduced-pool records must equal the frozen `bm3_A.jsonl` entries for
   `steady|param_selection_conc_flux` in every shared field (panel, d_π, d_π(panel), floor, A1 outcome, moved
   parameters, A2 status and values). A difference is a code error, fixed before the freeze. No other model is run
   before the freeze.
3. The script's hash is written into a freeze file beside this protocol before the run.
4. Run: the 621 models (620 with a reduced panel, and BIOMD 915), each in its own process with BM3's limits (900 s,
   3 GiB), 2 at a time, on a cloud machine whose SBML copies are hash-checked against the records.
   Environment: Python 3.13.18, SymPy 1.14.0, libSBML 5.21.2, python-flint 0.9.0. A model that errors or times out is
   reported and not retried with changed code.
5. Outputs: one line per model, a summary, a result note and a hash list. No output is edited after the run.
   Failures are diagnosed after the comparison is complete; the diagnosis does not change the outcome.
