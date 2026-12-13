# TORUS cohort driver v1.1 — coverage matrix (frozen with the correction specification)

| D8 item | Requirement | Tested by | Not shown |
| --- | --- | --- | --- |
| B1 / D-1 | abrupt driver termination leaves no computation | V1 (SIGKILL during a child's computation; session empty within 3 s) | termination of the whole workspace, which ends every process |
| B1 / D-2 | descendants contained; resume refused while previous computation remains; cleanup confirmed | V2 (a grandchild without a parent-death signal survives; `run` refuses with exit 5; `cleanup` kills and confirms; `run` proceeds) | descendants that leave the session (no frozen component does) |
| B1 / D-3 | resume after interruption keeps completed records and the one-retry rule | V3 (one kill: attempt 2, identities as uninterrupted; two kills: terminal lost process; then nothing runs) | — |
| B2 / D-4 | conservative cumulative accounting over clean stops and interruptions | V4 (a: exact for a clean execution; b: at least the true elapsed time, at most 21 s more, flagged) | a heartbeat process stalled while its driver lives (charged to cleanup when it blocks resume) |
| B2 / D-5 | refuse work the remaining budget cannot accommodate | V5 (exit 6 without a launch; otherwise deadline ≤ launch + R − 960) | — |
| B3 / D-6 | guard persisted and synced before acknowledgement | V6 (the mock worker sees its guard line before its acknowledgement; the 50 real v4.5 reconstructions have guard, then ack, in order) | the real engine cannot observe the store; the order there is shown by the store's line order and timestamps |
| B3 / D-7 | guard kept after a timeout, a worker crash and a driver interruption | V7 (a)–(d) | — |
| B3 / D-8 | CA-1 charging boundaries | V8-1 to V8-5 (preflight under and over; start-up charged over and under; comparison refunded) | sub-second boundaries; margins are at least 0.2 s |
| B3 (identity) | deterministic v4.5 reconstruction identities | V9 (pass D twice, identical) | — |
| C | pinned bindings; no mocks in production | V10 | — |
| C | lost processes apart from component crashes | V11 | — |
| C | checkpoint fingerprints | V12 | — |
| D | the existing integrated qualification and S1 still pass | V13 (Q1–Q11, K1–K14 → 26/26; S1 5/5) | — |
| D | no unexplained change to payloads, verdicts or aggregation | V14 (payload difference limited to the guard timestamp; added `execution.guard`; aggregation output identical) | — |

Real execution: V6, V9, V13 and V14 run the frozen components on the v1 fixtures. Mocks appear in V1–V5, V7, V8 and the
mock part of V6 only. None touches a component file.
