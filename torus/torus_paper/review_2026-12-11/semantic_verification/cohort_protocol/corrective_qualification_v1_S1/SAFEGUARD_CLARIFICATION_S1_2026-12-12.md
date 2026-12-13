# TORUS cohort wrapper v0.3 — safeguard clarification S1

12 December 2026. Append-only. Owner directive "D2 Corrective Specification Approval" (forwarded 12 December 2026,
17:04 UTC), section B. Written and hashed after the baseline of unchanged wrapper v0.2 and **before any file of
wrapper v0.3 exists**. It changes nothing in `corrective_qualification_v1/`: the corrective specification
(`88033586…`) and the eleven expectations (`b007cdf2…`) stand as frozen. Where S1 is stricter than the specification,
S1 governs; it never relaxes it.

## 1. Why S1 exists

The specification took "the assignment of the known target has no free symbol after elimination" as the test for a
constant assignment. That test is made on the reduced expression. `c1 := 3·(p1 − 1)/(p1 − 1)` reduces to 3 and still
excludes `p1 = 1`; scaling `p1` can leave the admissible set. A constant value is not a constraint-free assignment.

## 2. Rules

**S1.1 A constant assignment of a known target is recognised on the assignment as written.** Take the names written
in the tree of the assignment, and follow every name that is itself the target of an initial assignment into that
assignment's tree. If any name reached is not a constant with an established exact value (a known compartment or
fixed exponent that passes S1.2 and S1.4), the assignment is a **dependency**: conservative fallback, tags
`known-target:dependency` and `fallback`. Whether the name survives simplification is not asked. The counterexample
is therefore a fallback, and so is a restriction inherited through an auxiliary target (`c1 := 2·q`,
`q := 3·(p1 − 1)/(p1 − 1)`). A cycle among such assignments establishes no value: fallback.

**S1.2 The assigned value must be finite, real, rational and admissible.** Every written denominator must evaluate,
with exact numbers, to a non-zero rational; a denominator exactly zero is the existing case "no admissible
configuration". The value must be a rational number. Admissible means: for a compartment, positive; for a fixed
exponent, equal to the engine's effective exponent (S1.4). Otherwise: fallback, reason containing "known quantity".

**S1.3 A known quantity is never a free coordinate.** The classifier of auxiliary symbols gives "free" only to a
global parameter that is not the target of a rule or of an initial assignment **and is not a known quantity**. In
v0.2 the last condition held by order of operations only (inspection of 12 December); v0.3 tests it explicitly.

**S1.4 Fixed exponents: exact agreement with the engine.** Both frozen engines turn the double `v` they hold into the
exponent `nsimplify(v, rational=True)` when `|v| < 10^6`, and keep a floating-point number otherwise. `nsimplify` is
not a reading of the decimal text: the probe of today records `0.30000000000000004 → 3/10` and
`0.3333333333333333 → 1/3`. The effective exponent is therefore taken from the engine, not from the file:

1. candidate = the engine's own formula applied to the double the engine holds;
2. the candidate is accepted only if substituting it into the engine's rate laws before `fix_exponents` reproduces,
   term for term, the rate laws after it;
3. the exact value of the exponent in the file (the `value` attribute read as text, or the value a constant
   assignment sets) must equal the accepted candidate **as rational numbers**. Equality of doubles is not enough.

The test is made for every fixed exponent that an initial assignment names or targets. If it fails: fallback, reason
containing "known quantity". An exponent no assignment mentions needs no value and is not tested.

**S1.5 Provenance is established on the leaves, before any evaluation.** Each numerical leaf of an assignment tree is
replaced by its exact rational before the expression is formed. If one leaf has no exact value, the block has no
exact provenance, even where that leaf would cancel (`p1 + (NaN − NaN)`, or two floating-point halves whose
difference shows no floating-point number). A test for floating-point numbers on the evaluated expression remains as
a second check; it is not the provenance.

**S1.6 Literals are tied to the tree by position.** The `<math>` element of each initial assignment is read from the
file and descended in parallel with the tree libSBML built from it: element against node, operator against node type
or name, argument against child, `<ci>` against name. A `<cn>` supplies the exact value of the numeric node at the
same position. Agreement of count, order and double is checked as well and establishes nothing by itself: controls
2 and 3 of the list `pair` have the same literals, in the same number and order, with the same doubles as a tree
that pairs, and must be refused. Forms handled: `<cn>` of the four types, `<ci>`, `<csymbol>`, the constants, `<apply>` with any
operator (arity and operator identity checked), sums and products of more than two terms (libSBML nests them to the
left), `<root>` and `<log>` with or without `<degree>` and `<logbase>` (the implied 2 and 10 are exact integers),
calls of function definitions, `<semantics>`. `<piecewise>` and anything else are not handled: no correspondence,
hence fallback. This costs resolution, not soundness.

**S1.7 `<pi/>` inside the argument of an exponential is read as an exact constant.** See section 3.

## 3. Baseline of unchanged v0.2, and one change it forces

