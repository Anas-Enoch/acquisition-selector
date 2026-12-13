# Fixture qualification report v1.0 — erratum E1

12 December 2026. The v1.0 report (`a98aef0c…`) and its results are kept unchanged. This erratum corrects two
statements in it. The verdict of v1.0, "qualification did not pass", is unchanged.

## 1. "18 of 19 mutations" overstated the result

Section 1 of v1.0 counted mutations, and Section 8 used comparisons on the parser's reading for some expectations
that the specification defines on the model Julia constructs. Counted per mutation and required block (v0.2 Part VI,
v0.3 Section 6, amendment A1), the v1.0 run gives:

| # | Required block | Expected | Observed in v1.0 | Outcome |
| --- | --- | --- | --- | --- |
| 1 | L1-D | FAIL | FAIL | matched |
| 2 | L1-D | FAIL | FAIL | matched |
| 3 | L1-E | FAIL | FAIL | matched |
| 4 | L1-B | FAIL | FAIL | matched |
| 4 | L1-C | FAIL | UNRESOLVED | mismatched |
| 5 | L1-C | FAIL | FAIL | matched |
| 6 | L1-D | FAIL | FAIL | matched |
| 7 | L1-C | FAIL | FAIL | matched |
| 8 | L1-B | FAIL | FAIL | matched |
| 9 | manifest | INCONSISTENT | INCONSISTENT | matched |
| 10 | manifest | INCONSISTENT | INCONSISTENT | matched |
| 11 | manifest | row differs | row differs | matched |
| 12 | L3-H | FAIL | FAIL | matched (L3-H is defined on the source text) |
| 13 | L3-G | FAIL | FAIL | matched, on the parser's reading |
| 14 | L3-G | FAIL | FAIL | matched, on the parser's reading |
| 15a | L3-A | FAIL | FAIL | matched |
| 15a | L3-D | PASS | — | unexecuted (needs Julia) |
| 15a | L3-E | FAIL | — | unexecuted (needs Julia; the parser-based comparison is not L3-E) |
| 15b | L3-B | FAIL | FAIL | matched |
| 15b | manifest | INCONSISTENT | INCONSISTENT | matched, comparator role from the parser |
| 15c | L3-E | FAIL | — | unexecuted (needs Julia) |
| 15c | manifest | INCONSISTENT | INCONSISTENT | matched, comparator role from the parser |
| 15d | L3-D | PASS | — | unexecuted (needs Julia) |
| 15d | L3-E | PASS | — | unexecuted (needs Julia) |
| 15d | no flag elsewhere (v0.3, Section 6) | none | L3-B FAIL, L3-G PARTIAL, manifest INCONSISTENT | mismatched |
| 16 | L2-C invariance | check fails | check fails | matched |

**26 rows: 19 matched, 2 mismatched, 5 unexecuted.** "18 of 19 mutations" in Section 1 of v1.0 is withdrawn.

## 2. "Exact witness" for FIA6_nonrational

Section 6 of v1.0 says that "one exact witness (50 digits, relative difference 0.60) shows a direction that breaks
`p2 = exp(p1)`". The evaluation was numerical, at 50 digits; it is not exact. Corrected statement, with the three
quantities kept apart:

| Quantity | Value | Basis |
| --- | --- | --- |
| analytic dimension of the constraint-preserving subspace | 0 | tangency of a diagonal scaling to `p2 = exp(p1)` requires `w2 p2 = exp(p1) w1 p1`, so `w2 = w1 p1` for every `p1 > 0`, so `w1 = w2 = 0` |
| harness interval | 0 to 1 | certified compatible dimension 0; the harness cannot prove the upper bound 0 |
| numerical observation | one direction of the algebra changes the relation by a relative 0.60 | evaluation at 50 digits at one point |

The numerical observation is consistent with the analytic dimension. It is not a proof of it.
