# TORUS-BM3 Part A on the reduced pool — post hoc recomputation: result

11 December 2026. Protocol `BM3_PARTA_REDUCED_POSTHOC_SPEC.md` (SHA-256 `766cb490…`), frozen before the run.
**Post hoc amendment to BM3** under CA-1 v1.0, reported beside the frozen BM3 result, not in place of it.

The frozen BM3 files in `lie/bm3/` were not modified; their hashes were checked on the Mac after the run. The frozen
BM3 verdicts stand as reported: A1 PASS, A2 PASS, B1 PASS, **B2 FAIL (25 of 149 models)**, B3 PASS. Part B was not
rerun, and nothing here bears on B2 or on identifiability as judged by StructuralIdentifiability.jl.

## Order of events (UTC)

| Time | Event |
|---|---|
| 18:52:59 | Protocol saved to the repository; no script existed |
| before 18:57 | Pre-freeze test on BIOMD 3, 4, 5 (no blocked reaction): all 13 shared fields equal to the frozen `bm3_A.jsonl` |
| 18:57:08 | Freeze record written (`FREEZE_BM3A_REDUCED_2026-12-11.txt`: protocol, script `1dcda770…`, test outputs) |
| 18:58:44 to 19:03:38 | Run of the 621 models with the frozen script; all 621 completed, none errored or timed out |

The pre-freeze test is weak: the three models have residual 0 on both sides, so it shows that the code runs and
reproduces BM3 there, not that it handles nonzero residuals. The run evaluated 322 reduced panels with a nonzero
residual.

## Result, same models on both sides

Both columns cover the 625 completed v4.5 models; BIOMD 579 is excluded from both (analysis timeout, Option 1).

| Endpoint (steady, concentrations plus fluxes) | Frozen BM3, formal pool | Post hoc, reduced pool |
|---|---|---|
| Panels | 621 | 620 |
| A1: exact d_π(panel) = exact floor of the pool | 621 of 621 | **620 of 620: PASS** |
| Exact floor = engine floor | as reported by BM3 | 620 of 620 |
| Panels containing a blocked flux | not applicable | 0 |
| A2 status: computed / non-rational / item-3 certificate / unresolved | 470 / 139 / 11 / 1 | 470 / 138 / 11 / 1 |
| A2: ODE-level residual = reaction-wise residual where 𝔤_T = 𝔤_ODE | 466 of 466 | **466 of 466: PASS** |
| Gap models (no prediction): ODE-level residual minus reaction-wise residual | 320 +3, 321 +3, 463 +1, 863 +1 | 320 +3, 321 +3, 463 +1, 863 +1 |

In the gap models the parameters moved at the ODE level are the same on both sides. The unresolved model is BIOMD 239
on both sides. The one-model difference in the non-rational count is BIOMD 915.

**Where the recomputation tests something new.** 475 reduced panels equal the formal panel; for those, A1r follows
from BM3's A1 (protocol, Cohort). The 145 panels that differ, all in models with blocked reactions, are the new test:
A1r holds in 145 of 145, and A2r in 118 of 118 of those with 𝔤_T = 𝔤_ODE (one further differing panel, BIOMD 320, is
a gap model).

**BIOMD 915.** The formal panel {[p_0], v(mutation_1_2)} reached floor 0 only through the flux of `mutation_1_2`, which
is blocked; all 8 of its reactions are blocked. On the reduced pool the floor is 1 = d_π, so no measurement in the
pool lowers the targeted dimension, and the engine selected no panel. Exact and engine reduced floors agree (1).

## Descriptive, paired on the 145 differing panels

| | Count |
|---|---|
| Exact reduced floor higher than the exact formal floor | 108 |
| Equal | 37 |
| Lower | 0 (cannot occur: the reduced pool is a subset) |
| Total panel size, formal → reduced | 2799 → 2546 |

With BIOMD 915, removing blocked fluxes raises the floor in 109 of the 621 models that have a formal panel. In those
models, part of what the formal pool achieved came from fluxes that are zero at every steady state. This is a count
over BM3's panel models only. The census-wide count is part of the remaining census v0.2 work, which has not been run,
and should not be inferred from this table.

## What this establishes

- The reduced panels that v4.5 selects lower the parameter-acting dimension exactly to the floor of the reduced pool
  (A1r), with no blocked flux in any panel.
- Where the reaction-wise and ODE-level scaling algebras of the model agree, the reduced panels leave the same residual
  at the level of the full scaling algebra of the observed system (A2r).
- In the four gap models the reduced panels inherit the same blind spot as the formal ones, by the same amounts.

## What it does not establish

- These remain formal statements in the sense of CA-1 v1.0, section 0: a computed residual is a lower bound on what
  the measurements really leave, and the table there governs how each quantity may be read.
- Nothing about Part B. The B2 failure stands as frozen; whether reduced panels would change it was not tested.
- BIOMD 579 is not evaluated on either side.
- The remaining census v0.2 work (reduced-pool steady rank and floor for every model) is not done here.

## Files (`torus_paper/review_2026-12-11/bm3_partA_reduced/`)

`BM3_PARTA_REDUCED_POSTHOC_SPEC.md`, `bm3_partA_reduced.py`, `pretest/pretest_out.jsonl`,
`pretest/pretest_check.json`, `FREEZE_BM3A_REDUCED_2026-12-11.txt`, `run/bm3_A_reduced.jsonl`,
`run/bm3_A_reduced_summary.json`, `run/bm3_A_reduced_summary.txt`, `run/run.log`, this note, `HASHES_BM3A_REDUCED.txt`.
Environment: cloud machine, Python 3.13.18, SymPy 1.14.0, libSBML 5.21.2, python-flint 0.9.0; SBML copies checked
against the record hashes; frozen BM3 modules checked against `BM3_FREEZE.sha256` by the script before every step.

**What changed:** the protocol, script, test outputs, freeze record, run outputs, this note and the hash list are new
files; no existing file was modified and nothing was committed.
**What remains open:** the remaining census v0.2 work; patch 11; the nine implementation readings; the cause of the
float shifts in 211 files.
**The next check:** none started. Patch 11 and the remaining census work wait for the owner.
