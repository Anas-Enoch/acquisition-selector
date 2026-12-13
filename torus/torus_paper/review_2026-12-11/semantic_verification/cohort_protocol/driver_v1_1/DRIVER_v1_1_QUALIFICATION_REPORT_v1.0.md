# TORUS cohort driver v1.1 — bounded execution-integrity correction: qualification report v1.0

**Date:** 2026-12-12. **Authority:** D8, adopted by the owner at 21:56 UTC (`OWNER_DECISIONS_D8_2026-12-12.md`).
**Author:** one author wrote the correction specification, the expectations, the code and the qualification scripts.
This is not independent verification.
**Stop:** after this report. No production pass, cohort execution, extraction rerun, solver call, engine or wrapper
modification, endpoint change, manuscript revision, packaging, commit or push. R1 remains failed.

## 0. Decision

| | |
| --- | --- |
| Decision of record (`decide_driver_v1_1.py`, hashed before the run) | **PASS**: 15 of 15 criteria (frozen inputs, V1–V14) |
| Run of record | 22:37:02–22:47:06Z, 604.5 s, exit 0, no driver process left |
| V13 regression | v1 qualification 26/26 PASS and S1 5/5, against v1.1 |
| V14 | 798 records: the only differences from v1's run of record are the 50 declared ones; aggregation output byte-identical (`2a1cf971…`) |
| Errata to the frozen expectations | E1 (V8-3 timings; found by reasoning before any run) and E2 (V4(a) chunk; found by development run 1). Both were frozen and verified on the Mac before the run of record. |
| A driver v1 defect found and corrected inside B3 | the identities of v4.5 reconstruction records contained a clock reading, so v1's identity rule did not hold for them. v1's Q10 tested passes A and B only. |
| Production bindings | revalidated against v1.1 without rebuilding anything (§6) |

What this qualifies: the driver's own execution behaviour, as specified. That covers containment, conservative budget
accounting, the CA-1 guard and timing integration, deterministic identities and checkpoint provenance. It shows these
on fixtures in this workspace. It does not verify the mathematics of any component, and it does not predict
cohort-scale timings.

## 1. What changed (exact diff: `DIFF_cohort_driver_v1_to_v1_1.diff`; produced by `apply_v1_1_patch.py`, 23 asserted replacements)

| Item | Change |
| --- | --- |
| B1 containment | The driver becomes a session leader, or refuses with exit 2. It writes a durable start line and an end line in `<out>.exec/executions.jsonl`. Every child, and the heartbeat process, carries a parent-death signal (`SIGKILL`). Before any task, every earlier unconfirmed execution's session is checked by session id in `/proc`, with a 5 s grace; if processes remain, the driver refuses with exit 5. The new `cleanup` command kills a leftover session and confirms that none remains. |
| B2 budget | The heartbeat appends every 15 s to `<out>.exec/heartbeat/`. `run --deadline EPOCH`: no task starts at or after it. `supervise.py` (new) adds `budget` (exact charge for executions that ended themselves; last heartbeat + 20 s as an upper bound otherwise; `cleaned` charged to the cleanup), `launch` (pin, active check, window = min(chunk, R − 960), refusal under 60 s, driver in its own session with a deadline, checkpoint at the end), `checkpoint` and `report`. |
| B3 CA-1 guard | A real fork-context `Event` is the acknowledgement. The guard is appended and synced to `<out>/guard/<pass>.jsonl` before the event is set, followed by an ack line. Engine v4.5's charging is applied: 60 s from launch to acknowledgement, and (now − launch) − (ack − comparison start) against 240 s. Every v4.5 reconstruction record carries `execution.guard` (status, phase, reason, content), whatever its status, lost processes included. |
| Identity | `payload.detail.rerun.guard` no longer contains `t_compare_start_ns`, which is kept byte for byte in the guard store. Schema document v1.2. |
| Unchanged | `drv_components.py`, `build_case_table.py`, bindings, limits, per-model budget, claim, retry and lost-process rules, applicability, aggregation v1 + C1, every frozen component. Driver v1 is unchanged on disk (5/5). |

## 2. Errata and development runs (disclosed)

- **E1, V8-3, found before any run, by checking the timings:** the frozen timings (pre 2.0 s + comparison 0.2 s under
  a 2 s preflight) would have tripped the preflight limit first. Corrected to pre 1.4 s, post 2.0 s, with the same
  expected outcome. Frozen at 22:11:16Z.
