# TORUS — semantic verification: specification, DRAFT v0.3 (amendment to v0.2)

Status: **draft, not frozen. Nothing installed, implemented or run.** Written 11 December 2026 in answer to the
directive of 22:13. The architecture of v0.2 (`0875083f…`) is kept. This record replaces the passages of v0.2 named in
the ledger and leaves every other passage of v0.2 in force. Drafts v0.1 and v0.2 stay as their own records. The
manuscript, the engines, the census, CA-1, patches 11–13 and the failed check R1 are untouched. No cohort model is
executed under this specification until the fixture qualification of Section 7 has been separately authorised, run
and reported.

## 1. Change ledger against v0.2

| # | v0.2 passage | Change | Directive |
| --- | --- | --- | --- |
| 1 | Part III, block L2-C | Replaced by Section 2: compatible subspace `G ker(CG)`, basis-independent, with three statuses | 1 |
| 2 | Part III, block L2-C; Part I | Initial assignments read as constraints on admissible initial configurations (Section 3); mixed known–unknown dependencies included; chains tested jointly | 2 |
| 3 | Part II, cohort and fixture points | Constrained and relaxed configurations separated (Section 3.4) | 2 |
| 4 | Part II, unset compartments; Part IV, Julia fallback | A required comparison that cannot be made is PARTIAL, never NOT APPLICABLE or PASS (Section 4.1) | 3 |
| 5 | Part II, tolerances | Replaced by Section 4.2: one scale per quantity in that quantity's own units; all-zero case defined | 3 |
| 6 | Part II, "numerical band" | Verdict rule defined (Section 4.3) | 3 |
| 7 | Part IV, symbolic equality | Equality as rational functions distinguished from equality of domains (Section 4.4) | 3 |
| 8 | Part VI, mutation 15 | Replaced by three symbol-binding mutations (Section 6) | 3 |
| 9 | Part III, K1–K9 | Bound to exact manuscript wording and file hashes (Section 5) | 3 |
| 10 | Part VI, fixtures | `F-BD` (basis dependence) added, with three further assignment fixtures (Section 7) | 1, 2 |
| 11 | Part IX, E1–E7 | Recorded as decided (Section 8) | 4 |

## 2. Block L2-C, corrected

**What v0.2 got wrong.** It spoke of testing "each direction" and counting "the directions the relation removes".
Applied to basis vectors, that count depends on the basis and can be wrong: with `g = R²` and the relation
`p2 = 2·p1`, neither `(1,0)` nor `(0,1)` is compatible, yet the compatible subspace `{w1 = w2}` has dimension one.

**Formulation.** Let `G` be a basis matrix of the detected algebra, `w = G a`. The initial assignments in scope
(Section 3) give linear conditions on the weights. Some of the symbols they involve are not TORUS unknowns, for
example a parameter that appears only in initial assignments; these get auxiliary weights `u`. Write the conditions
as `C_g w + C_u u = 0`. The compatible subspace is

    g_compatible = { G a : there is u with C_g G a + C_u u = 0 },

and its codimension in `g` is `rank([C_g G | C_u]) − rank(C_u)`. Without auxiliary symbols this is
`g_compatible = G ker(C G)` and the reduction is `rank(C G)`.

**Reported per model and regime:**

1. `d = dim g` and `dim g_compatible`.
2. The reduction `d − dim g_compatible`.
3. The parameter-acting dimensions `rank(π G)` and `rank(π G_c)`, with `G_c` a basis of `g_compatible`. The two
   reductions need not be equal.
4. The parameter-support sets before and after: the parameters moved by some direction of `g`, and by some
   direction of `g_compatible`. A parameter can lose a direction and stay in the support.

**Invariance check.** Every quantity above is recomputed with `G` replaced by `G M` for a fixed invertible integer
matrix `M` and must be identical. This is part of the block, not only of its fixture.

**Three statuses, per model and regime.**

| Status | Condition |
| --- | --- |
| Certified compatible | `g_compatible = g` under conditions that are sufficient for invariance |
| Demonstrated reduction | the conditions used are necessary and sufficient, so `g_compatible` is the exact constraint-preserving part of `g` |
| Unresolved | the conditions are only sufficient and remove something: the true constraint-preserving subspace lies between `g_compatible` and `g`, and its dimension is reported as that interval |

