# TORUS — semantic verification: specification, DRAFT v0.2

Status: **draft, not frozen. Nothing installed, implemented or run.** Written 11 December 2026 in answer to the
revision directive of 21:39. It replaces nothing: draft v0.1 (`4d0a847f…`) stays as its own record. CA-1 v1.0,
patches 11–13, the 626-model census of record, the failed acceptance check R1 and every existing record are
untouched, and no outcome of this verification changes the manuscript or an engine without the owner's decision.

Purpose: to establish whether TORUS faithfully analyses its declared mathematical problem, and where that problem
differs from the one the SBML file states. It is not designed to show that TORUS is correct.

Read to write this draft (read-only): the engine's `load`, `fix_exponents`, `algebra`, `ode_matrix`, `parse_check`;
`bm3.py` (`cohort`, `generate`); the listing of `bm3_sijl/`, `lie/bm2/bm2b_sijl/` and their manifests on the Mac; two
input files; the manuscript after patch 13.

## Change ledger against v0.1

| # | v0.1 | v0.2 | Directive item |
| --- | --- | --- | --- |
| 1 | One list of comparison blocks | Three layers, each with its own claim and verdict (Part I) | R1 |
| 2 | C7: counts only, no verdict | Per-model, per-symbol contract manifest with verdicts (Part III), plus a test of whether relaxed constraints are compatible with the detected algebra (block L2-C, owner decision E1) | R2 |
| 3 | One fixture list | Two contract fixtures added: the directive's (`F-IA1`) and one in which the relaxation makes a TORUS certificate false for the constrained model (`F-IA2`) | R2 |
| 4 | "Pass if nothing unexplained remains"; unevaluable models only listed | Five verdicts per model and block; coverage rules fixed in advance; a stage passes only at full coverage; no waiver after the fact (Part V) | R3 |
| 5 | Set values, compare | Readback of every configuration from every evaluator before any comparison; assignment-rule values compared as their own block | R4 |
| 6 | Positive points, t = 0 and one t > 0 | Unchanged for cohort models as a diagnostic; fixtures add zero, signed and branch-straddling points and four times | R4 |
| 7 | Compartment sizes perturbed in every model | Only valid compartments; unset, zero and zero-dimensional ones excluded and recorded | R4 |
| 8 | Local parameters promoted if needed | Promotion used only after an equivalence check on the same model; otherwise that pass is not covered | R4, D7 |
| 9 | Relative tolerance on rates | Relative plus a scale-aware absolute term; three-way arbitration; high precision used only to bound side T's own rounding | R4, D3 |
| 10 | Removed reactions not addressed | Checked against the raw-XML stoichiometry | R4 |
| 11 | New parser of the `.jl` files; Julia only if the parser fails | Parser kept; in addition the model as constructed by StructuralIdentifiability.jl is extracted in Julia, without any identifiability run | R5, D10 |
| 12 | "Exact" used loosely | Symbolic equality of rational functions distinguished from exact evaluation at finitely many points | R5 |
| 13 | Non-rational inputs not addressed | Separate procedure, with a narrower claim | R5 |
| 14 | Provenance of input files assumed | Planned, executed and completed runs inventoried against manifests and freeze hashes | R5 |
| 15 | Seven mutations | Fifteen, each with an expected block and verdict | R6 |
| 16 | One protocol | Fixture qualification (Part VI) separated from the cohort protocol (Part VII), each needing its own authorisation | R8 |
| 17 | Kernel oracle "not in scope" | Excluded, and its unverified status stated as a limitation | D12 |

## Part I. Three layers, three claims

| Layer | Question | What a pass would license | What it would not license |
| --- | --- | --- | --- |
| L1 dynamical semantics | Does TORUS reconstruct the dynamics the SBML file defines? | "Rates and derivatives agree with two independent engines at the tested configurations, in the models covered." | Equality as functions; correctness of the identifiability problem. |
| L2 identifiability contract | Does TORUS analyse the unknowns, known quantities and constraints that the manuscript declares, and where does that depart from the SBML file? | "Every symbol's treatment is declared in the manuscript and implemented consistently", or a list of the symbols for which it is not. | That the contract is biologically appropriate. |
| L3 comparator export | Did StructuralIdentifiability.jl receive the same mathematical problem that TORUS analysed? | "States, parameters, outputs and right-hand sides of the constructed models equal TORUS's, symbolically, for the files covered." | Anything about the tool's verdicts. |

Equality of right-hand sides is a statement in L1 and L3. It is never read as equality of identifiability problems;
that is L2.

