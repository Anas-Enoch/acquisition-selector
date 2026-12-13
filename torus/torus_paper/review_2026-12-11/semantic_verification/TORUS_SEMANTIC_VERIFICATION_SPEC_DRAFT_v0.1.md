# TORUS — independent SBML semantic verification: specification, DRAFT v0.1

Status: **draft, not frozen, nothing implemented, nothing run.** Written 11 December 2026 in answer to the directive
"Independent SBML Semantic Verification". It is an adversarial correctness check of existing results, not an
advancement experiment. It adds no manuscript claim. Patches 11–13, CA-1 v1.0, the engines and every frozen record are
untouched, and a failure here changes none of them automatically.

Inputs read to write this draft (read-only): engine `biomodels_torus_v4_5.py` (`7cf19f2b…`), functions `ast2sym`,
`load`, `fix_exponents`, `algebra`, `ode_matrix`, `parse_check`; `lie/bm3/bm3.py` (`generate`, `cohort`);
`ode_scaling.py` (function list only); one BM3 input file (`bm3_sijl/BIOMD0000000003_S_abs.jl`); the manuscript after
patch 13. Feasibility: a dry-run install only (`pip install --dry-run`), no package installed, no model evaluated.

## 0. The question, and what it cannot answer

**Question.** Do the dynamical systems that TORUS analyses, and the systems and observation functions handed to
StructuralIdentifiability.jl, equal the systems the SBML files define, under the manuscript's modelling contract?

**Can this verification detect a translation error shared by TORUS and all downstream comparators?**

- **Yes**, when the error changes the numerical value of a reaction rate or of a species derivative at a sampled
  point. Every comparator downstream of TORUS (exact census, ODE-level comparison, BM2-B and BM3 inputs) takes its
  model from the engine's `load()`; the references proposed here do not.
- **No**, in four cases, which stay open whatever the outcome:
  1. **Contract choices that are not SBML semantics.** Which symbols are unknown, that compartment sizes are known,
     that exponent parameters are fixed, that parameters tied by an initial assignment are treated as independent.
     These change the identifiability problem without changing any right-hand side. Section 3, block C7, counts them;
     it cannot judge them.
  2. **Faults in libSBML's reading of a file**, if both reference engines embed libSBML (to be confirmed in the
     dependency audit, Section 2). Only the stoichiometry has a libSBML-free check (the raw-XML reader of exact census
     v0.2).
  3. **Errors invisible on the sampled set**: positive values only, finitely many points, two time values.
  4. **Comparators outside the listed inputs**, for example the kernel oracle of the advancement pilot (not in scope
     unless the owner adds it, decision D12).

Numerical agreement is evidence of semantic consistency. It is not proof of functional equality.

## 1. Proposed architecture

Four evaluators of the same quantities at the same points, plus two structural audits.

| Id | Evaluator | Reads | Role |
| --- | --- | --- | --- |
| T | TORUS: `load()` and `fix_exponents()` of the frozen engine, rates `v_r`, assembly as in `ode_matrix` | SBML file through the engine | the object under test |
| R1 | libRoadRunner 2.12.0 | the original SBML file | independent reference |
| R2 | COPASI 4.49 (python-copasi) | the original SBML file | second independent reference |
| J | the `.jl` input files, read by a new parser of the `@ODEmodel` block and evaluated in exact rational arithmetic | `bm3_sijl/*.jl`, `bm2b_sijl/*.jl` as run | the systems StructuralIdentifiability.jl actually received |
| X | raw-XML stoichiometry reader of exact census v0.2 (existing, `b556a3df…`) | the SBML file, no libSBML | stoichiometric coefficients |

The harness calls TORUS code only to obtain side T. Sides R1, R2, J and X contain no TORUS code.

The engine is imported by hash: v4.4 (`21131e7b…`) for the 626-model census of record, v4.5 (`7cf19f2b…`) for the 625.
A preliminary check establishes that the two loaders return identical symbolic models for every file both analyse.

## 2. Independence and dependency audit

**What existing checks already cover** (not to be presented as absent):

| Layer | Existing check | What it does not cover |
| --- | --- | --- |
| MathML to SymPy, function definitions, local-parameter scope | gate 4 (`parse_check`): each kinetic law against libSBML's evaluator, three points, 626 models, largest difference 2.1e-8 | Time is fixed at 0, so explicit time dependence is compared at one instant. Assignment rules are inlined on the reference side by a loop in the engine file itself, so rule substitution is checked against a sibling implementation, not an independent one. A point where either side raises or is non-finite is skipped; only the number compared is recorded. |
| Stoichiometric sums | R3 (raw XML, 625 of 625) and the R4 guard (162,799 pairs) | Which species get an equation; the volume factor. |
| Scaling algebra | exact census v0.1 and v0.2; ODE-level comparison (474 exact) | All start from `load()`. |

