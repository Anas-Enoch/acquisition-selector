# TORUS D11: scientific adjudication packet and manuscript claim-revision plan

13 December 2026. Scope: D11 sections A–D and F as adopted by the owner at 16:03, with the execution clarification. Section E is replaced by the amendment; NQ1 is reported separately in `NQ1_PRIOR_ART_KILL_TEST.md`.

Every number marked **[S]** is a new supplementary derivation from existing frozen records (static inspection of the frozen SBML files and source code, joins and counts). None is a frozen production result. No `load`, no `fix_exponents`, no evaluation, no comparator execution and no rerun was performed. Frozen verdicts, summary rows and the historical primary endpoints are unchanged.

## 1. Rulings carried forward (A–C)

- D10, erratum E1 and the D10 reconciliations are accepted. Production remains closed. R1 (BIOMD 579) remains failed. The historical B2 primary endpoint remains failed (124 of 149 equal; 25 exceptions).
- The 44 L3-F failures are preserved as recorded. BIOMD 296 is a harness-parser discrepancy. BIOMD 716/717 carry confirmed symbolic inequality between the comparator system and TORUS side T; their six instances cannot support validation. Numerical agreement is not symbolic equality. The historical BM3 primary endpoint is not changed.
- Manifest verdicts and summary rows are preserved. Section 2 gives the reasons for fixing; it edits no frozen row.

## 2. D1: why the 346 INCONSISTENT parameters were fixed [S]

Static reader: `static_exponent_reader.py` (sha256 `bd6554293fc190f9…`). It mirrors the engine's K1 reading without running the engine: libSBML function-definition expansion, assignment-rule substitution, local parameters scoped as `reaction::name`, `root(d, x)` read as `x^(1/d)`, active reactions only, and a power whose base contains a name. It reproduced the in-kernel classification on 407 of 407 fixed rows and found all 61 of 61 CONFORMING rows as raw exponents.

| Quantity | Count |
|---|---|
| INCONSISTENT rows | 346 (200 local, 146 global) |
| parameter occurs statically in an exponent under K1 | 346 |
| harness miss: local parameter, scoped name never matches the bare name | 153 |
| harness miss: exponent visible only after function-definition expansion | 132 (85 global, 47 local) |
| harness miss: exponent reached through an assignment rule | 61 (global) |
| demonstrated checker defect / demonstrated contract violation / unresolved | 346 / 0 / 0 |

Model counts: 110 models carry INCONSISTENT rows; 47 carry only local rows, and 46 of those sit in row 4 with no Layer 1 FAIL. Row 4 holds 110 models: 108 carry manifest rows and 107 rest on manifest rows alone; the Layer 1 FAIL models in row 4 are BIOMD 393, 584 and 608. The two other manifest models (498, 784) sit in row 1.

Hand-checkable examples: BIOMD 10, `J0::n` in `uVol*V1*MKKK/((1+(MAPK_PP/Ki)^n)*(K1+MKKK))` (scoped local); BIOMD 73, `reaction_0::m` through `function_0 = lambda(vsb, K, m, Bn, vsb*K^m/(K^m+Bn^m))` (function expansion); BIOMD 113, global `q` through the rule `vk := vMK*Z^q/(Ka^q+Z^q)` (assignment rule).

**What this changes relative to D11 B.** D11 ruled that the 146 global rows remain unresolved. Static inspection places all 146 (85 by function expansion, 61 by assignment rule) and all 200 local rows in one class: the parameter is an exponent under the manuscript's own K1 reading, and frozen harness v3 did not see it because `sv_core._exponent_names` reads bare names in raw kinetic laws. No case needed `load` or `fix_exponents`, so the execution boundary was not reached. The caveat: this rests on new reader code, checked only by reproduction on frozen rows. Accepting the reclassification is the reviewer's and owner's decision; the frozen verdicts stay as recorded.

