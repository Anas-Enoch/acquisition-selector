# TORUS-BM1 — scaling-torus measurement selector on curated BioModels

**Status.** Exploratory, post-opening theory validation. This is not a preregistered confirmatory study.

**Provenance.**
- Code `biomodels_torus.py` v4.2 (SHA-256 `8032cd1b8c4ee0cd1e12cb0d54e4cd193b7b398de087c58bd3cd785ad1be745a`).
  - Validity checks were run with v4.1 (`420fd40b…`). They carry over unchanged, because v4.2 leaves 𝔤 unchanged in all 605 models.
  - Selection quantities were recomputed with v4.2 (`runs/v42_subst`).
- Specification `TORUS_SPEC.md`, written before any BioModels model was analysed. It includes an amendment log, v2 through v4.2.
- Seed 20261011. Run date 2026-10-11/12.
- SBML comes from the sys-bio/temp-biomodels mirror (`final/`, curated BioModels), because EBI was unreachable from the
  analysis machine. Per-file SHA-256 values are in `runs/v41_all/torus_results.jsonl`.
- **EBI replication (user, v4.1, BIOMD 1–100).**
  - All 100 EBI files differ byte-wise from the mirror files.
  - Statuses, dimensions, panels and checks were identical in 99/100 models.
  - The one difference (BIOMD42, steady-state selection panel) exposed the round-off bug fixed in v4.2.
- **EBI replication (user, v4.2, same EBI files).**
  - Identical to the mirror v4.2 results in 100/100 models: every status, dimension, floor, panel, selection, synergy count and validity-check outcome.
  - The models that changed between the user's v4.1 and v4.2 runs were exactly the three predicted (42, 63, 91).
  - The replication covers BIOMD 1–100.
- **Full EBI run (user, v4.2).**
  - 697 models were downloaded from EBI, ending at BIOMD706, because the downloader requested only `{ID}_url.xml`; v4.3 fixes this.
  - The provenance hash equals the analysed-file hash in 697/697. None of the files is byte-identical to the mirror copy.
  - Substantive results are identical in **372/372** models analysed on both.
  - Of the mirror-analysed models, 232 have not been run on EBI files.
- **Full EBI run (user, v4.3 `f50f5049…`): the authoritative cohort.**
  - **Coverage.**
    - 1058 models were retrieved from EBI. Hashes of the 697 files from the earlier download are unchanged.
    - 628 models were analysed.
    - Of the 605 mirror-analysed models, **597 reproduce exactly** on EBI files. The other 8 (BIOMD 861, 865, 872, 877, 886, 908, 937, 951) were not retrieved from EBI.
    - 51 models exist only on EBI; 29 of them were analysed.
  - **Platform differences.**
    - BIOMD579 and 723 time out on Linux and complete on the Mac.
    - BIOMD704 and 985 fail the trajectory threshold on Linux and pass on the Mac.
    - BIOMD385's steady-state numeric dimension differs between platforms.
  - **Headline counts on the 628 EBI-analysed models (v4.3).**
    - Dynamic (time-course) data:
      - relative-only data leave a parameter symmetry in 584/628;
      - all absolute concentrations still leave one in 266/628;
      - fluxes help in 0/628;
      - median number of absolute concentrations needed: 2;
      - synergy pairs in 5/481; parameter-greedy never suboptimal (0/495).
    - Steady-state data:
      - absolute concentrations still leave a symmetry in 610/628;
      - fluxes reduce it in 602/628;
      - everything measured still leaves one in 266/628;
      - synergy pairs in 104/517; parameter-greedy suboptimal in 2/443 (+1).

## Set-up
- **Unknowns.** Every parameter, every boundary-species value and every initial state.
- **Known.** Compartment volumes and time units. Hill and other exponents are fixed at their model values.
- **Symmetries.** The engine computes 𝔤, the Lie algebra of reaction-wise scaling symmetries: every reaction rate must be scaling-covariant. This uses homogeneity (dimensional analysis) of the actual SBML rate laws: Michaelis–Menten, Hill, rational and transcendental.
- **Two data regimes.**
  - *Dynamic*: time courses.
  - *Steady*: steady-state data, where each steady-state equation may rescale.
