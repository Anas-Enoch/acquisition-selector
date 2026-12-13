# TORUS cohort semantic audit — owner-decision supplement D4

12 December 2026. Append-only. It records the reviewer decision "v0.3 Acceptance and Production Aggregation
Authorisation", forwarded by the owner on 12 December 2026 at 18:20 UTC as an attached review, with no words of his
own. It is acted on as his request. It alters no earlier frozen document, expectation, wrapper or result.

**Owner adoption still outstanding.** The review asks the owner to add, in his own words, a sentence adopting D1
and D3. The forwarded message does not contain it. D1, D3 and this supplement D4 therefore remain recorded **by
forwarding only**. The reviewer states that it cannot substitute for the owner's adoption. This record is the place
for that adoption to be added.

## 1. Rulings recorded

1. Wrapper v0.3's corrective qualification is accepted: PASS, 55 of 55 conditions, under D2, D3, safeguard S1 and
   addendum A1. **v0.3 is frozen as qualified** (`WRAPPER_v0.3.sha256` `52dc5ece…`). No further corrective run.
2. All three changes of addendum A1 are approved: fallback for root and logarithm forms that are not read; every
   compartment a known quantity as the target of an initial assignment; fallback for rule-defined known quantities.
   The third is a preventive safeguard, not a demonstrated defect.
3. S1.7 (`<pi/>` inside an exponential argument) is approved within its stated scope and the joint-domain
   requirements.
4. The separate treatment of `version` and `seconds` under S1 §6 is approved. New scientific and provenance fields
   remain subject to their own checks.
5. The pass is fixture qualification and reproducibility. It is **not independent validation**: the code was
   written with the expectations in view. The 17,284 compared values are correlated checks, not independent
   experiments. This distinction is to be kept in any later text.
6. The frozen L2-C block is a historical comparator only and never overrides the v0.3 endpoint.
7. Production clearance of v0.3 remains contingent on the qualification of the production aggregation.

## 2. Verified after the ruling

The addendum stated that the frozen L2-C block, under contract b on the root probe, reaches the right dimension on
the wrong subspace. That sentence had been derived by hand. It has now been read from the frozen block's own output
(`check_l2c_subspace_root_probe.py`, both engines): its compatible subspace moves `p1` only
(`support_compatible = [p1]`), while the true subspace `span(m1 + m2)` moves `p1` and `p2`. [verified]

## 3. Correction to the extraction report (wording only)

The historical extraction report (`33333f1b…`) calls the two BM2-B instances of BIOMD 12 "failed". The protocol of
record prescribes the label (A2 §3): "same error text at construction", the historical stage staying unknown.
Checked today on the owner's Mac: the historical result files `bm2b_sijl/sijl_results.tsv` (`ef996036…`) and its
backup keep, for both instances, only the first line of the tool error, and that line is identical to the first
line of today's construction error. The report is not edited; the aggregation uses the protocol's label, and both
instances stay in every historical denominator as "not constructed".

## 4. Authorised

Production aggregation specification, implementation and qualification only, on synthetic records and already
qualified fixture outputs. Before implementation: the aggregation contract, input schema, expected outputs,
population accounting and hand-derived cases are frozen. A new scientific convention is returned for approval,
not chosen silently. Stop after the aggregation qualification.

## 5. Not authorised

Cohort execution, a selective census, an extraction rerun, an identifiability solver call, engine modification,
manuscript revision, packaging, commit, push. R1 remains failed.