- **E2, V4(a), found by development run 1 at 22:14Z:** a 20 s chunk is always refused by the frozen 60 s minimum
  window, so the control could not run. Corrected to 60 s, with the same expected outcome. Frozen at 22:19:59Z.
- **Development run 1** stopped at V4(a) (E2).
- **Development run 2** passed everything except V6, which failed through a bug in my qualification script: the mock
  took its key from the expectations' `task` field. I fixed the script, checked V6 alone, and then hashed everything.
  No qualification outcome is taken from a development run.

## 3. Results of the run of record (`qualification_run/v1_1_results.json`)

| Id | Expected (frozen, with E1 and E2) | Observed |
| --- | --- | --- |
| V1 | session empty within 3 s of the driver's `SIGKILL`; resume confirms the execution lost and completes the task as attempt 2 | empty after 0.05 s; confirmed `lost`; attempt 2 completed |
| V2 | grandchild survives; `run` exit 5 with no new claim; `cleanup` exit 0, killed ≥ 1; then attempt 2 completes | 4 processes before the kill, 1 after (the grandchild); exit 5, 0 new claims; cleanup killed 1, confirmed; attempt 2 completed |
| V3 | one kill: 8 records, one open claim, attempt 2, identities as uninterrupted, no duplicate; two kills: lost process, then nothing runs | as expected |
| V4 | (a) exact charge = end − start, `clean stop` or `run end`; (b) charge − true elapsed time in [0, 21] s, upper bound | (a) 10.5 s exact, `run end`; (b) elapsed 36.1 s, charged 50.1 s, +13.9 s, upper bound |
| V5 | refusal exit 6 with no execution; otherwise deadline ≤ launch + R − 960 | exit 6, 0 starts; launch with a 140 s window (R = 1,100 s) |
| V6 | the mock worker sees its guard line before its acknowledgement; 50 real v4.5 reconstructions with guard, then ack, in order | seen; 50 of 50 |
| V7 | (a) time limit "engine analysis limit 3 s", guard completed, phase analysis; (b) crash "worker died (exit code 137)", guard completed; (c) guard lines for attempts 1 and 2, completed as attempt 2; (d) lost process, guard completed, phase `lost process` | as expected in all four |
| V8 | V8-1 completed; V8-2 "preflight limit 2 s", no guard line; V8-3 "engine analysis limit 3 s" (start-up charged); V8-4 completed; V8-5 completed (comparison refunded) | as expected in all five |
| V9 | pass D twice on six members: identical identities and payloads | 42 records, 6 v4.5 reconstructions, identical |
| V10 | wrong pin exit 7, no launch; mock variable with production bindings exit 2 | 7, no launch; 2 |
| V11 | lost processes apart from component crashes | V3b 1 lost; V7b 1 component; V7d 1 lost; V7a 1 engine analysis time limit; report equals direct count |
| V12 | checkpoint covers records, claims, log, environment, executions, heartbeats; hashes equal | 8 files, all covered, all equal |
| V13 | v1 qualification 26/26 and S1 5/5 against v1.1 | PASS 26/26; S1 5/5 |
| V14 | payloads equal except the 50 guard timestamps; `execution.guard` on those 50 only; aggregation identical | 798 records, 0 unexplained, 50 and 50, aggregation identical |

## 4. The v1 identity defect

Two v1 runs on the same fixtures gave different identities for all 50 v4.5 reconstruction records. Every other record
kept its identity. The cause was `payload.detail.rerun.guard.t_compare_start_ns`, a monotonic clock reading.
- **Reach:** the v1 qualification decision stands as recorded: its criteria did not test pass D identities.
- **Consequence:** a production run under v1 would have produced v4.5 reconstruction identities that no rerun could
  reproduce.
- **Correction:** v1.1 removes the timestamp from the record and keeps it in the guard store. V9 shows the identities
  are now deterministic.

## 5. Integrity (details in `POST_RUN_INTEGRITY_DRIVER_v1_1.md`)

In the cloud, after the run, every freeze, pre-run and deliverables manifest verifies with no content failure:
- the new supplements D8_SPEC (5/5), D8_SPEC_E1 (2/2) and D8_SPEC_E2 (2/2), and the v1.1 pre-run (11/11);
- driver v1 (5/5), its deliverables (114/114) and the preflight (514/514);
- harness 8/8, wrapper 7/7, engines as bound.

