# Safeguard clarification S1 — addendum A1: three findings of the development of v0.3

12 December 2026. Append-only. Written and hashed during the development of wrapper v0.3, **before its run of
record**. It changes nothing in S1, in the corrective specification or in the eleven expectations.

## 1. First finding: forms read with the arguments in the other order

The first development run of v0.3 reproduced every regression and branch block of v0.2 except the description of one
assignment, in the eight blocks of NC13 (`p3 := 1 + sqrt(−(p1 − p2)^2)`). The cause is not in NC13.

Wrappers v0.1 and v0.2, and the frozen L2-C block, form an expression by handing the text libSBML prints to sympy.
For two functions the two libraries order the arguments differently:

| MathML | libSBML prints | sympy reads | Meaning in SBML |
| --- | --- | --- | --- |
| root of degree 2, degree an integer or absent | `sqrt(x)` | `sqrt(x)` | the same |
| root of degree n otherwise, also degree 2 written as a real | `root(n, x)` | `n**(1/x)` | `x**(1/n)` |
| logarithm, base 10 as an integer or absent | `log10(x)` | an undefined function | (opaque: conservative) |
| logarithm with another written base, also 10 as a real | `log(b, x)` | `log(b)/log(x)` | `log(x)/log(b)` |

v0.3's builder puts a name in place of every number before the text is printed. With a name in place of the degree
2, libSBML no longer prints `sqrt`, and the square root of NC13 fell into the second row. That is how the
discrepancy surfaced.

## 2. It is a defect of v0.2, demonstrated once

Probe file `PROBE_root_degree_one_L3V1.xml` (`33835005…`): the two-module model with `p2 := root(1, p1)`. The first
root of `p1` is `p1`, so the assignment is the dependency `p2 = p1` and the compatible algebra has dimension 1.
libSBML prints `root(1, p1)`; sympy reads 1.

| | Contract a | Contract b |
| --- | --- | --- |
| Truth | 1 | 1 |
| Wrapper v0.2, unchanged, both engines | certified compatible `[2, 2]`, joint domain "established" | unresolved `[0, 2]` |
| Frozen L2-C | certified compatible `[2, 2]` | demonstrated reduction `[1, 1]`, on the wrong subspace (it holds `p2` fixed) |

Contract a is a false certificate. The example is contrived: a root of degree one. Where the misread term stays a
non-rational term, the wrapper treats it as opaque, as it would the true term, and the result is conservative. A
wrong result needs the misread term to evaluate to something rational, as here. I have not counted roots or
logarithms in the initial assignments of the cohort; no cohort file was read.

This is a third defect, of the same family as C2 (the expression the wrapper reasons about is not the expression of
the file) and outside the two defects of ruling D2.

## 3. Treatment in v0.3 (first finding)

D2 rules that where exact interpretation cannot be established, the wrapper falls back. v0.3 applies that and
nothing more:

- an integer degree 2 and an integer base 10 are left as libSBML prints them (`sqrt`, `log10`), exactly as in v0.2;
- any other root, and any logarithm with a written base that is not printed as `log10`, is **not read**: the block
  has no exact reading and falls back (`literals:unavailable`, `fallback`, reason containing "exact reading").

v0.3 does not attempt the correct reading of these forms. That would be a new capability; it is not authorised.
The frozen harness and L2-C are not changed; this limitation of theirs is recorded here.

## 4. Second finding: a compartment without a size attribute is also held fixed

The specification names as known quantities "a compartment with a size" and the fixed exponents, because wrapper
v0.2 substitutes exactly those. The engine does more: it gives **every** compartment weight zero in the scaling
algebra, sized or not (`exact_system`: compartments are not unknowns; every other symbol in use has weight 0). In
SBML Level 3 a compartment sized by an initial assignment usually has no `size` attribute. That is the natural form
of defect C1, and the frozen cases do not contain it.

Probe file `PROBE_compartment_without_size_as_target_L3V1.xml` (`d194728d…`): case C1b with the size attribute of
`c1` removed, `c1 := 2·p1`. Unchanged v0.2, both engines, both contracts: **certified compatible `[1, 1]`**, joint
domain "established". The frozen L2-C block: the same. The required result is that of C1b: fallback, `[0, 1]`.

Treatment in v0.3: as the **target** of an initial assignment, every compartment is a known quantity (S1.1 and S1.2
apply). As an **argument**, nothing changes: a compartment with a size is substituted, one without is an unresolved
symbol and a fallback, as in v0.2.

## 5. Third finding, a guard only: a known quantity that a rule defines

The attribute of a quantity defined by an assignment rule is not its value. v0.2 substitutes the attribute. For
compartments the question does not arise: both engines refuse a model with a rule-defined compartment
("Unsupported: variable compartment"; probe file `PROBE_known_compartment_defined_by_rule_L3V1.xml`, `94bc155b…`).
For a fixed exponent defined by a rule I have no demonstration either way. v0.3 takes no attribute value for a
known quantity that a rule defines: fallback, reason containing "known quantity". No wrong result of v0.2 is
claimed here.

## 6. Controls, typed by hand before the run of record

`SAFEGUARD_CONTROLS_S1_A1.json`: 8 controls of the builder (the rows of the table and the natural logarithm), 6 of
the value of a known quantity, 3 of known targets, and the expected blocks of v0.3 on two probe files, both
contracts and both engines (the root: unresolved `[0, 2]`, reason containing "exact reading"; the compartment
without size: unresolved `[0, 1]`, tags `known-target:dependency` and `fallback`). They count as controls of S1 in
the acceptance. The third probe file is evidence about the engines only; no wrapper result is expected on it.

## 7. Scope note for the owner

The directive restricts v0.3 to C1 and C2.

- Section 3 adds one refusal to the builder that C2 introduces. Without it v0.3 would read every square root
  wrongly, which v0.2 does not. With it v0.3 is never less sound than v0.2 on these forms.
- Section 4 is defect C1 itself, in the form the specification missed. Leaving it out would qualify a correction
  that does not correct the commonest shape of the defect.
- Section 5 is a guard without a demonstrated failure. It can be removed without touching anything else.

All three move results toward fallback only. None reads anything v0.2 did not read. If the owner or the reviewer
wants any of the three taken out, that is a small change and a new run of record.