**Why L2 can matter more than L1.** Take `dx/dt = p1 − p2·x` with a relative output `y = c·x`. With `p1` and `p2`
independent, the scaling `x → λx, p1 → λp1, c → c/λ` leaves the output unchanged, so `p1` is not identifiable, and
TORUS certifies this. If the SBML file carries the initial assignment `p2 = 2·p1`, the model is
`dx/dt = p1·(1 − 2x)`, the scaling no longer respects the relation, and `p1` is fixed by the decay rate `2·p1` (for
`x(0) ≠ 1/2`). The derivative evaluations of the two models agree at every common admissible point. The certificate
is true for the relaxed problem and false for the constrained one. The engine applies libSBML's
`expandInitialAssignments` and then treats every target as free, so it analyses the relaxed problem. Whether any model
of the census is affected is not known; nothing has been counted.

## Part II. Layer 1 — dynamical semantics

Evaluators as in v0.1: T (frozen engine, by hash), R1 (libRoadRunner), R2 (COPASI), X (raw-XML stoichiometry reader
of exact census v0.2). The harness uses TORUS code only for side T.

| Block | Comparison | Kind |
| --- | --- | --- |
| L1-A | Configuration readback: after values are set, every species value, parameter, compartment size and the time are read back from each evaluator and must equal the intended configuration | exact up to 1e-15 relative |
| L1-B | Assignment-rule targets: the value each reference reports for every rule target, against side T's substituted expression, after the rule's dependencies were changed | numerical |
| L1-C | Reaction rate of every reaction TORUS keeps | numerical |
| L1-D | Derivative of every state, as a concentration rate for ordinary species and an amount rate for `hasOnlySubstanceUnits` species | numerical |
| L1-E | Sets: states, boundary species, constant species, compartments | exact |
| L1-F | Reactions TORUS removed: each must have zero net stoichiometry on every species that is neither boundary nor constant, by reader X | exact |
| L1-G | Support audit over all 1058 files: a new libSBML-only scan of excluded constructs against the engine's status and skip reason | exact |

**Configurations.** A point that fails L1-A in an evaluator is a "configuration mismatch" for that evaluator and is
not compared there. Two evaluators that disagree may simply not be evaluating the same configuration; L1-A exists to
rule that out before any derivative is read.

**Cohort points (diagnostic).** 12 points per model, positive values, three families, seeded from the file name and
the run seed, as in v0.1. For the 28 time-dependent models: t = 0 and two sampled t > 0.

**Fixture points (targeted).** In addition to the 12: admissible zeros; signed parameter values where the law stays
defined; points on both sides of every `max`, `min` and `abs` branch; four times (0, 0.3, 1.7, 12.5).

**Compartment pass.** A compartment is perturbed (size × 0.5 and × 3, in a copy of the file) only if it is constant,
has a set size greater than zero, has nonzero spatial dimension and is not the target of an initial assignment or
rule. Species values are set after loading, in the quantity TORUS uses, so the perturbation does not change the
intended configuration. Compartments outside this rule are not perturbed, and the model is marked "volume factor not
tested" for them.

**Unset, zero and zero-dimensional compartments.** The engine takes an unset size as 1.0. Such models are compared
with the references as loaded; if a reference rejects the file or assumes another value, the block is NOT APPLICABLE
for that reference and the item goes to the contract manifest (Part III).

**Local parameters.** If a reference cannot set a local parameter by identifier, a copy with promoted local
parameters is used, but only after an equivalence check: on the same reference, at model values and at three points,
the promoted copy and the original give equal rates, and the identifier mapping is one to one. If the check fails,
local parameters stay at model values and the model is PARTIAL for that pass.

**Tolerances.** With `m = max(|a|, |b|)`:

- Rate: `|a − b| ≤ 1e-9·m + 1e-12·R`, where R is the median of the nonzero `|v_r|` of that model at that point.
- Derivative: `|a − b| ≤ 1e-9·S_i + 1e-12·S`, where `S_i = Σ_r |N_ir v_r| / V_i` and S is the median of the nonzero
  `S_i`, both from the larger of the two sides.
- Between these bounds and 1e-6 (relative to the same scales): "numerical band". Above: discrepancy.

**Arbitration.** A difference is attributed only by agreement of independent evaluators:

| Pattern | Reading |
| --- | --- |
| R1 and R2 agree, T differs | presumptive TORUS defect; symbolic diagnosis against the SBML text |
| T and one reference agree, the other differs | presumptive limitation of that reference; stays UNRESOLVED until explained |
| all three differ, or only one reference could evaluate | UNRESOLVED |

Evaluating side T at 50 digits is used for one purpose: to decide whether a difference in the numerical band is
rounding in T's own double-precision evaluation. It says nothing about which side is right.