Unchanged v0.2 (hash checked) ran on the 22 frozen files, both engines, both contracts: 88 blocks, no error. Of my
ten predictions, nine held in all their blocks. **The prediction for C2e failed in all 8 blocks.** I predicted "as
expected". v0.2 gives the expected dimensions `[1, 2]` and status, but joint domain "not established", `p1`
"unresolved" and reason "non-rational; joint domain not established", because its walker counts `<pi/>` as a node it
does not read. I had not seen that when I wrote the specification. C2f, not predicted, gives `[0, 2]` in v0.2 by
another route (it reads `NaN` as an unknown symbol), with `p2` in scope and without the required reason.

The frozen expectation of C2e (joint domain established, `p1` free) is mathematically right: `exp(π·p1)` has no
restriction. To meet it, v0.3 must read `<pi/>` in that position. That is a change the specification did not list.
It is made as narrowly as the expectation allows:

- `<pi/>` is read only inside the argument of an exponential. There it enters a term the wrapper treats as opaque
  for the lower bound, and rule W2 still refuses it (argument not rational).
- Anywhere else `<pi/>` stays an unread node, as in v0.2 (joint domain not established).
- `<exponentiale/>` is not changed: v0.2 reads it as an unknown symbol and falls back; v0.3 does the same.

No exact test of v0.3 therefore runs on a constant that mixes `π` and `e` outside an opaque term. (Whether a
polynomial expression in both can vanish is an open question; the wrapper does not have to answer it.)

## 4. Coverage: existing qualified paths and new controls

| Requirement of the directive | Where it is met | Evidence |
| --- | --- | --- |
| Written restrictions survive elimination and simplification, unknown and auxiliary targets | existing path: A1 §3.2, restrictions collected from the tree before simplification and through substitution | qualified cases NC01, NC02, NC04, NC12 (NC12 is the counterexample with an unknown target: contract a not imposed, by the contract's definition; contract b `[0, 1]`); unchanged, must be reproduced |
| The same for a known target | new: S1.1 (fallback) | controls `known_targets` 2 and 5 |
| Finite, real, admissible value | new: S1.2 | controls `known_targets` 7 to 11, 14 |
| Known target never a free coordinate | new: S1.3 | controls `aux_class` |
| Exponent agrees exactly with the engine | new: S1.4 | controls `engine_exponent`, `exponent_guard`, `engine_reproduction`, `known_targets` 15 to 19; guard controls 6 and 7 of the expectations |
| Provenance before simplification | new: S1.5 | controls `build`; case C2f |
| Structural correspondence, not count and order | new: S1.6 | controls `pair`; case C2g; guard controls 1 to 5 of the expectations |

The frozen case C1d (`c1 := 3`) is a value-set under S1.1 and S1.2; its expectation is unchanged.

## 5. Functions the controls call

Fixed here so that the expectations precede the code: `literal_value`, `guard_double`, `guard_count`,
`guard_exponent`, `engine_effective_exponent`, `pair`, `build`, `aux_class` (module `cw_exact`);
`effective_exponents`, `control_known_targets`, `walk_summary`, `_proved_nonzero` (module `cw_endpoint`). The
controls are in `SAFEGUARD_CONTROLS_S1.json`, typed by hand in `write_safeguard_controls_S1.py`: 22 of the pairing,
5 of the builder, 6 + 6 + 3 of the exponent, 19 of known targets, 6 of the classifier, 9 of the walker.

## 6. One named exception in the regression comparison

The frozen criterion says every field v0.2 wrote for the 176 regression blocks and the 128 branch blocks is
unchanged except `branches`. v0.2 also wrote the field `version`, which reads "cohort wrapper v0.2". In v0.3 it
reads "cohort wrapper v0.3". The criterion cannot be met to the letter. Decided now, before the run: `version` is
compared apart (every block must carry exactly the new label), `seconds` is a clock and is not compared, and no
other field may differ. The report states this as a departure from the wording of the criterion.

## 7. Acceptance, fixed before the code

The decision script is written and hashed before the run of record. PASS requires every condition:

1. integrity before and after; the expectations and controls read are the frozen files;
2. frozen harness control and engine v4.3 adapter as in the v0.2 round; E3 qualified on fixtures;
3. regression suite 4,688 of 4,688 per engine; branch suite 2,332 of 2,332 per engine with tags, verifications,
   tally and its 13 W2 controls;
4. outputs against v0.2 as in section 6: `branches` may gain only `literals:exact` and
   `known:argument-substituted`;
5. every value, tag and verification of the eleven corrective cases, both engines, both levels, both contracts;
6. the witness record of C2d free of floating-point numbers; no floating-point number in any expression the wrapper
   writes for any block of the three suites;
7. the 21 controls of rule W2, the 18 of the literal reader and the 7 guard controls of the expectations;
8. every control of S1;
9. C1 and C2 each with zero mismatches; S1 with zero mismatches.

Expectations and controls are not changed to obtain a pass. If a condition fails, the result is FAIL and is reported.

## 8. Not done by v0.3

No level-set analysis. No general MathML reader: unsupported forms fall back. No change to `<exponentiale/>`. No
change to the frozen harness or its L2-C block. No aggregation code. No cohort model.
