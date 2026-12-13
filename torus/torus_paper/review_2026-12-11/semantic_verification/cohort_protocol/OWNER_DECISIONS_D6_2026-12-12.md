# TORUS cohort semantic audit — owner decisions D6

12 December 2026, 19:41 UTC. Append-only. D1–D5, D5-E1 and every frozen file are unchanged.

## 1. The owner's own words (typed message, 19:41)

> I explicitly adopt D1, D3, D4 and D5, accept D5-E1, approve the D6 rulings, and authorise cohort-driver
> implementation and integrated qualification under the stated restrictions.

So the owner's personal adoption of D1, D3, D4 and D5, outstanding since D3, is recorded here, together with
acceptance of erratum D5-E1. The rulings themselves arrived as an attached text, "TORUS — D6 Aggregation Acceptance and
Cohort Driver Authorisation", summarised in section 2. The owner's message approves them.

## 2. Rulings (summary of the attached text)

**A. Aggregation.** Production aggregation v1 is accepted: PASS under D5 and D5-E1. D5-E1 is approved as a correction of a
factual count from frozen historical sources, not a change of the acceptance criterion. The original expectations and
the original failed comparison are preserved. Historical error rows are to be distinguished from distinct failed model
instances. The five readings of the report (§5) are accepted, subject to five conditions:
- dependent targets means in-scope coordinate dependency targets;
- auxiliary targets remain relevant to P2 membership;
- identically zero movement is not parameter movement;
- missing required provenance cannot constitute a provenance match;
- every standalone v4.5 table retains the failed R1 limitation.

**B. Previously untested cases.** Three conservative dispositions are approved:
- missing reconstruction evidence → "not computed", with any separately available evidence preserved;
- no applicable summary row → "no row applies", with the reason and the six underlying columns retained;
- a comparator outside R5 → "status not determined by R5", with the available evidence retained.

None of them is agreement or disagreement by itself. For invariant I8, explicit unclassified accounting is to be told
apart from silent omission. The three cases are to be covered in the integrated qualification. Aggregation v1 is
frozen as qualified. It may be modified only by a minimal correction needed for these rulings, separately recorded,
hashed and regression-tested. No standalone aggregation campaign.

**C. Authorised.** Cohort-driver specification, implementation and qualification, integrated with the qualified
aggregator. Frozen before implementation:
- the driver contract and the pass A–D mapping;
- bindings;
- input inventory and record-production rules;
- execution, timeout, crash, retry and resume semantics;
- applicability and missingness;
- environment and provenance;
- qualification cases, expected outcomes and decision criteria.

Development and qualification use existing fixtures, synthetic records and controlled failure injections, and execute
no cohort model. The driver implements the frozen protocol and introduces no new scientific endpoint.

**D. Minimum qualification requirements.** Fourteen requirements (D1–D14 in the driver specification), including real
execution of the frozen components on qualified fixtures. Mocks are used only for timeout, crash, interruption and
corruption tests, and are labelled as mocks.

**E. Deliverables.** The driver specification, coverage matrix, implementation manifest, qualification results,
decision, change ledger, integrity record and hashed deliverables manifest. The frozen driver specification and the
record schema are attached in full. The anticipated production commands, pass order, resources and stopping
conditions are given without executing the cohort.

**F. Stop.** Stop after integrated driver–aggregator qualification. No production cohort execution, no selective
census, no extraction rerun, no new identifiability solver call, no engine or wrapper modification, no manuscript
revision, no packaging, commit or push. R1 remains failed.

## 3. Facts recorded before the specification (read-only, this session)

- Census seed: `torus_summary.json` of the v4.3 run (`fb04967e…`) and of the v4.5 run (`80e0df08…`) both record
  `seed: 20261011`, with code hashes equal to engines v4.3 and v4.5.
- E3 is coded and qualified, contrary to the last sentence of A2 §7, which predates the wrapper acceptance. The frozen
  wrapper file `cw_accept.py` (`695a0655…`, in `WRAPPER_v0.3.sha256`) holds `e3_hash`. Its run of record
  (`96848931…`) reports E3 qualified: 64 of 64 hashes equal to item 3, saturation 69/69, coordinate order 67/67, and
  the dimension-zero control.
- L1-H. The harness specification v0.3 §3.4 defines it against a libSBML-only evaluation of each assignment formula.
  The frozen harness formed it only against hand-typed formulas of the fixtures. No frozen component forms it for a
  cohort model.
- The snapshot on the Mac: 1,058 SBML files, 180 MB, 15.5 MB compressed.
