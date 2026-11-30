# TORUS exact census v0.1 — result (2026-11-30)

## Protocol
- Spec `EXACT_CENSUS_SPEC_v0.1.md` (sha256 `799148f6…`) and script `exact_census.py` (`857983e2…`) were frozen in
  `FREEZE_2026-11-30.txt` (`891c88da…`) at 00:50:16 UTC, before any run.
- Inputs: engine v4.3 `f50f5049…`, results `2069cf2e…`.
- Test stage at 00:51 on BIOMD 27, 182 and 574 (largest: 576 reactions). All ran and returned complete records
  (0.09 s, 0.2 s and 2.6 s).
- Full run:
  - A first background attempt stopped after 113 models, because background processes do not outlive a shell call
    on this computer.
  - It was resumed with `--resume` and the same frozen code (515 further models). No record was replaced.
  - Totals: 628 records, 628 ok, 0 errors and 0 timeouts. Median 0.09 s per model, maximum 11.7 s, total 118 s.

## Result
- **Declared interpretation:** every decimal is read as the exact rational its text denotes. For all 628 models and
  both regimes, the six integers per regime equal the v4.3 values, with 0 disagreements in 7,536 comparisons.
- **Engine interpretation, kept exact:** the same result, with 0 disagreements. The SVD rank tolerance changed no
  reported integer.
- **Structural checks:** the constraint count equals the v4.3 count in 628 of 628 models in both regimes. The SBML
  file hashes equal the v4.3 record in 628 of 628 models.
- **Numerical margin of v4.3:** the smallest kept singular value ratio is at least 4.5e-4 (dynamic) and 5.2e-4
  (steady state), and the largest dropped one is at most 2.2e-15 and 3.4e-15. About eleven orders of magnitude
  separate kept from dropped singular values.

## Interpretation details
- **Literals:** 4,566 decimal literals were rewritten as exact rationals. One was kept: Avogadro's number in BIOMD 889
  (`6.023e23`), because its numerator exceeds 64 bits. It is a multiplicative coefficient in three rate laws, outside
  any exponent or function argument, so its weight is zero whatever its value.
- **Decimal exponents:** 21 models contain decimal exponents in the engine reading, where `nsimplify` converts them.
  The declared reading contains none.
- **Fixed exponent parameters (419):**
  - 410 were read from the XML and equal the engine value.
  - 7 are set by an initial assignment that copies another parameter. That parameter's declared value equals the
    engine value (post-hoc check).
  - 2 are the species FBP; see the finding below.
- **Matrices differing entry by entry (12 models):** the declared and engine readings give constraint matrices that
  differ entry by entry in 12 models (BIOMD 23, 68, 182, 211, 385, 393, 426, 506, 637, 638, 827, 844), in both regimes.
  - Post-hoc check: the row spaces of A are equal, the concentration rows are equal, and the flux rows differ only by
    elements of the row space of A.
  - Cause: SymPy orders the terms of a sum differently when a coefficient is rational rather than floating point. This
    changes which term the homogeneity constraints are written against.

## Finding outside exactness: BIOMD 225 and 236
- **What happens:** in both Westermark (2003) models, FBP, a dynamic species, appears in the Hill exponent of the PFK
  rate law. v4.3 `fix_exponents` substitutes every symbol of an exponent by its model value, so FBP was frozen at its
  initial concentration (0.00063612) in both rate laws that contain it. The analysed ODE is therefore not the
  declared one.
- **Why no gate caught it:** `parse_check` holds fixed names at their model value, and the trajectory check simulates
  the substituted model.
- **What the exact census certifies here:** it uses the engine's own `fix_exponents`, so for these two models it
  certifies the arithmetic, not the model.
- **Completeness:** no other model has a non-parameter symbol in an exponent. The nine exponent symbols without an
  XML parameter value are the complete list.
- **Effect of excluding them** (computed from the existing results file with the engine's own `summarize`):
  - analysed models: 628 → 626;
  - all absolute concentrations leave a parameter-acting symmetry (dynamic): 0.424 → 0.422;
  - concentrations and fluxes leave a parameter-acting symmetry (both regimes): 0.424 → 0.422;
  - fluxes needed at steady state: 0.959 → 0.958;
  - synergy pairs at steady state: 0.201 → 0.202;
  - median steady-state dim g: 8 → 8.5;
  - models with a trajectory verdict: 601 → 599.
  
  Every other share is unchanged to three decimals.

## Not covered (as declared)
Greedy and brute-force checks, synergy counts, selection sizes and the numerical gates were not recomputed.

## Files
`exact_census_test.jsonl`, `exact_census_results.jsonl`, `exact_census_summary.txt`, `exact_census_posthoc.py`
(written after the full run, not part of the frozen protocol) and `exact_census_posthoc.txt`. Hashes are in
`HASHES_2026-11-30.txt`.
