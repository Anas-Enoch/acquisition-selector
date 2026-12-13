# TORUS exact census v0.2, remainder — reduced-pool steady rank and floor: result

11 December 2026. Specification `EXACT_CENSUS_v0_2_REDUCED_SPEC.md`
(SHA-256 `62016e0962179f2e563588247325b3450490982be595cd6af51779553b298728`), saved before the script existed.
With part R3 (blocked sets, 625 of 625), this completes "Exact census v0.2" of CA-1 v1.0, section 3.

Nothing in the engine, the records, CA-1, BM3, the earlier census files or the manuscript was changed. No commit.
The acceptance state is unchanged: **R1 failed on BIOMD 579; R2, R3, R4 passed; the acceptance run remains a failure
under the frozen criteria.** This census is a verification, not an acceptance check.

## Outcome

**The engine's reduced-pool steady rank and floor are exact in all 625 completed models.** No model was left
unevaluated, and no value differs.

| Comparison | Result |
|---|---|
| C1 (primary): declared interpretation, reduced rank and floor = v4.5 record | **625 of 625** models |
| C2: engine interpretation, the same | 625 of 625 |
| C3: six formal steady integers = v4.5 record (declared and engine interpretations) | 625 of 625 each |
| C4: internal checks (no blocked reaction ⇒ reduced = formal; rank cannot rise, floor cannot fall) | 0 violations |
| Not evaluated | 0 |

Cross-checks outside the specification, from existing records:
- the reduced floor equals the one computed by the BM3 reduced-pool recomputation in 621 of 621 models;
- the six formal steady integers equal census v0.1 (declared, steady) in 625 of 625 models.

## Order of events (UTC)

| Time | Event |
|---|---|
| 19:49:43 | Specification hashed and saved to the repository; no script existed |
| 19:51:07 | Freeze record: specification, script (`659b8cd7…`), pre-freeze test output |
| 19:51:15 to 19:55:52 | Cohort run, 625 models, frozen script (hash printed by the run) |

**Pre-freeze test (as specified).** `TOY_A` to `TOY_E` and BIOMD 60, 113, 150: all eight give the recorded three
floors in both interpretations. Four of them (`TOY_C`, BIOMD 60, 113, 150) have a reduced rank or floor different
from the formal one, so the test exercised the reduction. BIOMD 60, 113 and 150 are cohort models seen before the
freeze, as the specification states.

## Descriptive counts (exact, declared interpretation; the same 625 models on both sides)

| | Formal pool | Reduced pool |
|---|---|---|
| D1. A parameter-acting residual survives every concentration and every flux of the pool | 264 (42.2%) | 323 (51.7%) |
| D2. The fluxes of the pool lower the concentration-only floor | 599 (95.8%) | 553 (88.5%) |
| Floor after concentrations and fluxes equal to 0 | 361 | 302 |

- **D3.** Removing the blocked fluxes raises the floor in **109 of 625** models (17.4%), and lowers the rank in the same
  109. The other 116 models with a blocked reaction (225 in all) are unaffected.
- Size of the rise in those 109: by 1 in 69, by 2 in 20, by 3 in 8, by 4 or more in 12 (largest: 19, BIOMD 451).
- In 59 models the formal floor is 0 and the reduced floor is positive (264 + 59 = 323). In 46 models fluxes lower
  the concentration-only floor on the formal pool and no longer do on the reduced pool (599 − 46 = 553).

**Relation to earlier figures.**
- The manuscript's steady figures are on 626 models: 264 and 600 (95.8%). BIOMD 579 accounts for the difference on
  the formal side: it is not among the 264, and it is among the 600.
- The exploratory probe of 11 December gave "at least 323" and 554 on 626 models. On the 625 models here the exact
  values are 323 and 553.
- The BM3 reduced-pool recomputation found the floor raised in 109 of the 621 models with a steady panel. The
  census-wide count is the same 109: none of the four models outside BM3's panel set (BIOMD 284, 815, 894, 933) is
  affected.

## How these counts may be read

They are **formal** quantities in the sense of CA-1 v1.0, section 0, and nothing more:

- a computed residual dimension is a lower bound on what the measurements really leave;
- a reduction from a baseline is an upper bound only where the baseline is exact;
- B does not contain every flux that is zero at every steady state (11 further fluxes in BIOMD 802, 863, 882, 914
  and 924 are known to be zero and remain in the reduced pool), so the reduced pool still credits some zero fluxes;
- the steady-state domain is not addressed: 28 analysed models are time-dependent, and at least 149 have no positive
  steady state by a sufficient test (review check of 11 December).

The owner's decisions stand: the abstract drops the steady "96%" without replacing it by 88.5%; steady results are
kept as conditional bounds; every formal-versus-reduced comparison uses the same 625 models; BIOMD 579 is disclosed
(97 of 167 reactions blocked in the exploratory run, against a maximum of 74 among the completed models).

## What this establishes, and what it does not

- **Established.** The v4.5 engine's floating-point rank decisions give the exact reduced-pool rank and floor in every
  completed model, under both readings of the model's numbers.
- **Not independent.** The census uses the engine's own SBML loader and weight calculus (v4.4), as census v0.1, BM3
  and the ODE-level comparison do, and the blocked sets of part R3. It checks the arithmetic of the engine's
  constraint system, not the translation of the SBML file or the definition of the pool. I wrote the engine, the
  census and this note.
- **Not covered.** Reduced-pool panels, stall flags, minimum panel sizes and synergy counts are not recomputed here
  (panels: BM3 Part A on the reduced pool, exact, 620 of 620). BIOMD 579 is not evaluated.

## Files (`torus_paper/review_2026-12-11/exact_census_v0_2/`)

`EXACT_CENSUS_v0_2_REDUCED_SPEC.md`, `exact_census_v0_2_reduced.py`, `pretest_reduced/pretest_check.json`,
`FREEZE_REDUCED_2026-12-11.txt`, `run_reduced/exact_census_v0_2_reduced.jsonl`,
`run_reduced/exact_census_v0_2_reduced_summary.json`, `run_reduced/exact_census_v0_2_reduced_summary.txt`,
`run_reduced/run.log`, this note, `HASHES_REDUCED.txt`. The R3 files in the same folder are untouched.
Environment: cloud machine, Python 3.13.18, SymPy 1.14.0, libSBML 5.21.2, python-flint 0.9.0; 277 s wall time; each
SBML copy checked against the hash in its v4.5 record.

**What changed:** the specification, script, test output, freeze record, run outputs, this note and the hash list
are new files; no existing file was modified and nothing was committed.
**What remains open:** patch 11; the package; the owner's reading of Tanburn et al. 2025; the nine implementation
readings; the cause of the float shifts in 211 files; the steady-state domain.
**The next check:** none started. Patch 11 waits for the owner.
