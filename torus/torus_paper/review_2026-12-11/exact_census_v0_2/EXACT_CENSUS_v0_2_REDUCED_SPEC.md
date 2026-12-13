# TORUS exact census v0.2, remainder — reduced-pool steady rank and floor: specification

Written 11 December 2026, before the script exists and before any exact reduced-pool census value has been computed.
Saved to the owner's repository and hashed before the script is written.

## Purpose and scope

CA-1 v1.0, section 3: "Exact census v0.2. Recompute, per model, B and the steady rank and floor on the reduced pool;
compare with the engine." B was recomputed and compared under part R3 (625 of 625 equal). This part recomputes the
**steady rank and floor on the reduced pool** in exact arithmetic and compares them with the v4.5 records.

It is a verification of existing engine output. It is not one of the acceptance checks R1 to R4, whose state is
final (R1 failed on BIOMD 579; R2, R3, R4 passed), and it changes none of them. Nothing in the engine, the records,
CA-1, BM3 or the manuscript is modified. Patch 11 is not started.

**What is already known.** Every engine value compared here is in the v4.5 records and has been seen. The exact
values are not known, with these exceptions: BM3 Part A on the reduced pool computed the exact reduced floor for the
621 models with a steady panel (equal to the engine's in all 620 with a reduced panel, and in BIOMD 915), and the
three test models below. The exact reduced **rank** has not been computed for any model.

## Inputs (read-only; hashes checked by the script)

| Input | SHA-256 |
|---|---|
| v4.5 records `lie/runs/ebi_user_full_v45/torus_results.jsonl` (625 completed models) | `502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be` |
| Census blocked sets `exact_census_v0_2/run/exact_census_v0_2_r3_results.jsonl` | `9bba3d03c3185dc08d02c9f1e91e419ffa457984a1ba147aefcbe8b163a82caf` |
| Engine v4.4 `biomodels_torus.py` (loader and weight calculus, as in BM3 and the ODE-level comparison) | `21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170` |
| Exact census v0.1 module `torus_paper/review_2026-11-30/exact_census.py` | `857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470` |
| SBML files | each file's SHA-256 must equal the `sha256` of its v4.5 record |

BIOMD 579 is not among the 625 (analysis timeout under v4.5; Option 1) and is not evaluated.

## Method

Steady regime only. For each model, both interpretations of census v0.1 are built exactly as its `run_model` does:
the **declared** interpretation (decimal literals rewritten as exact rationals, exponent values from the XML) and the
**engine** interpretation (file parsed unchanged).

1. `S = exact_system(E, md, "steady")` (frozen v0.1 function): constraint rows `A`, concentration rows `Lc`, flux
   rows `Lf` in the order of the active reactions, parameter coordinates `prow`.
2. **Formal integers:** `exact_counts(S)` (frozen v0.1 function), unchanged.
3. **Reduced integers:** `exact_counts(S')`, where `S'` is `S` with `Lf` restricted to the reactions that are **not**
   in the model's census blocked set (part R3). No linear algebra is written for this part: the frozen function is
   applied to a shorter list of flux rows. It returns
   - reduced rank = rank of all concentration and non-blocked flux functionals on the algebra;
   - reduced floor = residual parameter-acting dimension after all of them.
4. A model is **not evaluated**, with its reason, if: the SBML hash differs; a blocked reaction is not among the
   model's active reactions; the exact system has a non-rational coefficient; an exception; more than 900 s or 3 GiB.

## Comparisons

- **C1 (primary).** Declared interpretation: reduced rank = `steady.rank_conc_and_flux_excl_blocked` and reduced floor
  = `steady.param_dim_after_all_conc_and_flux_excl_blocked` of the v4.5 record. No tolerance.
- **C2.** The same on the engine interpretation (isolates the engine's floating-point rank decisions).
- **C3 (reproduction of v0.1 on these models).** The six formal steady integers (`dim_g`, `param_acting_dim`,
  `rank_abs_conc`, `rank_conc_and_flux`, `param_dim_after_all_abs_conc`, `param_dim_after_all_conc_and_flux`),
  declared interpretation, against the v4.5 record's fields of the same names.
- **C4 (internal).** Where the blocked set is empty, reduced = formal. Everywhere, reduced rank ≤ formal rank and
  reduced floor ≥ formal floor. A violation is a code error and is reported as such.

**Reporting.** Counts of models equal under C1, C2 and C3; every disagreement listed with model, field, exact value,
engine value and the engine's recorded singular-value gap; every model not evaluated listed with its reason. The
statement "the engine's reduced-pool rank and floor are exact" is made only if C1 holds in all 625 models. Otherwise
the differences are reported, and where an engine value differs the exact value is the one to use, with the change
stated.

## Descriptive counts (exact, declared interpretation; the same 625 models on both sides)

Reported for the formal pool and for the reduced pool, side by side:

- D1. Models with a parameter-acting residual after all concentrations and all fluxes of the pool (floor > 0).
- D2. Models in which the fluxes of the pool lower the concentration-only floor (floor after concentrations > floor
  after concentrations and fluxes).
- D3. Models in which the reduced floor exceeds the formal floor; models in which the reduced rank is below the
  formal rank.

These are **formal** quantities in the sense of CA-1 v1.0, section 0: a residual dimension is a lower bound on what
the measurements really leave, a reduction is an upper bound only on an exact baseline, and B does not contain every
flux that is zero at every steady state. They are not observational counts, and they do not address the steady-state
domain (time-dependent models; models without a positive steady state).

## Execution

1. This file is saved to the owner's repository and hashed before the script is written.
2. **Test before the freeze.** The script is run on:
   - the fixtures `TOY_A` to `TOY_E` (`tests_v4_5/fixtures`), whose floors after concentrations, with all fluxes and
     without blocked fluxes are recorded in `tests_v4_5/test_ca1_v4_5.py`: A (0, 0, 0), B (1, 0, 0), C (1, 0, 1),
     D (1, 0, 0), E (1, 0, 0), with blocked sets A {R1}, B {R3}, C {R3}, D {}, E {};
   - BIOMD 60, 113 and 150, whose three floors are recorded in CA-1 v1.0: (3, 2, 3), (2, 0, 1), (1, 0, 1).
   `TOY_C` and the three BioModels files have a reduced floor different from the formal one, so the test exercises
   the reduction. A failure is a code error, fixed before the freeze. These three cohort models are seen before the
   freeze; no other cohort model is run before it.
3. The script's hash is written into a freeze file before the cohort run. Any code change after the cohort run
   starts gets a new version, and both results are reported.
4. Cohort run: 625 models, one process per model, 2 at a time, on a cloud machine. Environment: Python 3.13.18,
   SymPy 1.14.0, libSBML 5.21.2, python-flint 0.9.0.
5. Outputs: one line per model, a summary, a result note and a hash list, as new files beside the R3 files. No
   output is edited after the run.
