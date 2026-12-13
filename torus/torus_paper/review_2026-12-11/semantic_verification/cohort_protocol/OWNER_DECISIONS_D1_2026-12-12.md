# TORUS cohort semantic audit — owner-decision supplement D1

12 December 2026. Append-only. It records the rulings of the directive "Final Qualification Ruling and Historical
Extraction Authorisation", forwarded by the owner on 12 December 2026 at 16:13 UTC. It alters no earlier frozen
document, expectation, wrapper or result.

Standing of the text. The directive was written by the owner's reviewer, whose own note says that the
elimination-first interpretation, the known-quantity precedence check and the undefined-expression clarification
"require the owner's adoption". The owner forwarded the directive without change; it is recorded here as adopted on
that basis. If any item below is not the owner's ruling, it must be withdrawn by a later dated supplement.

## 1. Qualification decisions

1. Wrapper v0.2 branch qualification is accepted: PASS, 35 of 35 conditions (`QUALIFICATION_DECISION_v0.2.json`,
   `084ba9f4…`; deliverables `0702763f…`).
2. The acceptance of wrapper v0.1 remains FAIL of record. Corrective acceptance E1 remains PASS and closed.
3. The correction of the B7 control and the additional two-module control (B7b) are accepted.
4. The planned fixture-qualification phase is closed. No additional general fixture campaign is authorised.
5. The thousands of comparisons are correlated assertions over a small collection of models and are not independent
   validation experiments.

## 2. Rule W2

Approved within the implemented scope of `CHANGE_LEDGER_v0.2.md`, section 2: established joint domain, no remaining
auxiliary, no fallback, exponential terms only, no restriction polynomial in scope, integer-normalised direction,
`λ = 2`.

Justification (classical, not a new result): for a positive integer `D`, `t = e^(1/D)` is transcendental, because
`t^D = e` and algebraic numbers are closed under multiplication; hence no non-zero rational function over `Q` vanishes
at `t`.

Boundaries: the rationality of every exponential argument must hold after exact evaluation and substitution. No
approximate rationalisation, no unsupported nested exponential argument (`e^e`, `e^sqrt(2)`, `e^sin(1)`), no extension
of the rule.

## 3. Auxiliary classes

Approved under the frozen elimination-first convention.

| Status of the auxiliary | Treatment |
| --- | --- |
| Known under the experimental contract (compartment size, fixed exponent) | substitute its fixed value |
| Dependent auxiliary | eliminate according to A1 |
| Remaining, genuinely free global parameter | an auxiliary scaling weight is permitted |
| Unestablished status | conservative fallback |

1. Known quantities take precedence over the free-global-parameter classification. A global parameter fixed by the
   exponent policy does not become scalable because no assignment or rule targets it.
2. Contract a is an elimination-first, value-relaxed hybrid. It is not the experiment obtained by freeing every
   value-setting assignment before eliminating auxiliaries; the two operations do not commute (`q := 3`,
   `p1 := q*p2`: eliminating first gives `w_p1 = w_p2`; freeing first gives no restriction on the pair).
3. The precedence is to be confirmed by read-only inspection of wrapper v0.2 before cohort execution, and any
   discrepancy reported without modifying the wrapper. Done: `KNOWN_QUANTITY_PRECEDENCE_INSPECTION_v0.2.md`.

## 4. Identically zero denominator

Approved. An undefined expression is not a value-setting assignment and cannot be relaxed on that basis. This differs
from the A1 rule that removes a value-setting assignment together with its restrictions: the expression never
qualifies as value-setting. Reporting:

- status "no admissible configuration";
- compatible dimension and retention ratio undefined for the audit endpoint;
- no contribution to dimension or ratio aggregates;
- the block is retained in population counts and failure-status counts.

A fixed-zero configuration is admissible only under a base domain that allows zero. The exact dimension of case B6d
under contract b must not be presented as a result on a strictly positive orthant.

## 5. Distinctions the cohort audit must keep

Compatible scaling weights, actual parameter movement and non-identifiability certificates are three different
quantities. A high retention ratio alone does not show that the original certificates survive.

## 6. What is authorised next, and what is not

Authorised: the historical Julia extraction stage only, with the frozen inventory, sources, declared symbol maps,
extraction script and environment requirements; no `assess_identifiability` call, no new SI.jl benchmark run, no
modification of a historical source file; instances not deduplicated because their bytes are identical; the actual
Julia environment recorded, with no claim of historical environment identity where provenance is missing.

Not authorised: any cohort endpoint computation, including a selective run on the initial-assignment subset; engine
change; wrapper modification; manuscript revision; packaging; commit; push.

Standing statements: the production cohort aggregation is not qualified, and the minimal B3 tally is not its
qualification. E3 is fixture-qualified only; correspondence with the historical fingerprints is a cohort endpoint.
The frequency and the reasons of conservative fallbacks are to be reported, in particular in the initial-assignment
population. R1 remains failed.