Exact source excerpts with frozen hashes (`sv_contract.py` `f6c7bc0f…`, `sv_core.py` `9fdf534f…`, `run_qualification_v3.py` `0d01b8b4…`, all equal to entries of `HARNESS_v3.sha256` `2e05529c…`; engine v4.3 `f50f5049…`; `drv_components.py` `b50bb873…`) are in `SOURCE_EXCERPTS_D11.md`.

## 3. D2: do Layer 1 and L3-F test the same thing? [S]

They do not. From the frozen code, no new evaluation:

| Element | Layer 1 | L3-F | Same? |
|---|---|---|---|
| configuration seed (tag) | Layer 1: model file name (default tag; drv_components.layer1) | L3-F: comparator file name + '\|julia' (run_qualification_v3.py line 343) | different: the sampled configurations are not the same |
| sampled symbols | Layer 1: species and global parameters, minus rule targets and minus TORUS's fixed exponent parameters (sv_core lines 542-543) | L3-F: species and global parameters, minus rule targets only (fixed = [], line 286) | different: L3-F perturbs global exponent parameters that TORUS and the Julia source hold at model values |
| local parameters | not sampled (with_locals False) | not sampled | same |
| points | 12 (unit, model, wide x 4), t = 0, no targeted points | 12, t = 0 | same generator, different draws |
| symbol mapping | TORUS engine's own symbols (side T) | declared map Julia symbol <-> SBML id; an unmapped symbol makes L3-F PARTIAL | different by design |
| units | model_value: concentration, or amount for hasOnlySubstanceUnits; RoadRunner '[s]' keys | the same functions | same |
| reference evaluation | libRoadRunner and COPASI; set values read back and checked (L1-A) | the same two classes; no read-back check | partly different |
| derivative scale | deriv_scales from R1's rates (or R2, H, T in that order) | deriv_scales from each reference's own rates | slightly different |
| tolerance | pass <= 1e-9 s; band <= 1e-6 s re-evaluated at 50 digits on side T | pass <= 1e-9 s; band counted as bad, no re-evaluation | L3-F stricter |
| verdict rule | FAIL only when T disagrees with both references and the references agree; UNRESOLVED when the references disagree | FAIL on any bad comparison; no reference-agreement condition | different |
| recorded evidence | counts per block and pair, up to 12 examples, worst relative difference | ok and bad counts only; no configuration, value or example | L3-F evidence insufficient to reconstruct any failing point |

| L3-F outcome by model property | Instances | Models |
|---|---|---|
| PASS \| no such parameter | 441 | 139 |
| FAIL \| model has a global exponent parameter that L3-F samples and the comparator holds fixed | 41 | 13 |
| FAIL \| no such parameter | 3 | 1 |

Status: candidate mechanism, not numerically confirmed. Every L3-F failure outside BIOMD 966 (41 instances, 13 models) is in a model with a global exponent parameter that L3-F perturbs while the comparator and TORUS hold it fixed; no passing instance has one. Confirming it needs the failing points re-evaluated with that parameter held, which D11 does not authorise. BIOMD 966 stays unresolved: its references disagree in Layer 1.

## 4. D3: historical outcomes joined by instance [S]

Sources (sha256): `bm3_comparison.json` `17f8428b…`, `bm2b_comparison.json` `2a16bf84…`, `bm3_sijl/sijl_results.tsv` `a2ec3ac8…`, `bm2b_sijl/sijl_results.tsv` `ef996036…`, `bm3_sijl/predictions.json` `b1c705bc…`.

| BM3 B2 (149 models) by today's stratum | Models |
|---|---|
| equal \| no FAIL block | 107 |
| equal \| L3-F FAIL only (configuration non-correspondence candidate) | 14 |
| exception \| no FAIL block | 25 |
| equal \| L3-D FAIL only (harness parser) | 1 |
| equal \| L3-E FAIL (comparator system not TORUS side T) | 2 |
| not evaluable \| not completed today | 1 |

| BM3 B1 (447 historical completed runs) by stratum | Runs |
|---|---|
| no FAIL block | 396 |
| L3-F FAIL only (configuration non-correspondence candidate) | 42 |
| L3-D FAIL only (harness parser) | 3 |
| L3-E FAIL (comparator system not TORUS side T) | 6 |