**Where the conditions come from.** For an assignment `target = E(dependencies)`, invariance under a scaling means
that `E` is weighted-homogeneous with the weight of the target. The set of weight vectors for which this holds is a
linear subspace. For a rational `E`, written in lowest terms, the homogeneity conditions on numerator and
denominator are necessary and sufficient, as in the ODE-level comparison of the manuscript (Sect. 4.6). For a
non-rational `E`, the engine's recursive weight calculus gives sufficient conditions only. Failure of the calculus
to certify a direction is never read as incompatibility: it yields "unresolved". A single direction can be shown
incompatible by an exact witness point at which the relation is not preserved; that proves
`dim(true subspace) ≤ d − 1` and nothing more, and it is recorded as a witness, not as a count.

**Standing.** L2-C uses TORUS's algebra `G` and, for non-rational expressions, TORUS's calculus. It is a TORUS-side
diagnostic of what the relaxation changes. It is not an independent check and is labelled so in every table.

## 3. Initial-assignment semantics

**3.1 What an initial assignment constrains.** An SBML initial assignment fixes a value at time zero. It constrains
the admissible initial configurations, the set `M_0 = {(x(0), p) : F(x(0), p) = 0}`. It is not assumed to hold along
the trajectory. A diagonal scaling acts on the whole trajectory, hence on `x(0)` with the weight of `x`, so a detected
symmetry is a symmetry of the constrained model only if it maps `M_0` to itself. For a relation between constant
parameters this is a relation that also holds at all times, because constants do not move. For `p = x(0)` it ties a
constant to an initial state and says nothing about `x(t)`.

**3.2 Classes, recorded per assignment in the manifest.**

| Class | Example | Weight condition |
| --- | --- | --- |
| P–P: parameter from parameters | `p2 = 2·p1` | `w_p2 = weight(E)` |
| S–P: initial state from parameters | `x(0) = p1 / p2` | `w_x = weight(E)` |
| P–S: parameter from an initial state | `p = x(0)` | `w_p = w_x`; no condition at later times |
| Mixed: unknowns and known quantities | `p = V·k` with compartment size `V` | known quantities carry weight zero inside `E` |
| Compartment target | `V = E(…)` | `weight(E) = 0`; if `E` involves unknowns, the compartment is not a known constant and the model is flagged |
| Value-setting: no unknown in `E` | `p = 3`, `p = 2·V` | see 3.3 |
| Chained | `q = 2·p1`, `p2 = q + p1` | all relations imposed jointly, with auxiliary weights for symbols outside the TORUS unknowns |

Weight-zero quantities are those the manuscript declares known: numbers, compartment sizes, time, and exponent
parameters fixed at model values.

**3.3 Value-setting assignments.** An assignment whose expression contains no unknown gives the target a determined
value, exactly as a `value` attribute does. The manuscript's contract treats every parameter value as unknown, so such
an assignment is not a relation among unknowns. It is reported in two variants, side by side: variant (a), the
contract reading, leaves the target free; variant (b), the strict reading, gives the target weight zero. The census
figures correspond to (a). Variant (b) is reported so that the reader can see what the strict reading would remove.

**3.4 Regimes and numerical protocol.**

- Dynamic regime: every class enters the conditions.
- Steady-state regime: only assignments free of species initial values enter; the others are listed as "not applied
  at steady state". This is a specification choice, stated here so that it is not made after results.
- Layer 1 compares right-hand sides at two kinds of configuration, reported separately. **Relaxed configurations:**
  targets and dependencies set independently, as TORUS treats them. **Constrained configurations:** dependencies set,
  targets computed by each reference engine from the initial assignment and read back. A new block, L1-H, compares
  each reference's computed target with a libSBML-only evaluation of the assignment's formula.

## 4. Acceptance corrections

**4.1 Required comparisons that cannot be made.** If a reference engine rejects a file, for an unset compartment
size or any other reason, every block that needs that reference is PARTIAL for that model. If the Julia-side
extraction is unavailable for a file, blocks L3-C, L3-D and L3-F are PARTIAL for it; the parser result is still
reported, under the label "source text as read by an independent parser", and never as execution semantics.
NOT APPLICABLE is reserved for a comparison that the declared contract places out of scope, for a reason written in
this specification before any run.

**4.2 Tolerances.** Each quantity is compared against a scale in its own units.

- Reaction rate `v_r`: scale `T_r`, the sum of the absolute values of the additive terms of side T's expression for
  `v_r` at the point. Tolerance `|a − b| ≤ 1e-9 · T_r`.