COHORT_FREEZE v1.0 (40/57) and supplement D1 (13/17) are partial in the cloud only because the cloud mirror does not
hold their other files; they verify in full on the Mac. The Mac check after delivery is reported with the delivery.

## 6. Production bindings revalidated against v1.1 (`revalidation/REVALIDATION_OUTPUT.txt`)

- **Bindings:** `B_PROD.json` hash equals the pin `11e9abfb…`; `verify` exits 0.
- **Plans:** A 3,756, B 626, C 1,553, D 4,375 (10,310).
- **Mocks:** the mock variable with production bindings is refused (exit 2).
- **Generated inputs:** the 495 (case table and 494 maps) are unchanged and were not rebuilt.
- **Store:** no production store or execution folder exists.

## 7. Updated production launch procedure (anticipated; not executed)

Working directory `/mnt/user-data/outputs/torus_cohort_protocol/driver_v1_1`, with:

```
PY=/home/claude/semver/venv/bin/python
B=/home/claude/torus_production/B_PROD.json
PIN=11e9abfba12c5923526d3fc424e3b19849767cdfa329a887fcbbd8f35868b2f2
RUN=/home/claude/torus_production/RUN
LL=/home/claude/torus_production/launch_logs
```

Before every chunk:

```
(cd .. && grep -v '^#' driver_v1_1/DRIVER_v1_1_PRE_RUN.sha256 | sed 's#  torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/#  #' | sha256sum -c -)
$PY -I -B impl/supervise.py budget --out $RUN
pgrep -af cohort_driver.py
```

These must give 11/11 OK and `active: []`; the last line must show nothing (secondary protection). If `budget` shows
an active execution and no chunk is meant to be running, a leftover is present: run
`$PY -I -B impl/cohort_driver.py cleanup --out $RUN` (exit 0), then `budget` again. Never run `cleanup` while a chunk is
running: it kills its session.

Chunk (pass A shown; B, C and D in that order, each when the previous one is complete):

```
mkdir -p $LL
(nohup $PY -I -B impl/supervise.py launch --bindings $B --pin $PIN --pass A --out $RUN --chunk 2400 > $LL/A_$(date -u +%Y%m%dT%H%M%SZ).txt 2>&1 &)
```

The supervisor:
1. checks the pin (exit 7) and refuses while an execution is active (exit 5);
2. computes the remaining budget `R` and refuses with exit 6 if `min(2400, R − 960) < 60`;
3. starts the driver in its own session with a deadline, without the mock variable;
4. writes a checkpoint when the driver ends.

A chunk lasts at most its window plus 960 s (about 56 minutes for 2,400 s). While it runs, poll
`$PY -I -B impl/cohort_driver.py status --out $RUN` and `supervise.py budget`, and do not end the session.

**Completion and resume:**
- A pass is complete when its terminal count equals its planned count (3,756, 626, 1,553, 4,375) with no open claim.
- Resume is the same launch: terminal records are skipped, one lost claim reruns as attempt 2, and two are written as
  a lost process.
- After each pass, run `supervise.py report --out $RUN`, then archive `RUN` and `RUN.exec` and deliver them to the Mac.
- After D, run `$PY -I -B impl/cohort_driver.py aggregate --bindings $B --out $RUN`.

## 8. Limits

- **One author;** not independent.
- **Mocks** show how the driver handles supplied states, not that the frozen components produce them.
- **Containment** relies on Linux `PR_SET_PDEATHSIG` and session ids, shown in this workspace only. A whole-workspace
  stop ends every process anyway.
- **The budget upper bound** assumes the heartbeat runs while the driver lives. If the workspace pauses with the driver
  alive, the paused time is charged, which errs high.
- **Boundary timeouts** near 240 s can still differ from the census of record, which ran on macOS under `spawn` and on
  other hardware. The charging rule is now the engine's; the machine is not.
- **Starting the driver directly from an interactive shell** is refused (exit 2), because a process-group leader
  cannot start its own session. Production goes through the supervisor.
- **R1 remains failed.** v1.1 is not used to revisit it.

## 9. For the owner

1. Accept or reject driver v1.1 (PASS of record, 15/15).
2. Production execution stays unauthorised; D8 §F's stop holds. Launching it is your decision.
