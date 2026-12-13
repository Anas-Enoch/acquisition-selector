# TORUS cohort semantic audit — owner-decision supplement D3

12 December 2026. Append-only. It records the directive "D2 Corrective Specification Approval", forwarded by the
owner on 12 December 2026 at 17:04 UTC as an attached review with no words of his own. It is acted on as his
request. It alters no earlier frozen document, expectation, wrapper or result.

**Caveat on adoption.** Decision 1 below ("adopt the outstanding D1 rulings") stands inside the forwarded text. The
owner has still not stated the adoption in his own words. D1 and D3 are recorded as adopted by forwarding; if he
means otherwise, this record is the place to correct.

## 1. Decisions recorded

1. The outstanding D1 rulings are adopted (rule W2 within its implemented scope; auxiliary classes under the
   elimination-first convention; identically-zero denominators).
2. A numerical literal of the SBML source denotes its exact decimal value, for the compatibility audit. This
   interpretation applies to the declared assignment semantics. It does not certify the engine's interpretation of
   the complete SBML dynamics.
3. The eleven corrective cases and their expectations are approved as frozen (`b007cdf2…`).
4. The replacement of the ruling's discriminating example by the two-module model is approved.
5. Numbers on exact paths are read from the XML text; rule W2 refuses floating-point arithmetic as proof.
6. The constant-assignment branch of C1 is kept, subject to a safeguard: absence of free symbols after
   simplification does not establish absence of domain constraints (`c1 := 3·(p1 − 1)/(p1 − 1)`).
7. The historical extraction report is accepted and the extraction stage is closed. Both outputs and all failed
   instances are preserved; nothing is regenerated or repaired; BIOMD 12 stays in the historical denominator.

## 2. Safeguard required before implementation

Written restrictions preserved, including those inherited through auxiliary elimination; a finite, real and
admissible assigned value; the eliminated known target never a free coordinate; for fixed exponents, exact agreement
with the effective exponent the engine used (equality after double rounding is insufficient); numerical provenance
established before simplification; structural correspondence between XML literals and the expression tree (count,
order and rounded value are consistency checks only); conservative fallback wherever these cannot be established.
Existing qualified paths are to be demonstrated, not duplicated. Recorded append-only, with minimal function-level
controls, without modifying D2 or its eleven expectations:
`corrective_qualification_v1_S1/SAFEGUARD_CLARIFICATION_S1_2026-12-12.md` and `SAFEGUARD_CONTROLS_S1.json`.

## 3. Authorised

Verification of frozen integrity; unchanged wrapper v0.2 on the frozen corrective cases, complete baseline kept,
every prediction mismatch reported; the safeguard and its controls recorded and hashed before implementation;
wrapper v0.3 restricted to C1 and C2; the regression, branch and corrective suites for both engines, both SBML
levels and both contracts; verification of exact provenance and of all W2 controls; a qualification report, a change
ledger and a hashed deliverables manifest. Expectations are not changed to obtain a pass. All earlier PASS and FAIL
records are preserved. Stop after the corrective qualification.

## 4. Not authorised

Production aggregation; cohort execution; a selective census; an extraction rerun; an identifiability solver call;
engine modification; manuscript revision; packaging; commit; push. R1 remains failed.