**Semantic transformations with no independent check so far** (from the code):

1. Assembly of the species derivative: sum over reactions, division by the compartment size (`ode_matrix`).
2. Amount against concentration: a species with `hasOnlySubstanceUnits` is given volume 1; others are divided by the
   compartment size.
3. Compartment size unset: the engine uses 1.0.
4. The set of dynamic species: not boundary, not constant, and either changed by a reaction or appearing in a law.
   A floating species that no reaction changes but that appears in a law becomes a state with derivative zero.
5. Boundary and constant species as parameters.
6. Assignment-rule substitution, including chains and rules that target boundary species.
7. Initial assignments: the engine applies libSBML's `expandInitialAssignments`, then treats the targets as free.
8. Local against global parameter resolution in Level 2 and Level 3.
9. Explicit time dependence away from t = 0.
10. Removal of reactions that change no dynamic species, and substitution of model values for exponent parameters.
11. The BM2-B and BM3 exports: renaming, exact-rational coefficients, compartment substitution, output equations.

**Dependencies to state, not hide.** T, R1 and R2 may all parse with libSBML (to be confirmed from each engine's
documentation before freezing). That is shared dependence on a standards parser, not on TORUS's translation. R1 and R2
share no translation code with each other or with TORUS. The parser for J is new code; the name mapping from `.jl`
symbols back to SBML identifiers is rebuilt from the documented naming rule and must be unique, otherwise the file is
reported as unmapped.

## 3. Semantic coverage matrix

| Block | Quantity compared | Sides | Kind |
| --- | --- | --- | --- |
| C1 | every reaction rate `v_r` | T, R1, R2 | numerical |
| C2 | every species derivative, as a concentration rate for ordinary species and an amount rate for `hasOnlySubstanceUnits` species | T, R1, R2 | numerical |
| C3 | right-hand sides in the `.jl` files | J against R1 and R2 (numerical); J against T (exact, same family, reported separately) | numerical and exact |
| C4 | sets: states, boundary species, constants, parameters, compartments; states and parameters declared in each `.jl` file | T, R1, R2, J | exact set equality |
| C5 | observation functions in each `.jl` file: `y = x_i` or `y = c_i x_i` for the species the scenario names; BM3 panel equal to the recorded panel | J against the frozen protocol text and records | exact |
| C6 | support audit over all 1058 files: a new libSBML-only scan lists events, rules, piecewise, delay, variable compartments, conversion factors and the other excluded constructs; compared with the engine's status and skip reason | new scan against engine records | exact |
| C7 | contract audit, counts only: per analysed model, initial assignments whose target appears in a kinetic law; unset or zero compartment sizes; compartments of dimension 0; non-constant parameters without a rule; `hasOnlySubstanceUnits` species; floating species unchanged by any reaction but used in a law; local parameters that shadow a global; use of `avogadro`; exponent parameters fixed | new scan | descriptive, no verdict |

C7 separates the manuscript's intentional modelling contract from SBML semantics. A difference that a documented
contract item explains is recorded as such and is not an implementation defect. A contract item the manuscript does
not document is listed for the owner; this specification proposes no manuscript text.

## 4. Cohorts

- **Stage A, fixtures.** Small hand-written SBML files, one per transformation in Section 2 (list of 11) and per
  SBML level used in the cohort, each with a hand-derived expected right-hand side. Plus **mutation tests**: side T
  is deliberately corrupted in turn (volume factor dropped; `hasOnlySubstanceUnits` flipped; a boundary species made
  dynamic; a rule left unsubstituted; local and global parameter swapped; a stoichiometric sign flipped; time frozen
  at 0) and the harness must flag each. A harness that does not flag a mutation is not used on real models.
- **Stage B, BM3.** The 150 BM3 models and their 450 input files, including the 25 models of the B2 failure.
  Proposed addition (decision D5): the BM2-B cohort and the input files of its 42 planned runs.
- **Stage C, census.** The 626 models of the census of record with the v4.4 loader, and the 625 of the v4.5 cohort
  with the v4.5 loader, reported separately. BIOMD 579 is in the first and not in the second. Checking its
  translation does not touch its acceptance status: R1 stays failed.

Exclusions fixed in advance: none. A model that a reference engine cannot load is reported as "not verified by that
engine", never as agreement.

## 5. Protocol

**Points.** Per model, 12 points from a generator seeded with SHA-256 of the file name and the run seed 20261212:
four from each of the engine's three families (unit scale, model scale, wide scale). All sampled values are positive.

