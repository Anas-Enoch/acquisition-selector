# TORUS cohort wrapper v0.3 — change ledger

12 December 2026. Owner directive "D2 Corrective Specification Approval". Written and hashed before the run of
record. v0.3 is v0.2 with the corrections below and nothing else. `cw_endpoint.py` and `cw_accept.py` are produced
from the hashed v0.2 files by `make_cw_endpoint_v0_3_from_v0_2.py` (15 replacements) and
`make_cw_accept_v0_3_from_v0_2.py` (8 replacements); each replacement must match exactly once.

## 1. Files

| File | Status | SHA-256 |
| --- | --- | --- |
| `cw_endpoint.py` | from v0.2 (`5f84cd53…`), 35 lines removed, 184 added | `f20fd4ba188b41e4b5912b490e3110bc57c8c5f4d39709d7f2e544d97888fda5` |
| `cw_exact.py` | new: literal reader, guards, pairing, builder, known-target decision | `afdb5c7091ce7209c0315788ccee95d78a8bf6203d16fa58c03d3076ab9be0a4` |
| `cw_controls.py` | new: runs the frozen function-level controls | `d659f815a96d76d5a8768ad1c6034ad6f9345f0cab6b11e191b141c304fe03bb` |
| `cw_accept.py` | from v0.2 (`1c2bce6d…`): section 3c and the comparison with the v0.2 outputs added | `695a0655070f865074f516417f27609212bbb3e232fb64f4d7ab8b4d21a6c44c` |
| `cw_decide.py` | new decision script, strict, version 1.0 | `a5a2518164393d845b6cbb4e3f62827c3c861d49ea6cdaf0ce8e1344f27ae4cd` |
| `cw_targeted.py`, `cw_aggregate.py` | byte-identical to v0.2 | `b8b6ed1c…`, `0c3f0670…` |

## 2. Changes to the endpoint, by origin

| # | Change | Origin | Where |
| --- | --- | --- | --- |
| 1 | Every numeric leaf of an assignment is replaced by the exact rational of the `<cn>` element at the same position in the file, before the expression is formed. The `<math>` element and the libSBML tree are descended in parallel; shape, operator and name must agree | C2 rules 1 to 5; S1.5, S1.6 | `cw_exact.pair`, `cw_exact.build`; endpoint, block "C2 with S1.5 and S1.6" |
| 2 | Not readable exactly (NaN, INF, zero denominator of a rational, any other text, a failed consistency check, a form the pairing does not handle): no classification, no emptiness claim, no witness; `literals:unavailable`, `fallback` | C2 rule 4 | endpoint |
| 3 | Written denominators are built from the tree with the same exact leaves, before any simplification | C2 rule 6 | `restrictions` |
| 4 | An exponent is an integer only if its exact value is one; v0.2 asked the double | C2 | `_int_literal` |
| 5 | Rule W2 returns "not proved" for any expression holding a floating-point number, tested before any simplification | C2 rule 8 | `_proved_nonzero` |
| 6 | Known quantities named in an assignment take their value from the text of the `size` or `value` attribute; a fixed exponent must equal the engine's effective exponent exactly, the candidate being accepted only if it reproduces the engine's rate laws | C2 rule 1; S1.4 | `cw_exact.known_value`, `effective_exponents` |
| 7 | An initial assignment that targets a known quantity: constant as written (S1.1) with an admissible rational value (S1.2) sets the value, which replaces the attribute; anything else is a fallback | C1; S1.1, S1.2 | `cw_exact.decide_known_targets`; endpoint, block "C1 with S1.1 to S1.4" |
| 8 | The classifier of auxiliary symbols never gives "free" to a known quantity | S1.3 | `cw_exact.aux_class` |
| 9 | `<pi/>` inside the argument of an exponential is read as an exact constant; elsewhere unchanged | S1.7 (forced by the frozen expectation of C2e; found by the baseline) | `walk` |
| 10 | A root not printed as `sqrt` and a logarithm with a written base not printed as `log10` are not read: fallback. v0.2 hands them to sympy, which reads the arguments in the other order | addendum A1, sections 1 to 3 (found in development run 1) | `cw_exact.build` |
| 11 | As the target of an initial assignment every compartment is a known quantity, with or without a size attribute | addendum A1, section 4 (found in self-review; demonstrated on v0.2 by a probe) | endpoint, `KT` |
| 12 | A known quantity that a rule defines has no attribute value the wrapper may use: fallback | addendum A1, section 5 (guard; no failure of v0.2 demonstrated) | `cw_exact.known_value` |
| 13 | New tags: `literals:exact`, `literals:unavailable`, `known:argument-substituted`, `known-target:value-set`, `known-target:dependency`. New output fields: `exact_provenance`, `known_targets`, and `exact_literals` for each assignment. The field `version` reads "cohort wrapper v0.3" | specification; S1 section 6 | endpoint |

Changes 10 to 12 are not in the specification the reviewer approved. They are recorded in addendum A1, with their
controls, before the run of record, and each moves results toward fallback only.

## 3. Not changed

The elimination order, the classification of assignments, the rows of `L` and `U`, the witness searches, the cap and
closure, the regimes, the movement classes, the tally, E3, and every qualified branch B1 to B7. `<exponentiale/>`
(still read as an unknown symbol: fallback). The field `written` (libSBML's print of the source, kept for the
reader; the exact values are in `exact_literals`). The frozen harness and its L2-C block. No aggregation code.

## 4. Development record

All development runs compared v0.3 with the frozen expectations, which were visible to the author. A pass in
development is therefore expected; the run of record adds reproducibility, not independence.

| Run | Code | Result |
| --- | --- | --- |
| 1 | first v0.3 | corrective cases 3,228 of 3,228; 125 controls as expected; against v0.2: 8 differences, all the description of the assignment of NC13. Cause: change 1 made libSBML print `root(n, x)` for a square root (addendum A1) |
| 2 | change 10 added | corrective 3,228 of 3,228; 133 controls; against v0.2: 0 differences in 344 blocks and runs; root probe as expected |
| 3 | changes 11 and 12 added | stopped by an error of mine (`K` where `KT` was meant), shown by the compartment probe |
| 4 | corrected | corrective 3,228 of 3,228; 142 controls; both probes as expected; against v0.2: 0 differences |
| 5 | full driver and decision script | 55 of 55 conditions. Decision script tested on two altered copies of this run: FAIL 53 of 55 and FAIL 51 of 55, on the altered conditions |

No expectation and no control was changed after it was hashed. Controls were added (addendum A1) for the three
findings, before the run of record.

## 5. Known limits of v0.3

- No level-set analysis: every dependency assignment of a known quantity is a fallback.
- The pairing handles a fixed list of MathML forms (S1.6). `<piecewise>` and anything outside the list is a
  fallback. Roots and logarithms other than `sqrt` and `log10` are fallbacks. This costs resolution on the cohort; I
  have not measured how much, because no cohort file was read.
- libSBML returns no tree for an integer literal beyond its range (probe of 12 December, on a MathML string). What
  either wrapper does with such a file was not run.
- `<pi/>` outside an exponential argument and `<exponentiale/>` anywhere are as in v0.2 (joint domain not
  established; fallback).
- The engine's reading of exponents (`nsimplify`) is the engine's. v0.3 does not correct it; it refuses to use an
  exponent whose file value differs from it.
