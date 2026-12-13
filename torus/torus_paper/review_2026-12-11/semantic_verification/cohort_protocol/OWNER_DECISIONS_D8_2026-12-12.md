# TORUS — owner decisions D8 (2026-12-12)

**Owner's adoption, typed by the owner, 21:56 UTC:** "i adopt D7 and D8, and authorise  you"

This followed my question: "Do you adopt D7 and D8, and authorise me to freeze the specification for driver v1.1,
implement it and run its qualification on fixtures only, stopping before any production pass?"

D7 (`OWNER_DECISIONS_D7_2026-12-12.md`) is thereby adopted by the owner. Its earlier record says it arrived as a
forwarded review; that record stays unchanged.

## D8 (the reviewer's "D8 Production Readiness Review", section 8, forwarded 21:50 UTC)

**A. Acceptance**
- The source, population, generated-input, binding, environment and task-plan preflight is accepted.
- Driver v1's qualification PASS of record and S1 PASS are preserved.
- E3-1 and E3-2 are accepted. E3-3 is accepted as a disclosure, not as permission to leave the differences unresolved.
- The source transfer, historical extraction and general scientific qualification are not repeated.
- Production execution remains unauthorised.

**B. Required correction: a narrowly scoped driver v1.1, leaving driver v1 unchanged**
- **B1 Process containment.** Contain worker processes and their descendants. Clean up reliably. Refuse a new launch
  until the previous execution is confirmed inactive; a process-name check alone is insufficient. Preserve the claim,
  retry, terminal-record and duplicate-record semantics.
- **B2 Cumulative budget.** Use conservative accounting across clean stops, crashes and interruptions, from durable
  start and termination evidence. Charge an upper bound, or stop for owner review, when the termination time is
  unknown. Reserve time for an active task and shutdown. This may live in an external supervisor. The per-model budget
  and the lost-attempt policy stay unchanged.
- **B3 CA-1 guard integration.** Persist and sync the guard before acknowledging the worker. Keep the guard evidence
  through a timeout, a worker crash or a driver interruption. Keep the 60 s preflight and the 240 s charging rules. Do
  not modify the engine; if its interface does not allow a faithful integration, stop and report.

**C. Execution provenance**
- Keep the `record_id` convention.
- Keep full-file fingerprints of records, claims, logs and guard evidence at checkpoints.
- Keep component crashes and twice-lost processes apart in the execution report, without changing the aggregation.
- Pin the production bindings file. Keep refusing mocks in production.

**D. Qualification**
- Freeze the correction specification, expected outcomes and coverage matrix before implementation.
- Required controls:
  1. abrupt termination;
  2. descendant cleanup and refusal to resume;
  3. resume and the one-retry rule;
  4. clean-stop and interrupted budget accounting;
  5. refusal when the budget is short;
  6. guard persisted before acknowledgement;
  7. guard kept after a timeout, a crash and an interruption;
  8. CA-1 timing boundaries.
- Rerun the integrated qualification and S1 against v1.1.
- Any change to payloads, populations, verdicts or aggregation must be explained; version provenance and execution
  metadata are distinguished from scientific changes.

**E. Deliverables**
- The correction specification, the exact diff, pre-run fingerprints, results, the decision, the post-run integrity
  record and the updated launch procedure.
- The production bindings are revalidated; unchanged generated inputs are not rebuilt.

**F. Stop**
- No production pass, cohort execution, extraction rerun, solver call, engine or wrapper modification, endpoint
  change, manuscript revision, packaging, commit or push.
- R1 remains failed.

## A driver v1 defect found while preparing v1.1 (reported, not repaired in v1)

The 50 v4.5 reconstruction records of pass D changed `record_id` between two v1 runs on the same fixtures: the
qualification run of record and development run 3. The only differing content is
`payload.detail.rerun.guard.t_compare_start_ns`, a monotonic clock reading that engine v4.5 puts into its guard message
and that v1 copies into the payload. So the v1 identity rule (specification §7: scientific content enters the
identity; only seconds, error and attempt are excluded) does not give deterministic identities for v4.5
reconstructions. Q10 tested determinism on passes A and B only, so the v1 qualification did not detect it. It falls
within B3 (guard handling), and v1.1 corrects it.
