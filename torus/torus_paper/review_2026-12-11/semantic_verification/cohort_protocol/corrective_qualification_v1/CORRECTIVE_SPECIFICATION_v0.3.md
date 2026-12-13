# TORUS cohort wrapper v0.3 — corrective specification and coverage matrix (proposal for approval)

12 December 2026. Owner ruling D2. Written and hashed before any wrapper v0.3 exists; **nothing here is implemented**.
Scope: the two defects of D2 and nothing else. Wrapper v0.2 keeps its 35 of 35 qualification of record and has no
production clearance. The frozen harness and its L2-C block are not changed.

## 1. C1 — assignments that target a known quantity

**Defect.** A known quantity (a compartment with a size; a parameter that TORUS fixes because it stands in an exponent)
is replaced by its value in every assignment. If it is itself the target of an initial assignment, wrapper v0.2 treats
that assignment as one of an auxiliary target and adds no constraint. Holding `q` at `q0` while `q := F(z)` leaves the
constraint `F(z) = q0`, which v0.2 drops.

**Rule.** Let `K` be the known quantities of the model. For every initial assignment whose target is in `K`, decided
before known values are substituted and before auxiliary targets are eliminated:

| The assignment of the known target, after elimination of the other auxiliaries, with exact numbers | Treatment | Tag |
| --- | --- | --- |
| has no free symbol (it sets a value) | the target leaves `K`; its value is the assigned exact value, substituted into the other assignments by the existing auxiliary elimination. The attribute value is not used. No constraint on the unknowns arises | `known-target:value-set` |
| the same, for a fixed exponent, but the assigned value differs from the value the engine used | conservative fallback. An internal guard: a well-formed file cannot trigger it; tested at function level only | `fallback` |
| has a free symbol (a dependency) | conservative fallback | `known-target:dependency`, `fallback` |

A known quantity that no assignment targets is substituted as before (`known:argument-substituted`).

No level-set analysis is made. The fallback is the existing one: `L = 0`, `U = g`, joint domain "not established",
every movement "unresolved", no witness search, reason containing "known quantity".

**Why the first row is not also a fallback.** A compartment whose size is set by a constant assignment is plausibly
frequent in BioModels; I have not counted it. Sending all of them to fallback would be simpler and would cost
resolution for no gain in soundness: a constant assignment of a known target constrains no unknown. The price of the
first row is one more case (C1d). If the owner prefers the simpler rule, C1d is struck and its expectation becomes the
fallback.

## 2. C2 — exact numerical literals

**Defect.** Decimal literals reach the wrapper as floating-point numbers, in two steps: libSBML stores every `<cn>`
as a double, and the formula text is then read by `sympify` into a `Float`. Exact tests (zero, cancellation, empty
domain, rule W2) then run on rounded numbers.

**Interpretation, as ruled.** A numerical literal denotes its decimal value exactly, as written in the file. This is
not what a simulator computes: with doubles, `0.1 + 0.2 − 0.3` is `5.55e−17` and `0.1000000000000000000001` is `0.1`.
The wrapper audits the declared model, not its floating-point execution. The owner should confirm that this is the
intended reading, because cases C2a, C2c and C2g have different answers under the two.

**Rule.**

1. Numbers on exact paths come from three places only, and each is read from the text of the SBML file:
   `<cn>` elements of initial-assignment mathematics; the `size` attribute of a known compartment; the `value`
   attribute of a fixed exponent that no assignment targets.
2. Reading: decimal text and e-notation give `digits × 10^exponent` as a rational; `type="integer"` and
   `type="rational"` are read as written. Nothing is read through a double, and no printed double is rationalised.
3. Guards. The exact value, converted to a double, must equal the double libSBML holds for the same node or attribute;
   the `<cn>` elements of an assignment and the numeric nodes of its libSBML tree must agree in number and order. A
   well-formed file cannot trigger these guards; they are tested at function level only (7 guard controls).
4. Not readable exactly: `NaN`, `INF`, `<notanumber/>`, `<infinity/>`, a denominator zero in `type="rational"`, any
   other form, or a failed guard. Then exact provenance is unavailable for the block: conservative fallback, no
   classification of assignments, no emptiness claim, no witness (`literals:unavailable`, `fallback`, reason
   containing "exact value").
5. Otherwise expressions are built with exact numbers and the block carries `literals:exact`. `<pi/>` and
   `<exponentiale/>` stay symbolic.
6. Written denominators are taken from the expression tree before any simplification, as now, and evaluated with exact
   numbers.
7. No expression on an exact path may contain a floating-point number; if one does, provenance is unavailable.
8. Rule W2 is unchanged mathematically. Its implementation returns "not proved" for any expression that contains a
   floating-point number, and still requires every exponential argument to be rational after exact evaluation.

Numbers inside rate laws are the engine's (side T) and are not touched. Function definitions and rules are not read:
those blocks are fallbacks already.

## 3. Coverage matrix

