# TORUS — owner decisions D7 (2026-12-12, 21:25 UTC)

**How it arrived:** the reviewer's document "Integrated qualification acceptance and production preflight", forwarded
whole in the conversation, with no line typed by the owner. As with earlier forwarded reviews, its section 8
("Directive to forward to the authoring session") is acted on as the owner's instruction. This record summarises it;
the forwarded text is the authority.

## A. Qualification ruling
- Cohort driver v1 and integrated aggregation v1 + C1 accepted.
- Official disposition: PASS of record (26/26), supplemented by S1 PASS (5/5). The original decision alone did not
  establish every frozen requirement; that limitation and the original decision are kept unchanged.
- S1 is accepted as the completion of omitted checks, not a change in the acceptance criteria.
- The 797 direct component comparisons are distinguished from the one hash-only runner record.
- K9, K10 and K12 are approved as narrowly scoped tests of missing provenance and otherwise untested reporting states.
  No mock-generated scientific record is permitted in production.
- E1, E2 and aggregation correction C1 are accepted.
- The missing `--maps` argument is to be recorded as an append-only documentation erratum, without editing the frozen
  specification.
- The extraction path discrepancy is accepted by content identity, provided the production binding names the actual
  path and expected fingerprint.
- No further general qualification run is required.

## B. Authorised: production preflight only
1. Transfer the snapshot, Julia sources and prediction files.
2. Verify membership and fingerprints against the frozen inventory.
3. Complete the production bindings with absolute paths.
4. Generate the case table and maps with the corrected command.
5. Bind and hash the generated inputs.
6. Verify the historical accounting: both BIOMD 12 instances, both BIOMD 863 local copies, the runner.
7. Run `verify`.
8. Confirm the plan: A 3,756, B 626, C 1,553, D 4,375, total 10,310.
9. Verify the environment against the qualified one.
10. Establish the store, logging, persistence and cumulative budget accounting.

No scientific component may be invoked on a cohort model during preflight.

## C. Required clarifications
- the semantics of `--max-seconds 540`;
- whether an active task may exceed the chunk budget;
- how a cloud interruption is distinguished from a component timeout;
- how the cumulative 24 h budget persists across resumes;
- how the generated case table and maps are bound and verified;
- how mocks are excluded from production;
- how the v4.5 guard and timeout semantics are preserved.

Any substantive implementation defect is to be stopped on and reported, not repaired silently.

## D–E. Deliverables and stop
- The preflight deliverables listed in §D.
- Stop after preflight: no production pass, no cohort model execution, census, extraction rerun, solver call, engine or
  wrapper change, manuscript revision, packaging, commit or push.
- R1 remains failed.
