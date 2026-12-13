# TORUS cohort semantic audit — owner-decision supplement D2

12 December 2026. Append-only. It records the ruling "D2 Defect Ruling and Extraction Continuation", forwarded by the
owner on 12 December 2026 at 16:39 UTC together with his own instruction "Historical Extraction Post-Run
Verification", which authorises the work "as authorised in D2". D2 is therefore recorded as adopted by the owner's own
words. It alters no earlier frozen document, expectation, wrapper or result.

The adoption of the rulings of supplement D1 was recorded there by inference from forwarding. The owner has not
confirmed or withdrawn that; the caveat stands.

## 1. Standing decisions

1. Wrapper v0.2's branch qualification stays PASS of record, 35 of 35, against its frozen expectations. It does not
   establish correctness on branches those expectations did not exercise.
2. **Production clearance of wrapper v0.2 is withdrawn**, because of the demonstrated known-target false certificate
   and the unqualified floating-point proof path.
3. Wrapper v0.1 FAIL, E1 PASS, B1, D1 and every earlier frozen record are preserved. R1 remains failed.

## 2. Known-target defect

Accepted. For `dx/dt = p1 − k1·x^n`, `n := p1`, `n` fixed at 2: the assignment and the fixed exponent impose `p1 = 2`;
the compatible scaling algebra has dimension 0; wrapper v0.2 certifies dimension 1. The assignment of a known quantity
cannot be discarded because its target is outside the TORUS coordinates. Correction: conservative detection and
fallback for known-target assignments whose compatibility has not been established, for known compartments as well as
fixed exponents. No general level-set symmetry solver.

## 3. Exact arithmetic defect

Accepted. The floating-point parsing path is incompatible with exact certificate claims. Rule W2 remains approved
mathematically; its implementation must establish exact rational provenance before issuing a witness. Exact decimal
cancellation must be tested (`0.1 + 0.2 − 0.3` is exactly zero under the declared decimal-rational interpretation).
Written denominator restrictions are preserved before simplification. An already rounded floating-point result is not
rationalised and described as the original value. If exact interpretation cannot be established: conservative
fallback. The frozen harness and frozen L2-C are unchanged; their limitations are recorded separately.

## 4. Authorised and done under D2

- Historical Julia extraction completed by the owner and verified: `HISTORICAL_EXTRACTION_REPORT_v1.md`
  (deliverables manifest `d0781737…`). Execution: both exit 0. Extraction: 490 of 492 historical instances, 2 of 2
  local copies; 2 failures (BIOMD 12, BM2-B). Equivalence with TORUS: not tested.
- Corrective specification and hand-derived expectations for wrapper v0.3 prepared, for the two defects only, frozen
  before any wrapper modification, and returned for approval: `corrective_qualification_v1/`.

## 5. Not authorised

Implementation of wrapper v0.3 before approval of the specification and expectations; any wrapper modification; the
cohort audit; any cohort model execution; a selective census of the initial-assignment subset; an identifiability
solver call; engine modification; manuscript change; packaging; commit; push. The production aggregation remains
unqualified.