## Part III. Layer 2 — identifiability contract manifest

**Declared contract, as read from the manuscript after patch 13** (owner decision E4: is this reading accepted?):

| # | Provision | Where |
| --- | --- | --- |
| K1 | Function definitions expanded; assignment rules substituted; local parameters distinct from global ones | Sect. 2.1 |
| K2 | States are the dynamic species; `dx_i/dt = (1/V_i) Σ N_ir v_r`, with `V_i = 1` for species in amount units | Sect. 2.1, Eq. (1) |
| K3 | Reactions that change no dynamic species are removed | Sect. 2.1 |
| K4 | Exponent parameters are fixed at their model values | Sect. 2.1 |
| K5 | Compartment volumes and the time unit are known | Sect. 2.1 |
| K6 | Every parameter, boundary-species value and initial state is unknown | Sect. 2.1 |
| K7 | Excluded constructs (events, rate and algebraic rules, and the rest of the list) | Sect. 2.1, Table 2 |
| K8 | Comparator: unknown parameters are all non-compartment symbols in the kinetic laws; compartment sizes known; exponents fixed; all initial conditions unknown | Sect. 4.7 |
| K9 | Comparator outputs: `y_i = c_i x_i` with an unknown scale per species (relative); `y_i = x_i` (absolute); BM3 panel absolute, the rest relative | Sects. 4.7, 4.8 |

**Manifest.** One row per symbol of each analysed model:

| Field | Content | Source |
| --- | --- | --- |
| SBML role | species, parameter, local parameter, compartment, with `constant`, `boundaryCondition`, `hasOnlySubstanceUnits`, value set or unset | new libSBML-only reader |
| SBML constraint | none; assignment rule; initial assignment, with the symbols it depends on | same reader, before any conversion |
| TORUS role | state; free parameter; known constant; fixed number; substituted expression; absent | engine `kinds`, `dyn`, `fixed_exponent_params`, unknowns of `algebra` |
| Initial-condition status | unknown or known, for states | engine; comparator call |
| Comparator role, per input file | state; unknown parameter; output gain; inlined number; absent | Julia-side extraction (Part IV) |
| Transformation | preserved; relaxed; substituted; fixed; dropped | derived from the three roles |
| Provision | K1–K9, or none | table above |
| Verdict | CONFORMING (declared and implemented as declared); UNDOCUMENTED (implemented consistently, no provision); INCONSISTENT (TORUS and comparator roles differ, or the implementation contradicts a provision) | rule below |

Verdict rule: INCONSISTENT if the TORUS role and any comparator role differ in a way K8 and K9 do not prescribe, or
if a role contradicts its provision. Otherwise UNDOCUMENTED if the transformation is not "preserved" and has no
provision. Otherwise CONFORMING. The manifest does not judge whether the contract is biologically appropriate.

**Expected from reading the code (to be confirmed, not results):** the following treatments have no provision in
K1–K9 and would be UNDOCUMENTED wherever they occur: initial assignments evaluated and then relaxed; an unset
compartment size taken as 1.0; a floating species that no reaction changes but that appears in a law, kept as a state
with derivative zero; a constant non-boundary species treated as a parameter; the Avogadro constant as a number.

**Block L2-C, consequence of relaxed constraints (owner decision E1).** For every initial assignment whose target and
dependencies are symbols TORUS treats as unknown, test whether each direction of the detected algebra leaves the
assignment relation invariant, with the same weight calculus the engine applies to assignment rules. Report, per
model and regime: no such assignment; all compatible; or the number of detected directions, and of parameter-acting
directions, that the relation removes. A model in the last class has census figures that describe the relaxed problem
only. This block uses TORUS's calculus and is a TORUS-side diagnostic, not an independent check.

## Part IV. Layer 3 — comparator export

**Provenance inventory (first step, read-only).** For every input file: planned (listed in the manifest), executed
(a log or result row exists), completed (a verdict exists). Known so far: BM3 has 450 files, 450 manifest lines, one
freeze hash over the 450 files (`be072758…`), and result rows for 450 model–scenario pairs. The BM2-B folder holds 43
`.jl` files and two more under `local863/`. A search finds 492 calls of the form `assess_identifiability(ode)` across
the BM3 and BM2-B files and no other form by that pattern; the inventory reconciles these counts file by file. No input file contains a decimal literal. Two files
(BIOMD 12, both scenarios) contain a logarithm. The StrikePy inputs for the five non-rational models have not yet
been located as files.