| BM2-B (42 instances): historical result, today's stratum | Instances |
|---|---|
| ok \| no FAIL block | 35 |
| no result \| not completed today | 4 |
| no result \| no FAIL block | 1 |
| ok \| L3-F FAIL only (configuration non-correspondence candidate) | 2 |

- BIOMD 716/717 are B2 "equal", not among the 25 exceptions; their historical runs are ok in S_rel, S_panel and S_abs with 0 contradictions. Their six instances entered B1's 447 and B2's 124 without testing TORUS's model (L3-E).
- All 25 B2 exceptions fall in the no-FAIL stratum (75 instances PASS/PASS). The B2 failure stands on inputs that Layer 3 found equal to TORUS's system.
- BM2-B: 37 historical ok runs correspond to 37 runs completed today (35 no FAIL, 2 L3-F only, BIOMD 98). The 38th system constructed today is BIOMD 76 abs, historically "no result". 4 were not completed today (BIOMD 12 crashes, 863 time limits). The 38 constructed and 37 historical runs are different sets and are not pooled.

## 5. D4: retention classes for both contracts and all regimes [S]

From the endpoint payload intervals `pi_common.h = [lower, upper]` and `pi_common.g`. R = 1 certain reproduces the frozen R classes.

| Contract, regime | P1: certain nonzero / undecided / certain zero / undefined / missing | P4: certain nonzero / undecided / certain zero / missing or not established | P4: full certain / partial certain / zero / undecided R |
|---|---|---|---|
| (a) O-alg/O-rel | 562 / 16 / 3 / 44 / 1 | 50 / 16 / 3 / 1 | 37 / 12 / 3 / 17 |
| (a) O-abs | 254 / 7 / 3 / 361 / 1 | 27 / 7 / 3 / 1 | 18 / 8 / 3 / 8 |
| (b) O-alg/O-rel | 561 / 17 / 3 / 44 / 1 | 50 / 17 / 3 / 1 | 37 / 12 / 3 / 18 |
| (b) O-abs | 254 / 7 / 3 / 361 / 1 | 28 / 7 / 3 / 1 | 19 / 8 / 3 / 8 |

Reading for the 93% and 42% figures (582/626 and 264/626, historical relaxed experiment): under K-IA(a) at least one parameter-acting direction survives for certain in 562/626 models (O-rel) and 254/626 (O-abs); survival is undecided in 16 and 7; every parameter-acting direction is lost for certain in 3 and 3; BIOMD 784 is missing. Full retention (R = 1 certain) holds in 549 and 245.

## 6. D5: P4 retention against Layer 1, manifest and execution strata [S]

The full cross-tabulations per contract and regime are in `D4_D5_RETENTION_AND_STRATA.json` (key `D5`). Three facts matter for the manuscript:

- BIOMD 608 (Layer 1 FAIL on rule targets) is in P4 only under contract (b).
- L1-H is PARTIAL for every model with initial assignments: no frozen component forms L1-H for a cohort model: the harness specification v0.3 §3.4 requires a libSBML-only evaluation of the assignment formula, and the frozen harness formed it only against hand-typed fixture formulas. No P4 model therefore has a Layer 1 check of its constrained configurations.
- Under (a) O-alg/O-rel every P4 model with a computed endpoint completed column A; the one missing model is BIOMD 784 (execution failure). Manifest INCONSISTENT rows among P4 models are all checker defects by section 2.

## 7. Where execution would be needed (not done)

| Open item | Missing evidence | Would need |
|---|---|---|
| L3-F candidate mechanism (13 models) | Values at the failing points with global exponent parameters held at model values | Re-evaluation under a separately approved diagnostic protocol |
| BIOMD 966 | Which reference is right | Reference adjudication beyond Layer 1 |
| L1-H for P4 models | A libSBML-only evaluation of each initial-assignment formula (spec v0.3 §3.4) | A new harness component and its qualification |
| BIOMD 784 endpoint | Any L2-C record | A rerun, not authorised |
| D1 reclassification | None for the conclusion; acceptance only | Owner and reviewer decision |