- **Candidate measurements.**
  - Absolute concentration of any dynamic species.
  - Measured flux of any reaction.
  - Relative intensities contribute nothing (Corollary A′).

## Engine validity (frozen gates)

| Gate | BIOMD 1–100 (72 analysed) | All mirror models (605 analysed) |
|---|---|---|
| 1. Numeric Lie algebra ⊇ 𝔤, finite test of 𝔤 passes, no missed exact symmetry | 72/72 (both regimes) | dynamic 597/605, steady 596/605 |
| 2. Trajectory identity x(t; λ^w·) = λ^{w_x} x(t), error < 1e-5 | 71/71 (max 9.0e-7) | 576/579 (max 8.3e-5) |
| 3. Negative control (direction outside 𝔤) > 1e-3 | 70/71 | 571/579 |
| 4. Parse check vs libsbml evaluator < 1e-6 | 72/72 (max 5.3e-15) | 605/605 (max 2.1e-8) |

Every failure was diagnosed. None is a false symmetry.
- **Gate 1.**
  - BM2-A (`bm2/BM2A_REPORT.md`) checked these 12 models in 60-digit arithmetic:
    - **4 have exact ODE-level symmetries** that the reaction-wise engine misses (320, 321, 463, 863), because contributions cancel across reactions; e.g. in 321, CL·f_A + CL·f_C + CL·(1−f_A−f_C) = CL. Their non-identifiability counts are lower bounds.
    - 5 are **near-symmetries**, not exact: 217, 293, 426, 608 (steady state), 1022. They are violated at 1e-20 to 1e-8 relative, which signals practical but not structural non-identifiability.
    - 1042 is unresolved.
  - The engine's own double-precision test had reported 7 "exact" cases. It cannot separate exact symmetries from near-symmetries.
  - In 2 models (385 and 246) the double-precision check could not confirm part of 𝔤. BM2-A certifies every reaction-wise direction in both models exactly, holding to ≤ 7e-60, so the failure belongs to the check. No false symmetry was found in any model.
- **Gate 2.** Three oscillatory or sensitive models; the error does not shrink monotonically with tolerance, while the control errors are ≥ 0.085.
- **Gate 3.**
  - BIOMD72: control 1.0e-4 against an identity error of 3.1e-9.
  - Seven models have trajectories identically zero at the model's initial values, so the check is vacuous there.

Version history: v1 failed gates 1, 2 and 4 in four models, all of them artifacts of the checks. v2 made gate 1 worse, and v3 fixed it with multi-scale sampling. v3.1–v4 were run-time robustness fixes; v4.1 is described in the spec. For BIOMD 1–100 the substantive results are identical from v1 to v4.1.

v4.2 fixes a rank-tolerance inconsistency that made the parameter-floor and selection computations depend on round-off; it was found through the EBI replication. In BIOMD 1–100 the fix changes three models: 42 (steady-state floor), 63 (dynamic floor) and 91 (selection/synergy). Across all 605 models it changes results in 54 models: 29 parameter floors, and selection sizes in 41. The table below uses v4.2.

## Results

| | Dynamic, 1–100 | Dynamic, all | Steady, 1–100 | Steady, all |
|---|---|---|---|---|
| Relative-only data leave a parameter-acting scaling symmetry (Corollary A′) | **71/72** | **562/605** | 72/72 | 601/605 |
| Median dim 𝔤 | 3 | 3 | 12.5 | 9 |
| Median absolute concentrations needed to break every concentration-breakable symmetry (Theorem A) | **1** (of median 10 species) | **2** (of 7) | 9 (of 10) | 5 (of 7) |
| All absolute concentrations (≡ known initial states) still leave a parameter symmetry | 37/72 | 267/605 | 72/72 | 590/605 |
| … plus every flux measured | 37/72 | 267/605 | 37/72 | 267/605 |
| Flux measurement lowers the residual | 0/72 | 0/605 | **72/72** | **582/605** |
| Theorem A: greedy = brute force | 70/70 | 557/557 | 71/71 | 592/592 |
| Proposition B: a synergy pair exists | 0/61 | 5/460 | 20/62 | 102/495 |
| Myopic parameter-greedy stalls | 0/68 | 5/535 | 22/71 | 120/584 |
| Parameter-greedy needs more measurements than the brute-force minimum | 0/63 | 0/473 | 0/49 | 2/423 (+1); 1/264 with fluxes (+1) |