| Block | Comparison | Kind |
| --- | --- | --- |
| L3-A | File identity: each file's hash against the manifest and freeze record | exact |
| L3-B | Parser (new code): states, parameters, outputs and right-hand sides read from the source text | — |
| L3-C | Julia extraction: the `@ODEmodel` block of each file is evaluated in Julia with the recorded tool version; the constructed model's states, parameters, outputs and its numerators and denominators are written out as exact polynomials. No identifiability function is called. | — |
| L3-D | L3-B against L3-C: same sets; right-hand sides and outputs equal as rational functions | symbolic |
| L3-E | L3-C against TORUS's exact rational ODE: equal as rational functions | symbolic, same family as TORUS |
| L3-F | L3-C against R1 and R2 at the Part II points, compartments and exponents at model values | numerical |
| L3-G | Outputs against K9: one output per prescribed species; absolute outputs with no gain; relative outputs each with its own gain, used nowhere else; BM3 panel equal to the recorded panel | exact |
| L3-H | The call line: function and arguments, in particular that no initial condition is declared known | exact |

**Symbolic equality** means: the difference of two rational functions, cross-multiplied and expanded in exact
arithmetic, is the zero polynomial. **Exact evaluation at points** means equality of exact values at finitely many
rational points; it does not prove equality as functions and is not reported as such. L3-D and L3-E are symbolic.

**Non-rational inputs.** The two BIOMD 12 files and the StrikePy inputs cannot be treated as rational functions with
rational coefficients. For them: L3-A, L3-G and L3-H as above; right-hand sides compared numerically with R1 and R2
only. The claim for these files is "numerical agreement at the tested points", and they are reported in a separate
table. If the StrikePy input files cannot be recovered as run, they are PARTIAL.

**If Julia-side extraction is not feasible** (tool version unavailable, or the constructed model cannot be read out),
L3-C, L3-D and L3-F rest on the parser alone and the L3 claim is narrowed to "the source files as read by an
independent parser", stated in those words.

## Part V. Verdicts, coverage and stage criteria

Per model (or file) and block:

| Verdict | Meaning |
| --- | --- |
| PASS | every required comparison of the block was completed and satisfied |
| FAIL | a demonstrated semantic or export defect on the TORUS side |
| PARTIAL | some required comparison was not completed: a reference rejected the file, fewer than 8 finite points, configuration mismatch, a pass not covered, an unmapped symbol, a missing input |
| UNRESOLVED | a disagreement without an established explanation, including disagreement between the two references |
| NOT APPLICABLE | the comparison lies outside the declared contract, for a reason fixed in this specification |

Rules fixed in advance:

1. Reference-engine rejection, unevaluable points, missing inputs and unmapped symbols are never PASS.
2. A numerical block is PASS for a model only with both references, at least 8 finite points each, and readback
   satisfied at each of them.
3. Coverage is reported as a table of counts of the five verdicts for every block, reference engine, cohort and
   pass, with its denominator.
4. **Stage verdict.** PASS only if every in-scope model is PASS or NOT APPLICABLE in every block. One FAIL gives FAIL.
   Otherwise the stage is PARTIAL or UNRESOLVED, and the only permitted statement is the coverage table itself.
5. Layer 2 has no numerical pass. Its stage result is the three counts (CONFORMING, UNDOCUMENTED, INCONSISTENT) by
   provision; any INCONSISTENT is reported before anything else.
6. No criterion is waived, relaxed or reinterpreted after results are seen. A criterion found to be wrong is
   amended in a dated, logged amendment, and the affected results are labelled as obtained before the amendment.

Ledger entry for each FAIL or UNRESOLVED: model and equation; original SBML expression; reference evaluations;
TORUS expression; comparator expression where applicable; numerical or symbolic difference; which existing results
depend on it.

## Part VI. Fixture qualification protocol (separate authorisation)

Purpose: to qualify the harness, fix the open API questions and nothing else. No cohort model is touched.

**Fixtures.** One per transformation of v0.1 Section 2 (eleven), per SBML level present in the cohort, and:
`F-BR` (branches of `max`, `min`, `abs`), `F-T` (time dependence at four times), `F-V0` (unset, zero and
zero-dimensional compartments), `F-AR` (chained assignment rules), `F-IA1` (`dx/dt = −(p1 + p2)x`, `y = x`, with
`p2 = 2·p1`), `F-IA2` (`dx/dt = p1 − p2·x`, relative output, with `p2 = 2·p1`). Each has a hand-derived expected
result for every block.

Expected for `F-IA1`: L1 PASS; manifest row for `p2` "initial assignment, depends on `p1`, relaxed, no provision,
UNDOCUMENTED"; L2-C "compatible" (no parameter-acting direction exists). Expected for `F-IA2`: L1 PASS; same manifest
row; L2-C "one parameter-acting direction removed by the relation".

