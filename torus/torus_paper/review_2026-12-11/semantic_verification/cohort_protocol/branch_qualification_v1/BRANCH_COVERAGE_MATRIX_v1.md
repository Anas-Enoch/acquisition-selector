# TORUS cohort wrapper — branch qualification: coverage matrix and expectation notes, v1

12 December 2026. Written and hashed before wrapper v0.2 exists. Owner directive: "Final Targeted Branch Qualification".
Scope: the seven branches of section 6 of `CORRECTIVE_ACCEPTANCE_REPORT_E1.md`. Sixteen cases, each at SBML L2V4 and
L3V1, both contracts, engines v4.3 and v4.5. The expected values are in `BRANCH_EXPECTATIONS_v1.json`; each case there
carries its model and its analytic statement.

## 1. Coverage matrix

| Branch | Case | What it tests | Required branch tag | Treatment required of v0.2 |
| --- | --- | --- | --- | --- |
| B1 | B1a free auxiliary (positive control) | a global parameter outside the rate laws scales with its target; retention is justified | `aux:free` | qualified implementation |
| B1 | B1b auxiliary fixed by its own assignment (negative control) | the fixed, non-zero auxiliary: eliminated; contract b gives 0, contract a relaxes the value | `aux-target:value-set-substituted` | qualified implementation |
| B1 | B1c auxiliary of unestablished status | no certificate from an unsupported extension | `aux:unresolved`, `fallback` | conservative fallback `L = 0`, `U = g` |
| B2 | B2a rule-defined symbol | no necessary condition and no certificate through a rule | `deps:rule-defined`, `fallback` | conservative fallback |
| B2 | B2b function call | the same for a function definition | `deps:function-call`, `fallback` | conservative fallback |
| B3 | B3a identically zero restriction | proven emptiness under both contracts; no interval, ratio or regime; the tally accepts it | `domain:empty-proven` | qualified implementation |
| B3 | (contrast) B4a, B4b | "cannot establish" is reported as joint domain not established, never as emptiness | — | — |
| B4 | B4a exp in a denominator, harmless restriction | the retained direction `m2 + m3` preserves restriction and dependency | `exp-in-denominator` | qualified implementation |
| B4 | B4b exp in a denominator, binding restriction | the restriction is read and drops the direction that would otherwise be kept | `exp-in-denominator` | qualified implementation |
| B5 | B5a local parameters sharing a name with each other and with a global | reaction scope: the global direction is lost, the two local ones kept | `local-parameters:injective` | qualified implementation |
| B5 | B5b deliberate collision (`r1::k` against the global `r1__k`) | a non-injective mapping prevents every certificate and exclusion | `symbols:non-injective`, `fallback` | conservative fallback |
| B6 | B6a fixed target downstream | both contracts | `contract-b:fixed-target-substituted` (b) | qualified implementation |
| B6 | B6b chain of three | repeated substitution | same | qualified implementation |
| B6 | B6c fixed target in a denominator | the written restriction survives the substitution: emptiness under b | same, `domain:empty-proven` (b) | qualified implementation |
| B6 | B6d fixed zero target downstream | zero constrains the configuration, not the weight | same | qualified implementation |
| B7 | B7a the directive's control | witness inside the restricted algebra; verification, membership, cap | `witness:extended-search`, `cap:restricted-first-branch` | qualified implementation |
| B7 | B7b two exponential modules | the restricted cap changes the bound (2 → 1); second-branch control on the same model | same | qualified implementation |

"The branch actually reached" is tested by tags: wrapper v0.2 must write the list of branches it took into each
output, and each expected block lists the tags that must be present and those that must be absent.

## 2. Points decided here, before implementation, that the owner should see

1. **The directive's B7 control does not discriminate on the bound.** In `dx/dt = −p1 p2 x`, `p2 = exp(p1)`, the
   lower algebra is `span({x: 1})`, dimension 1, not 0: scaling `x` alone preserves the assignment. The global cap is
   `2 − 1 = 1 = dim L`, so the interval closes globally and `h_O = 0` follows without the restricted cap. A wrong
   restricted cap would change only the reported field `O-abs.cap`, as in E1. Under the frozen convention (closure
   sets `U := L`) the regime field `O-abs.dim_U` is 0, not 1; the value 1 of the directive's table is the restricted
   upper dimension before closure and is expected in the cap trace. B7a is kept exactly as directed. B7b is added
   because it is the smallest case found where the first branch changes the bound: two modules, global cap 3, no
   closure, restricted upper dimension 2, restricted cap 1.
2. **The frozen witness search cannot find the directive's witness.** It only tries directions with zero weight on
   the symbols inside the non-rational term, and `(1, −1, 0)` has weight 1 on `p1`. Wrapper v0.2 therefore needs
   (i) a verification step separate from discovery, and (ii) a narrow second search. Both rest on one exact rule that
   the frozen rules do not contain: a non-zero polynomial in `e^(1/D)` with rational coefficients is not zero (`e` is
   transcendental). The rule is used only at rational points, for `exp` terms with rational arguments, when the joint
   domain is established, no restriction polynomial is in scope and no dependency is missing. The second search runs
   only when the frozen search finds nothing, so no output of the 22 existing models can change. It tries the basis of
   the restricted algebra first, then the basis of `U`.
3. **Classes of a remaining auxiliary quantity** (field `auxiliary_classes` of the JSON). Free: a global parameter
   that is not the target of a rule or of an initial assignment. Fixed: a quantity the contract holds, which is
   substituted and never remains. Unresolved: everything else, with fallback. The "fixed, non-zero" experiment of the
   directive is contract b with a value-setting assignment of the auxiliary (B1b); under contract a values are
   relaxed by definition, so that case gives `h = g` there. Treating a free global parameter as scalable under both
   contracts is a contract decision taken here; it is the status TORUS gives every parameter.
4. **An identically zero denominator is not a value.** `p1/(p1 − p1)` has no free symbol after evaluation, so a
   classifier by free symbols calls it value-setting and contract a would put it out of scope. Expected here:
   "no admissible configuration" under both contracts.
5. **No downstream aggregation exists yet.** The cohort tables of the protocol are not implemented. The requirement of
   B3 is tested on a minimal tally function to be written with v0.2 (field `aggregation` of the JSON). That tests the
   function, not the future cohort tables.
6. **Fields compared.** The targeted comparison uses the core fields listed in the JSON (`comparison`). The full field
   set stays covered by the regression suite of 22 models.

## 3. How the expectations were made

- Typed by hand in `write_branch_expectations_v1.py`; the only computation is an arithmetic check of dimensions against
  the typed bases and of the tally totals (0 problems).
- Case files built with libSBML only (`build_branch_cases_v1.py`): 32 files, no libSBML error.
- One fixture-validity check was run before freezing (`engine_preflight_v1.py`): whether the frozen engines v4.3 and
  v4.5 analyse each file, and the names of the unknowns. All 32 files: status ok, same names for both engines and both
  levels. The algebra `g` was not computed or read. No wrapper was run on any case before this freeze.
- The author knows the source of wrapper v0.1 and predicted its behaviour from the code. The expectations are
  therefore not blind to the implementation; they are fixed before the implementation changes.

## 4. Acceptance criterion

Field `criterion` of the JSON. In short: every condition of corrective acceptance E1 for wrapper v0.2 on the existing
suite, plus every targeted value, every branch tag, every witness verification and the tally. A branch with any
mismatch is not qualified. Frozen expectations are not changed to obtain a pass.