v4.1 had reported 3 dynamic models where fluxes "helped" and 4 dynamic models where greedy was suboptimal by up to 4. Both were round-off artifacts and are gone in v4.2. The theory predicts exactly 0 for the flux row.

**Predictions recorded in the spec (BIOMD 1–100).**
- Corollary A′ prevalence above 50%: confirmed (98.6%).
- All absolute concentrations still leave a symmetry in under 30% of models: **wrong** (51%).
- Steady-state flux need above 50%: confirmed (100%).

**Post hoc (decided after seeing the primary results).**
- Of the dynamic models with a symmetry that survives every concentration measurement:
  - 20/37 (1–100) and 133/267 (all) involve a boundary input, e.g. kcat × total enzyme held as a boundary species;
  - 15/37 and 128/267 span several reactions.
- Also quantifying the boundary inputs absolutely leaves a parameter symmetry in 20/72 (1–100) and 175/605 (all).

## What this means for measurement selection
1. **Corollary A′ is the rule, not an edge case.** Relative-intensity data leave a parameter scaling symmetry in 93–99% of
   curated models. In time-course mode the fix is cheap: a median of 1–2 absolutely quantified species (internal
   standards) breaks every scaling symmetry that concentrations can break. Theorem A's greedy panel lists which ones.
2. **In dynamic mode, measuring fluxes adds nothing.** The reason is structural: with known time units, the flux
   functional of a reaction equals the concentration functional of any dynamic species it changes.
3. **About 44–51% of models keep a parameter symmetry that no concentration or flux measurement removes.** About half
   of these are input × rate-constant products. Absolute quantification of the input (enzyme, external substrate, cofactor) resolves 17/37 (1–100) and 92/267 (all). The rest need prior knowledge or measurements of a different kind.
4. **Steady-state data are scale-blind without fluxes.** Even absolute quantification of every species leaves a
   parameter symmetry in 97.5–100% of models. One or more flux measurements (tracer) reduce it in 96–100%.
5. **Proposition B is real but almost free in practice.** Synergy pairs exist in 21–32% of steady-state models, and
   myopic parameter-greedy stalls in 21–31%. Even so, greedy with the rank fallback missed the brute-force minimum in
   only 3 steady-state cases, each time by one measurement, and in no dynamic case.

## Limitations
- **Scaling symmetries only.** A symmetry found here is a genuine non-identifiability; it is verified by simulation. Finding no scaling symmetry does **not** imply identifiability (Villaverde & Massonis 2021). The counts are lower bounds on non-identifiability.
- **Structural identifiability only;** practical identifiability is not addressed.
- **Selection.** 416/1021 models were not analysed: 158 for events, 116 for rate or algebraic rules, 67 for piecewise math, 25 for assignment rules on species, 9 timeouts, 2 libsbml crashes, and others. The analysed set is biased toward simpler ODE models.
- **Source.** EBI is now the primary source: 628 models analysed with v4.3. 597/605 mirror-analysed models reproduce exactly. Semantic equivalence of EBI and mirror files has not been checked file by file; the EBI cache has not been audited.

## Prior art (to check before any novelty claim)
- Massonis & Villaverde 2020 (*Symmetry*): finding and breaking Lie symmetries by adding measurements.
- Castro & de Boer 2020 (*PLoS Comput Biol*): a scaling method for identifiability. Villaverde & Massonis 2021 replied that scaling can mislead, and Castro & de Boer replied in turn.
- Merkt, Timmer & Kaschek 2015 (*Phys Rev E*): higher-order Lie symmetries.
- Anguelova, Karlsson & Jirstrand 2012 (*Math Biosci*) and Joubert, Stigter & Molenaar 2018 (*PLoS ONE*): minimal output sets for identifiability. Joubert et al. search systematically or by random sampling, with no optimality guarantee and no matroid structure.

Possibly new, pending a full check:
- the linear-matroid / greedy-exactness theorem for breaking scaling symmetries with typed measurements;
- the non-submodular parameter objective;
- prevalence across BioModels.