## 8. Manuscript claim-revision plan (no edits made)

Positioning stays as fixed on 1 December and 12 December: a computational and empirical paper with limited established mathematical novelty; the Anguelova 2012 criterion credited to Anguelova; H1 always beside H2; the initial-assignment endpoint presented as a modelling-contract robustness audit. NQ1 returned a negative novelty finding, so no new method claim enters the paper.

| # | Claim as it stands | Evidence now | Revision | Blocked by |
|---|---|---|---|---|
| 1 | 93% (582/626) and 42% (264/626) of models keep a parameter-acting symmetry | Census of the historical relaxed experiment; initial assignments ignored | State them as relaxed-experiment counts; put the K-IA(a) survival counts of section 5 beside them, labelled supplementary | Owner approval of supplementary numbers |
| 2 | Retention under initial assignments | R = 1 certain in 549/626 (O-rel) | Distinguish full retention (549) from survival of any parameter-acting direction (562); report undecided and zero cases | none |
| 3 | Effects of initial assignments | Informative only where a model has an in-scope assignment and a nonzero baseline (P4: 69 under (a) O-rel, 70 under (b), plus 784 missing) | Report P4 as the population for IA effects; P1 fractions dilute them | none |
| 4 | IA endpoint as validated | S1–S6 author-checked only; no independent comparator for L2-C; L1-H not formed for any cohort model | Call it a modelling-contract robustness audit; say that L2-C has no independent validation and that no P4 model has a Layer 1 check of its constrained configurations | none |
| 5 | Weighted homogeneity, orbit arguments, subspace bounds | Classical (S2 weighted homogeneity of rational maps; S5, S6 standard orbit argument) | Present as tools, not contributions | none |
| 6 | BM3 B1 agreement (447) and B2 equality (124 of 149) | 716/717 inputs are not TORUS's system; B2 exceptions all on faithful inputs | Stratify B1 and B2 by input fidelity; exclude 716/717's six instances from any validation statement; B2 primary endpoint stays failed | none |
| 7 | Manifest discrepancies (row 4, 110 models) | All 346 rows are harness lookup defects by static inspection | Report the frozen verdicts and, separately, the D1 finding that they measure a checker defect, not contract violations | Acceptance of D1 |
| 8 | L3-F failures (44) | Configuration non-correspondence is a candidate mechanism for 41; 966 unresolved; 296 parser | Report as recorded, with the candidate mechanism marked unconfirmed | Re-evaluation if confirmation is wanted |
| 9 | ODE-level completeness (item 3) | 482/487 rational models equal; 4 exact gaps; 239 unresolved | Keep as an empirical check credited to Hubert and Labahn's method; no certificate or reuse claim | none |
| 10 | Excluded claims | — | No claim of complete identifiability, universal SBML fidelity, exact optimal selection, independent validation of L2-C, or methodological superiority | none |

## 9. Files

| File | sha256 |
|---|---|
| `D1_FIXED_PARAMETER_RECONCILIATION.json` | `194ef5c524c03f850f3fa2bb4aa59acb25563ec23b32ff869e5946c94184bff2` |
| `D2_LAYER1_L3F_CORRESPONDENCE.json` | `7acda3dc0af42d6b070cbac18189e7b921b50cd451d1ca13354d6f05c26a1dea` |
| `D3_HISTORICAL_JOIN.json` | `d4838d2a764ed3daf9850ced9c5acc5b5f22aa7214395bf087648892b4b3ad7a` |
| `D4_D5_RETENTION_AND_STRATA.json` | `c515ad70fd0db5f9f4c749025c3958421837523d29518b1354858c6902399224` |
| `SOURCE_EXCERPTS_D11.md` | `d3b0df7d8e0fd60b05018f69b68c8caa8be952cfb98bfb29ccbb887b2fc4c6c5` |
| `static_exponent_reader.py` | `bd6554293fc190f9e890e2b1e70af0be99f7ffbe764f09fad2aa99c6fbd05af3` |