**What varies.** Every floating and boundary species value and every global parameter. Compartment sizes stay at
model values in pass P1. Exponent parameters stay at the model values the engine fixed. Quantities set by assignment
rules are never set; they are computed by each side.

**Pass P2, local parameters.** If Stage A shows that a reference engine cannot set a local parameter by identifier,
local parameters are promoted with libSBML's standard converter on a copy of the file, for the reference sides only.

**Pass P3, compartment sizes.** Each compartment size attribute is multiplied by 0.5 and by 3 in a copy of the file,
by a text-level edit, and all sides reload the copy. Without this pass a wrong volume factor is invisible wherever
the size is 1.

**Time.** For the 28 models with explicit time dependence: t = 0 and one sampled t > 0 at every point. Others: one t.

**Tolerances.**

- Reaction rate: |a − b| ≤ 1e-9 · max(|a|, |b|).
- Species derivative: |a − b| ≤ 1e-9 · S_i, where S_i is the sum over reactions of |N_ir v_r| / V_i computed from the
  reference. Scaling by S_i, not by the derivative, keeps cancellation between reactions from producing false alarms.
- Between 1e-9 and 1e-6: recorded as "numerical", listed, and re-evaluated on side T at 50 digits.
- Above 1e-6: a discrepancy.

**Non-finite values.** A point where any side is non-finite is recorded with the side that failed. Up to 12
replacement points come from the same stream. A model with fewer than 8 finite points is "unevaluable" and listed.
No point and no model is dropped silently.

**When exact comparison is required.** C3 (J against T), C4, C5 and C6 are exact. Any model with a "numerical" or
discrepant C1 or C2 result is re-examined symbolically, reaction by reaction, against the SBML text.

## 6. Acceptance and failure criteria (proposed, to be fixed before any code)

- **Stage A passes** if every fixture gives its expected verdict and every mutation is flagged.
- **Stages B and C pass** if there is no discrepancy that remains unexplained after diagnosis, no "reference
  disagreement" (R1 and R2 differ beyond tolerance) left unresolved, and C4, C5, C6 hold exactly.
- Each discrepancy is classified: documented contract difference; reference-engine limitation; TORUS translation
  defect; export defect; unresolved. The last three are reported before anything else.
- Ledger entry per discrepancy: model and equation; original SBML expression; reference evaluation; TORUS
  expression; `.jl` expression where applicable; numerical or symbolic difference; which existing results depend on
  it (census dimensions and floors, BM2-B, BM3 Part A and Part B).
- No manuscript or engine change follows from a failure without the owner's decision.

## 7. Expected cost

[Estimate, not measured.] Stage A: minutes. Stages B and C: under one hour on the two-core cloud machine, dominated
by compiling each model in the reference engines (three loads per model with pass P3) and by evaluating the largest
symbolic laws on side T. The `.jl` parser and the audits C4 to C7 take seconds per model. Files to bring from the
Mac: about 500 `.jl` inputs (450 for BM3, the rest for BM2-B), a few kilobytes each. The dry run reports that libRoadRunner 2.12.0 and python-copasi 4.49
would install under the cloud workspace's Python 3.13; neither is present on the Mac.

## 8. Known limitations

Those of Section 0, and: the reference engines may themselves deviate from the SBML specification, which is why two
are proposed and why their disagreement is a reported class; branch-dependent laws (`max`, `min`, `abs`) are compared
only on the branches the points reach; the mutation list tests the harness against the errors we thought of.

## 9. Decisions for the owner

| # | Decision | Proposal |
| --- | --- | --- |
| D1 | Reference engines | libRoadRunner and COPASI, both |
| D2 | Where it runs | cloud workspace; records copied into `github.pathway` with hashes |
| D3 | Tolerances | 1e-9 pass, 1e-6 discrepancy, as in Section 5 |
| D4 | Points per model | 12, plus replacements |
| D5 | Add BM2-B's models and input files to Stage B | yes |
| D6 | Pass P3 (compartment sizes perturbed in a copy) | yes |
| D7 | Pass P2 through libSBML's local-parameter converter if needed | yes, reference sides only |
| D8 | Block C7 in scope, counts only | yes |
| D9 | Mutation list of Stage A | the seven named; add others before freezing |
| D10 | Also evaluate the `.jl` files inside Julia on the Mac, in addition to the new parser | no, unless the parser leaves a file unmapped |
| D11 | Name, version and folder | `semantic_verification/`, v1.0 at freeze |
| D12 | Kernel-oracle inputs of the advancement pilot in scope | no |

Nothing above is implemented, executed or frozen.