- Species derivative: scale `S_i = Σ_r |N_ir| · |v_r| / V_i` from the reference. Tolerance `|a − b| ≤ 1e-9 · S_i`.
- No scale combines quantities of different kinds. The median-based absolute terms of v0.2 are withdrawn.
- **All-zero case.** If the scale is zero, every side must return exactly zero. A nonzero value against a zero
  scale is a discrepancy.
- If `T_r` cannot be formed, block L1-C is PARTIAL for that reaction's model.

**4.3 The numerical band.** A difference between `1e-9` and `1e-6` times the scale is examined once, by evaluating
side T at 50 digits:

| Outcome | Verdict |
| --- | --- |
| T at 50 digits agrees with both references within `1e-9 ·` scale | PASS, listed as "rounding in T's double-precision evaluation" |
| T at 50 digits still differs, and R1 and R2 agree with each other | treated as a discrepancy of any size: arbitration table of v0.2 |
| R1 and R2 differ from each other within the band | UNRESOLVED |

The size of a persistent difference does not soften its verdict. A small persistent difference can be a real one,
for example a different value of a physical constant.

**4.4 Rational equality and domains.** Cross-multiplication establishes equality in the field of rational functions.
It does not establish that two expressions are defined on the same set. For every pair compared symbolically, the
denominators as written are also compared; where they differ by a cancelled factor, the pair is PASS as rational
functions and carries the flag "domains differ on the zero set of the cancelled factor", with the factor listed.

## 5. The declared contract, bound to the manuscript text

Files: `torus_methods.tex`, SHA-256 `77bf5c17400885fef5e5a031f7e20208ac045992465d143e9afa76efdccc1ed3` (after patch
13). Each provision is the quoted wording and nothing beyond it.

| # | Exact wording | Location |
| --- | --- | --- |
| K1 | "Function definitions are expanded, assignment rules are substituted, and local parameters are kept distinct from global ones." | Sect. 2.1 |
| K2 | "where $x$ collects the dynamic species, $p$ collects global parameters, local parameters and boundary-species values, $N$ is the stoichiometric matrix, $v_r$ is the kinetic law of reaction $r$, and $V_i$ is the volume of the compartment of species $i$ ($V_i=1$ for species declared in amount units)." | Sect. 2.1, after Eq. (1) |
| K3 | "Reactions that change no dynamic species do not enter \eqref{eq:ode} and are removed." | Sect. 2.1 |
| K4 | "Exponent parameters, such as Hill coefficients, are fixed at their model values before the analysis." | Sect. 2.1 |
| K5 | "Throughout, compartment volumes and the time unit are treated as known." | Sect. 2.1 |
| K6 | "Every parameter, boundary-species value and initial state is unknown." | Sect. 2.1 |
| K7 | the two sentences from "Models containing events, rate or algebraic rules, assignment rules on dynamic species," through "or a dynamic species in an exponent." | Sect. 2.1 |
| K8 | "States are the dynamic species. The unknown parameters are all non-compartment symbols in the kinetic laws. Compartment sizes are known, exponent parameters are fixed at their model values, and all initial conditions are unknown." | Sect. 4.7 |
| K9 | "Scenario $S_{\mathrm{rel}}$ observes $y_i=c_ix_i$ with unknown scales $c_i$ for every dynamic species; scenario $S_{\mathrm{abs}}$ observes $y_i=x_i$." and, for BM3, "The translation is that of BM2-B (Section~\ref{subsec:bm2b}) with exact rational coefficients; a relative measurement is $y_i=c_ix_i$ with an unknown scale $c_i$" | Sects. 4.7, 4.8 |

The qualification run verifies, before anything else, that each quotation occurs exactly once in the file with that
hash. A treatment is CONFORMING only if one of these sentences states it. "Dynamic species" is used in K2, K3 and K8
without a definition in the text; the engine's definition (Part II of v0.1, item 4) is therefore recorded in the
manifest as an implementation fact, and symbols whose status depends on it are UNDOCUMENTED, not CONFORMING.

## 6. Mutations (replaces the table of v0.2, Part VI)

Mutations 1–14 of v0.2 are kept. Mutation 15 (a parameter renamed in the Julia source) is withdrawn: a consistent
one-to-one renaming changes nothing and should not be flagged. It is replaced by:

| # | Mutation | Block | Expected |
| --- | --- | --- | --- |
| 15a | two parameters exchanged in one equation of the Julia source only | L3-D, L3-E | FAIL |
| 15b | two SBML identifiers mapped to one Julia symbol (collision) | L3-B, manifest | FAIL; INCONSISTENT |
| 15c | a parameter replaced by its numerical value in the Julia source | L3-E, manifest | FAIL; INCONSISTENT |
| 15d | control: every symbol renamed consistently and one to one | L3-D, L3-E | PASS |
| 16 | L2-C computed vector by vector on fixture `F-BD` | L2-C | the invariance check must fail |

Mutation 16 tests the correction of Section 2: an implementation that counts basis vectors must be caught by the
change-of-basis check.

## 7. Final fixture-qualification protocol (for separate authorisation)

**Purpose.** To qualify the harness and settle the open API questions of v0.2, Part VIII. No cohort model is loaded.

**Authorisation would cover exactly this:** installing libRoadRunner and python-copasi in the cloud workspace, with
versions and hashes recorded; writing the harness; writing the fixtures; running the fixtures and mutations; one
script for the owner to run on the Mac that builds the Julia models of the fixture files and writes them out,
calling no identifiability function. Nothing else.

**Order of work.**

1. Environment record: Python, libSBML, both engines, FLINT, with versions; SHA-256 of the engine files used for
   side T.
2. Quotation check of Section 5.
3. Fixtures written, each with its expected result for every block, and hashed before the harness exists.
4. Harness written and hashed. Fixtures run. Mutations run.
5. Report: one row per fixture and block, one row per mutation, the answers to the API questions, and a statement of
   which blocks, if any, cannot be run as specified.

**Fixtures.** Those of v0.2 (eleven transformation fixtures per SBML level in the cohort, `F-BR`, `F-T`, `F-V0`,
`F-AR`, `F-IA1`, `F-IA2`) and:

| Fixture | Content | Expected in L2-C |
| --- | --- | --- |
| `F-BD` | two independent modules, `dx1/dt = p1 − k1·x1`, `dx2/dt = p2 − k2·x2`, with `p2 = 2·p1`; the detected algebra has two directions, one per module | `d = 2`, compatible dimension 1, reduction 1; parameter-acting dimension 2 → 1; parameter support `{p1, p2}` before and after; identical under change of basis; status "demonstrated reduction" |
| `F-IA3` | P–S: `p = x(0)` | condition `w_p = w_x` only |
| `F-IA4` | chained and mixed: `q = V·p1`, `p2 = q + p1`, with `q` in no kinetic law | joint conditions with one auxiliary weight; `w_p2 = w_p1` |
| `F-IA5` | value-setting: `p = 2·V` | variant (a) no condition; variant (b) `w_p = 0` |
| `F-IA6` | the two modules of `F-BD` with the non-rational relation `p2 = exp(p1)` | the calculus gives `w_p1 = w_p2 = 0`: `d = 2`, certified compatible dimension 0; one exact witness shows a direction incompatible; status "unresolved", true dimension reported as the interval 0 to 1 |

Expected results for `F-IA1` and `F-IA2` are those of v0.2, restated in the quantities of Section 2: for `F-IA1`,
reduction 0 and status "certified compatible"; for `F-IA2`, `d = 1`, compatible dimension 0, parameter-acting
dimension 1 → 0, support `{p1}` → empty, status "demonstrated reduction".

**Qualification passes** only if every fixture gives its expected result in every block, every mutation gives its
expected verdict, and the quotation check succeeds. A block that cannot be run as specified is reported as such; it
is not dropped, and the cohort protocol is not frozen until the owner has decided what replaces it.

**After qualification.** The cohort protocol (v0.2, Part VII) is consolidated with this amendment into one text, with
the API details that qualification fixed, and offered for freezing. It needs its own authorisation.

## 8. Decisions as recorded

E1 approved, in the form of Section 2. E2 Julia extraction on the Mac, run by the owner. E3 a stage passes only at
full coverage. E4 conditional on Section 5; the owner confirms the nine quotations. E5 StrikePy inputs included,
PARTIAL if the files as run cannot be recovered. E6 constants `1e-9` and `1e-6` and the minimum of 8 finite points
kept, with the scales and edge cases of Section 4. E7 fixture list as in Section 7.

Two points in this amendment are specification choices that the directive did not dictate; they are the owner's to
confirm: the two-variant treatment of value-setting assignments (3.3), and applying only state-free assignments in
the steady-state regime (3.4).

Out of scope, as before: the kernel oracle of the advancement pilot, whose inputs remain unverified; any
constraint-aware extension of the method; any manuscript text.

Nothing above is installed, implemented, executed or frozen.