**Mutations.** Each is applied to one side; the harness must return the stated verdict in the stated block.

| # | Mutation | Block | Expected |
| --- | --- | --- | --- |
| 1 | volume factor dropped | L1-D | FAIL |
| 2 | `hasOnlySubstanceUnits` flipped | L1-D | FAIL |
| 3 | boundary species made dynamic | L1-E | FAIL |
| 4 | assignment rule left unsubstituted | L1-B, L1-C | FAIL |
| 5 | local and global parameter swapped | L1-C | FAIL |
| 6 | stoichiometric sign flipped | L1-D | FAIL |
| 7 | time frozen at 0 | L1-C | FAIL |
| 8 | stale assignment-rule value after a dependency changes | L1-B | FAIL |
| 9 | known parameter made unknown | manifest | INCONSISTENT |
| 10 | unknown parameter fixed | manifest | INCONSISTENT |
| 11 | initial-assignment dependency removed from the SBML-side record | manifest | row changes from "relaxed" to "none": detected as a difference from the fixture's expected manifest |
| 12 | initial condition declared known in the call | L3-H | FAIL |
| 13 | two independent output gains shared | L3-G | FAIL |
| 14 | absolute output made relative | L3-G | FAIL |
| 15 | parameter renamed in the Julia source | L3-D, L3-E | FAIL |

Qualification passes only if every fixture gives its expected result and every mutation its expected verdict. A
harness that fails qualification is not used on cohort models.

## Part VII. Cohort protocol (separate authorisation, after qualification)

- Stage B: the 150 BM3 models with their 450 input files, and the BM2-B models with their input files.
- Stage C: the 626 models of the census of record (v4.4 loader) and the 625 of the v4.5 cohort (v4.5 loader),
  reported separately. BIOMD 579 is in the first only; checking its translation leaves R1 failed.
- The cohort protocol is frozen only after the qualification report, with the API details that qualification fixes.

## Part VIII. Open API questions (to be settled in qualification, not assumed)

1. libRoadRunner and COPASI: how to set and read back species values as concentration and as amount; how each
   reports rates for `hasOnlySubstanceUnits` species; how to set the time; whether local parameters can be addressed;
   whether rule targets are recomputed after a value is set; behaviour on an unset compartment size.
2. Whether each engine embeds libSBML, and which version.
3. StructuralIdentifiability.jl 0.5.34: the names of the fields that hold states, parameters, outputs and equations of
   the object `@ODEmodel` returns, and how to write them out exactly.
4. Where Julia runs: the Mac, by the owner (one command, no network), or a Julia installation in the cloud workspace,
   whose feasibility is not established (owner decision E2).

## Part IX. Cost, limitations, decisions

**Cost** [estimates, not measured]. Qualification: under ten minutes of compute after installation. Cohort, layers 1
and 2: under one hour on the two-core cloud machine. Julia extraction of about 500 models: ten to thirty minutes.

**Limitations.** Numerical agreement is not functional equality. Cohort points are positive and finite in number.
Both references may share libSBML's reading of a file. Block L2-C and block L3-E use TORUS code on one side and are
labelled as such. **The kernel oracle of the advancement pilot is excluded; its inputs remain unverified, and no
result of this verification extends to it.**

**Resolved by the directive:** D1 two engines; D2 cloud, pinned versions, environment recorded; D5 BM2-B included;
D6 valid compartment perturbations; D7 promotion conditional on the equivalence check; D8 manifest with verdicts;
D9 fifteen mutations; D10 Julia-side extraction, subject to feasibility; D11 no freeze; D12 kernel oracle excluded.

**Remaining owner decisions:**

| # | Decision | Proposal |
| --- | --- | --- |
| E1 | Block L2-C (compatibility of relaxed initial assignments with the detected algebra) in scope | yes; it is the only block that says whether the relaxation changes a census figure |
| E2 | Where the Julia extraction runs | on the Mac, by the owner, with a script that calls no identifiability function |
| E3 | Stage rule: PASS only at full coverage | as written in Part V |
| E4 | The reading of the declared contract, K1–K9 | as tabulated |
| E5 | StrikePy inputs in scope | yes, with the narrower numerical claim, PARTIAL if the files as run cannot be recovered |
| E6 | Tolerance constants (1e-9, 1e-12, 1e-6; 8 finite points) | as written |
| E7 | Fixture times and the list of fixtures | as written; additions before qualification is authorised |

Nothing above is installed, implemented, executed or frozen.
