# TORUS-BM3 — structural measurement benchmark: result (2 December 2026)

Specification `BM3_SPEC_v1.0.md`, frozen before any run (`BM3_FREEZE.sha256`); Part B inputs frozen before any
StructuralIdentifiability.jl run (`BM3_FREEZE_B.sha256`). No amendment. Results reported whichever way they came out.

## Part A (exact; cloud)

| Endpoint | Outcome | Verdict |
|---|---|---|
| A1: every census panel lowers d_π to its pool's floor, exactly | 2337 of 2337 panels (555 + 555 dynamic, 605 + 622 steady); exact floor = census floor in all | PASS |
| A2: ODE-level residual of the observed system (Hubert–Labahn) = reaction-wise residual, models with 𝔤_T = 𝔤_ODE | dynamic 416/416 (both pools); steady 453/453 and 466/466 | PASS |
| A2, gap models (no prediction) | the panels break none of the missed directions: residual larger by exactly the number of missed directions in every panel (BIOMD 320 +3, 321 +3, 463 +1, 863 +1) | reported |

A2 does not cover non-rational models; it relies on item 3's certificate for 9–12 models where the exact
algebra was too large, and it is unresolved for BIOMD 239 at steady state. Output: `bm3_A.jsonl`, `bm3_A_summary.txt`.

## Part B (StructuralIdentifiability.jl, run on the owner's Mac, 2 December 2026)

150 models, 450 runs, 300 s each: 447 completed; BIOMD 863 timed out in all three scenarios. The 30 runs repeated from
BM2-B (15 models, S_rel and S_abs) gave identical verdicts. StructuralIdentifiability.jl v0.5.34, as specified
(confirmed by the owner with `pkgversion`, 2 December 2026).

| Endpoint | Outcome | Verdict |
|---|---|---|
| B1: no predicted non-identifiable parameter called identifiable | 0 contradictions in 447 runs | PASS |
| B2: identifiable model parameters equal under S_panel and S_abs | 124 of 149 models | **FAIL** (25 models) |
| B3: parameters moved by a surviving symmetry stay non-identifiable | 0 exceptions among 204 | PASS |
| Targeted parameters identifiable (descriptive) | 603 of 674 under S_panel; 0 of 674 under S_rel | — |

All 25 B2 exceptions go one way: parameters identifiable with every species calibrated but not with the panel (97
parameters; 30 targeted, 67 not). Output: `bm3_sijl/bm3_comparison.json`, `bm3_sijl/bm3_summary.txt`.

## Post-hoc analysis (after the result; exploratory; `bm3_posthoc.py`, `bm3_sijl/bm3_posthoc.txt`)

- The 25 B2 exceptions are exactly the 25 models where some relative output scale c_j stays non-identifiable under
  S_panel. In the 124 models that meet B2, all 354 output scales are identifiable. One direction is immediate: if every
  c_j is identifiable, the panel data determine the absolute trajectories.
- No diagonal scaling symmetry explains these c_j: A2 shows that the observed system's full scaling algebra equals the
  reaction-wise residual in these models. The non-identifiability comes from transformations outside the scaling
  class.
- Worked example, BIOMD 271: kde + kdi is the decay rate of Epo_EpoRi; dEpoi and dEpoe accumulate kdi·Epo_EpoRi and
  kde·Epo_EpoRi and are measured in relative units. The data fix kde + kdi, c_dEpoi·kdi and c_dEpoe·kde, leaving the
  one-parameter family kdi → kdi + ε, kde → kde − ε with matching output scales, which is not a diagonal scaling.
- Of the 71 targeted parameters still non-identifiable under S_panel, 41 are non-identifiable under S_abs as well
  (causes other than scaling), and 30 are lost only because of unidentifiable output scales.

## What this says

- The selected measurements break the scaling symmetries they target, exactly (A1) and at the level of the full
  scaling algebra wherever that algebra equals the reaction-wise one (A2), and the predictions that rest on surviving
  symmetries are confirmed by an independent tool (B1, B3).
- Breaking the targeted scaling symmetries is not sufficient for the minimal panel to identify everything full
  calibration identifies: in 25 of 149 models (17%), measuring the remaining species in relative units leaves
  trade-offs that are not scalings. The selection theory is exact for its objective, scaling symmetry, and blind to
  these.
- In the 4 gap models the panels inherit the reaction-wise construction's blind spot (A2).