| Case | Model and assignment | Discrimination required | Expected (contract a / b) | Tags required |
| --- | --- | --- | --- | --- |
| C1a | `dx1/dt = p1 − k1·x1^n`; `n := p1` | fixed exponent targeted by a dependency (the probe of D1) | fallback `[0, 1]` / same | `known-target:dependency`, `fallback` |
| C1b | ONE; `c1 := 2·p1` | known compartment targeted by a dependency | fallback `[0, 1]` / same | same |
| C1c | two modules, `n = 2`, size 0.5; `p2 := 4·n·c1·p1` | known quantities as arguments only: behaviour preserved | `[1, 1]` reduction / same | `known:argument-substituted`; no fallback |
| C1d | MOD, size attribute 1; `c1 := 3`; `p2 := (c1 − 3)·p1` | value-set known target: the assigned value, not the attribute | `[2, 2]` compatible / `[2, 2]`, `p2` does not move | `known-target:value-set`; no fallback |
| C2a | MOD; `p2 := p1 + (0.1 + 0.2 − 0.3)` | exact decimal cancellation to zero | `[1, 1]` reduction / same | `literals:exact` |
| C2b | MOD; `p2 := p1·(0.1 + 0.2 − 0.3)/(0.1 + 0.2 − 0.3)` | zero denominator after decimal cancellation, read before simplification | no admissible configuration / same | `literals:exact`, `domain:empty-proven` |
| C2c | MOD; `p1 := 1e-1`; `p2 := 3·p1 − 0.3` | e-notation, non-zero coefficient, exact value under contract b | `[0, 0]` / `[1, 1]`, `p2` does not move | `literals:exact` |
| C2d | `dx/dt = −p1·p2·x`; `p2 := exp(0.5·p1)` | W2 with an exactly rational decimal argument; exact witness record | `[1, 1]` by witness closure / same | `literals:exact`, `witness:extended-search`, `cap:restricted-first-branch` |
| C2e | same model; `p2 := exp(pi·p1)` | W2 must reject an irrational argument | `[1, 2]`, no witness / same | `literals:exact`; no witness tag |
| C2f | MOD; `p2 := p1 + NaN` | no exact value: fallback, no certificate | fallback `[0, 2]` / same | `literals:unavailable`, `fallback` |
| C2g | MOD; `p2 := p1 + (0.1000000000000000000001 − 0.1)` | the source text, not the double: `10^−22 ≠ 0` | `[0, 0]` reduction / same | `literals:exact` |

Function-level controls, in the expectations file: 21 controls of rule W2 (17 with exact numbers, 4 with floating-point
numbers that must all be "not proved"); 18 controls of the literal reader, checked here against an independent exact
reading (0 disagreements); 7 guard controls.

Eleven cases against the eight of the ruling. The three additions and their reasons:

- **C1d**: the first row of the C1 rule is a branch this specification introduces; without a case it would be
  untested.
- **C2f**: the ruling requires fallback when exact interpretation cannot be established; that fallback needs a case.
  The ruling's "W2 rejection when exact provenance is unavailable" is split into C2e (W2 rejects) and C2f
  (provenance unavailable).
- **C2g**: the only case that separates "source text → rational" from "double → rational". Reading libSBML's
  printed formula with exact rational parsing gets C2a right and C2g wrong.

## 4. Two points where this departs from the ruling's text

1. **The ruling's discriminating example does not discriminate in TORUS.** For `dx/dt = −(p1 + p2)·x` the reaction-wise
   conditions are `w_p1 = w_p2` (a sum) and `w_p1 + w_x = w_x`, so `w_p1 = w_p2 = 0`: TORUS does not scale time, and
   `g = span({x: 1})` has no parameter direction to lose (derived by hand from the
   reaction-wise conditions; not run on the engine). The same decimal assignment is therefore placed on the
   two-module model MOD (C2a), where the common direction `m1 + m2` exists and survives exactly when the sum is zero.
2. **`sympify(…, rational=True)` on libSBML's formula text is not sufficient**, as the ruling anticipated, and the
   reason is concrete: libSBML has already turned the literal into a double (C2g).

## 5. Predictions for unchanged wrapper v0.2 on these cases (predictions, not expectations; nothing was run)

| Case | Predicted v0.2 result | Kind |
| --- | --- | --- |
| C1a | certified compatible, `[1, 1]` (observed on the D1 probe of the same model) | false retention |
| C1b | certified compatible, `[1, 1]` | unsupported certificate |
| C1c | as expected | none |
| C1d | `[1, 1]` reduction, from the attribute value 1 | false elimination |
| C2a | `[0, 0]` reduction | false elimination |
| C2b | `[1, 1]` reduction | certificate for an undefined expression |
| C2c | a as expected; b `[0, 0]` | false elimination |
| C2d | same dimensions, witness record in floating point | inexact witness |
| C2e | as expected | none |
| C2f | not predicted | — |
| C2g | `[1, 1]` reduction | false retention |

If approved, the first step after approval is the baseline: unchanged v0.2 on the frozen cases, compared with this
table. A prediction that fails is reported as such.

## 6. Acceptance of v0.3 (frozen in the expectations file, field `criterion`)

The regression suite (22 models, expectations v2 with E1) and the branch suite (16 models, branch expectations v1)
must be reproduced; every field wrapper v0.2 wrote for those blocks must be unchanged, except that the list `branches`
may gain the tags `literals:exact` and `known:argument-substituted`. Every corrective value, tag, verification and
control must be as expected, and no exact path may hold a floating-point number. C1 and C2 are each qualified only
with zero mismatches. Expectations are not changed to obtain a pass.

## 7. What v0.3 will still not do

- No level-set analysis of `F(z) = q0`: every dependency assignment of a known target is a fallback.
- No recovery of an exact value from a double: an unreadable literal is a fallback.
- No change to the frozen harness or its L2-C block; their answers on these cases are recorded as a historical
  comparison.
- No aggregation code, no cohort run.

## 8. How the expectations were made

Typed by hand in `write_corrective_expectations_v1.py`, with the arithmetic check of the branch round (0 problems).
Case files built with libSBML only (22 files, no libSBML error); the 22-digit literal of C2g is put into the file by
one recorded text replacement, because libSBML cannot write it. One fixture-validity check ran before the freeze:
both frozen engines analyse all 22 files (status and names of unknowns only; the algebra was not read). No wrapper
was run on any of these cases. The author knows the source of wrapper v0.2; the expectations are fixed before the
code changes, not blind to it.
