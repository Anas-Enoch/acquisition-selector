# TORUS exact-arithmetic census — specification v0.1 (written 2026-11-30, before any exact computation; revised once before freeze)

## Purpose
Recompute, in exact rational arithmetic, the algebraic integers that the v4.3 census reports. The v4.3 engine computes
them from a floating-point constraint matrix with an SVD rank tolerance of 1e-8. This study certifies the reported
numbers or lists every disagreement. It is a verification of existing results, not a new analysis, and it never
changes any v4.3 output.

## Inputs (read-only)
- Engine `biomodels_torus.py` v4.3, sha256 `f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35`.
- Results `lie/runs/ebi_user_full_v43/torus_results.jsonl`, sha256 prefix `2069cf2e9ed43e40`.
- SBML files `biomodels_cache_ebi_full/<file>` for every record with status "ok" (628 models).

## Model interpretation
- **Primary (declared):** every decimal literal in MathML (`<cn>`, including e-notation) is read as the exact
  rational number its text denotes, by rewriting it as an SBML rational literal before libSBML parses the file. Values
  of exponent parameters fixed at their model values are read as exact rationals from the XML `value` attribute.
- **Engine interpretation (v4.3):** the file is parsed unchanged; decimals pass through libSBML doubles and exponents
  through SymPy `nsimplify(rational=True)`, exactly as v4.3 does. The constraint matrix is then kept exact.
- Literals that the declared reading cannot pass to libSBML exactly are kept unchanged and counted: numerators or
  denominators beyond 64 bits, and non-finite values. Exponent parameters whose value is set by an initial assignment
  keep the engine value and are listed, because their XML `value` attribute is overridden.
- For each model and regime, the two constraint systems (A, the flux rows and the column names) are compared entry
  by entry. Any difference is reported.

## Method
For each model and each regime (dynamic, steady), the engine's own `load`, `fix_exponents` and `weight` functions build
the constraints. The constraint matrix A is assembled with exact rational entries, in the engine's unknown order.
With N unknowns, P the unit rows of the parameter coordinates (engine `param_rows`), Lc the absolute-concentration
rows (one per dynamic species) and Lf the flux rows (the reaction weights c_r), all ranks are exact (FLINT):
- dim_g = N − rank A
- param_acting_dim = rank[A; P] − rank A
- rank_abs_conc = rank[A; Lc] − rank A
- rank_conc_and_flux = rank[A; Lc; Lf] − rank A
- param_dim_after_all_abs_conc = rank[A; Lc; P] − rank[A; Lc]
- param_dim_after_all_conc_and_flux = rank[A; Lc; Lf; P] − rank[A; Lc; Lf]
These identities hold because the rank of a set of linear functionals restricted to ker A equals
rank[A; L] − rank A. In practice an exact integer basis K of ker A is computed once (FLINT `fmpz_mat.nullspace` on
the rows of A scaled to integers, duplicates removed), and every difference above is computed as rank(L K), or as
rank([L; P] K) − rank(L K) for the floors; this is the same quantity. Any coefficient that is not rational is flagged
and that regime is not reported.

## Agreement rule
Three comparisons are made per field: exact on the engine interpretation versus v4.3 (isolates the SVD rank
tolerance), exact declared versus v4.3 (the certified comparison), and declared versus engine interpretation
(isolates parsing). The engine's `n_constraints` is also compared with the exact count as a structural check.
A field agrees when the exact integer equals the v4.3 integer. There is no tolerance. Every disagreement is listed
with model, regime, field, both values and the engine's recorded SVD gap. Disagreements are diagnosed and reported;
v4.3 results are not edited. If any disagreement changes a figure printed in the manuscript, the manuscript reports
the exact value and states the change.

## Scope
Covered: the twelve integers above for all 628 models. Not covered: greedy/brute-force checks, synergy pairs,
parameter-selection sizes and the four numerical validity gates. These depend on the same ranks but are not recomputed
in v0.1.

## Execution
1. Freeze: this file and `exact_census.py` are hashed into `FREEZE_2026-11-30.txt` before any run.
2. Test: BIOMD 27 (small), BIOMD 182 (the one model whose decimal literals the engine conversion alters) and
   BIOMD 574 (largest: 576 reactions, 194 species). The test checks that the code runs and that its output is
   complete; it is not an acceptance gate on agreement.
3. Full run on all 628 models with the same frozen code, in chunks, each model in its own process with a 900 s limit; a
   model that raises an error or times out is recorded as such and not retried with changed code. Any code change after the freeze needs a new spec version and a new freeze.
4. Outputs: `exact_census_results.jsonl` (one line per model), `exact_census_summary.txt`, and their hashes.

## Environment
Linux shell on the author's computer: Python 3.10.12, libSBML 5.21.2, SymPy 1.14.0, python-flint 0.9.0.
