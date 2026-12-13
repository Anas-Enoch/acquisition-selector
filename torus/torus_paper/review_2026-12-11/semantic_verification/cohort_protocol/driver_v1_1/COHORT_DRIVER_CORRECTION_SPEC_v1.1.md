# TORUS cohort driver v1.1 — bounded execution-integrity correction specification

**Frozen before any v1.1 code exists.** Authority: D8 (`OWNER_DECISIONS_D8_2026-12-12.md`), adopted by the owner at
21:56 UTC. **Base:** driver v1 (`DRIVER_PRE_RUN.sha256`). Driver v1 stays unchanged on disk. v1.1 is a copy in
`driver_v1_1/impl/` with the changes below and nothing else.

**Scope** is D8 B1, B2, B3 and C. Item 4 corrects the v1 identity defect found while preparing v1.1, which lies inside
B3. Everything else is unchanged:
- the bindings format and roles;
- the record kinds, keys and payloads, except the guard timestamp of item 4;
- the per-model 900 s budget, the 240 s and 60 s limits, the L1-G and comparator 900 s limits;
- the claim, retry, lost-process, terminal-record, duplicate-record, quarantine and corruption rules;
- applicability, the populations, the frozen components, aggregation v1 + C1, and the record identity convention.

## 1. B1 — process containment

1. **Own session.** `run` makes the driver a session leader (`os.setsid()` unless it already is one). If that is
   impossible, it refuses with exit 2. Every process it starts inherits the session.
2. **Durable start.** The driver's first write is one line in `<out>.exec/executions.jsonl`:
   `{event: "start", exec_id, pid, sid, boot_id, t, utc, pas, heartbeat_s, driver_manifest, bindings_sha256}`, flushed
   and synced. `<out>.exec/` is a sibling of the store, so the store's contents are as in v1.
3. **Heartbeat.** A heartbeat process, forked first, appends `{t, utc, n}` to `<out>.exec/heartbeat/<exec_id>.jsonl`
   on start and every 15 s, synced each time, while the driver lives.
4. **Parent-death signal.** Every child the driver forks (component children, the engine rerun, the heartbeat)
   first sets `PR_SET_PDEATHSIG` to `SIGKILL`, then exits at once if its parent is already gone. A child therefore dies
   when the driver dies, however the driver dies.
5. **Previous executions.** Before any task, every earlier execution with a start line and neither an `end` line nor
   a `confirmed inactive` line is examined. Same boot (`/proc/sys/kernel/random/boot_id`): the driver lists the
   processes whose session id (`/proc/<pid>/stat`, field 6) is that execution's `sid`, excluding itself and zombies,
   and waits up to 5 s for them to end.
   - If any remain, it refuses with exit 5: "previous execution <id> active: n processes in session s". The run writes
     its own `end` line with status `refused` and starts no task.
   - Otherwise it appends `{event: "confirmed inactive", exec_id, status: "lost", t, by}`. A different boot is
     confirmed inactive the same way.
6. **`cleanup --out D`** (new command). For each unconfirmed earlier execution on the same boot, it sends `SIGKILL`
   to every process of that session and waits up to 5 s for none to remain. Then it appends
   `{event: "confirmed inactive", status: "cleaned", killed: n, t}`. Exit 0 when every one is confirmed, 5 otherwise.
7. **Durable end.** On every return, including refusals, the driver stops the heartbeat and appends
   `{event: "end", exec_id, t, utc, status}`: `run end`, `clean stop`, or `refused: <reason>`.

A process-name check stays in the launch procedure as secondary protection only.

## 2. B2 — cumulative budget (external supervisor `impl/supervise.py`)

**Charging an execution**, from `<out>.exec/` only:

| Evidence | Charge |
| --- | --- |
| an `end` line | `t_end − t_start` |
| `confirmed inactive`, `cleaned` | `max(t_lastbeat + 15 + 5, t_cleaned) − t_start` |
| `confirmed inactive`, `lost`; or unconfirmed with no live process | `(t_lastbeat or t_start) + 15 + 5 − t_start`, flagged as an upper bound |
| unconfirmed with a live process | active: `now − t_start`, and no launch |

The upper bound holds because of B1.4: the driver and every child end no later than the driver's death, which comes
at most 15 s after its last heartbeat (5 s scheduling slack added). Processes that outlive the driver block resume
(B1.5), and their time is charged up to the cleanup.

**Commands:**
- **`budget --out D [--budget 86400]`:** the per-execution charges, the total used and the remaining time `R`.
- **`launch --bindings B --pin SHA --pass P --out D [--chunk 2400] [--budget 86400] [--allow-qualification-mocks] [--only …]`:**
  1. **Pin.** If `sha256(B) ≠ SHA`, refuse with exit 7.
  2. **Active.** If any execution is active, refuse with exit 5.
  3. **Window.** `window = min(chunk, R − 900 − 60)`. If `window < 60`, refuse with exit 6, "budget". There is no
     launch and no driver execution line; one line goes to `supervisor.jsonl`.
  4. **Launch.** Start the driver in a new session with `run --deadline (now + window)`, with
     `TORUS_DRIVER_QUAL_MOCKS` removed from its environment unless `--allow-qualification-mocks` is given (the driver
     refuses mocks outside qualification bindings anyway). Wait for it, then write a checkpoint.

  `supervisor.jsonl` records the launch (`t`, `R`, `window`, `deadline`, `pin`) and its end (`t`, `rc`). The
  execution then ends by `deadline + 900 + 60 ≤ now + R`: no task starts at or after the deadline, the task running at
  the deadline ends within 900 s, and shutdown takes at most 60 s.
- **`checkpoint --out D`:** appends to `<out>.exec/checkpoints.jsonl` the SHA-256 of every file of the store
  (records, claims, quarantine, guard, `log.jsonl`, `environment.json`, `aggregation/`) and of `<out>.exec/`, except
  the checkpoint file itself.
- **`report --out D`:** counts per pass by status, with `crash` split into "lost process" (the error starts with
  "lost process") and component crash, and `time limit` split by its error ("preflight limit", "engine analysis
  limit", "model budget", "limit").

**Driver option `run --deadline EPOCH`:** no task starts at or after `EPOCH`, even if none has run. This is
independent of `--max-seconds`, which keeps its v1 meaning.

The per-model 900 s budget and the lost-attempt policy are unchanged. The global and per-model budgets are separate.

## 3. B3 — CA-1 guard integration (engine v4.5 only; v4.3 and v4.4 unchanged)

1. **Acknowledgement.** The `ack` passed to `_worker(path, seed, q, ack)` is a fork-context `Event`.
   `t_launch = monotonic_ns()` immediately before the worker starts.
2. **Guard, then acknowledgement.** When the guard message arrives, the driver first appends
   `{event: "guard", key, attempt, exec_id, message, t_launch_ns, t_receipt_ns}` to `<out>/guard/<pass>.jsonl`, with
   the message as received, flushed and synced. Only then does it take `t_ack = monotonic_ns()` and set the event. It
   then appends `{event: "ack", key, attempt, exec_id, t_ack_ns, refund_ns, ordered}`, where
   `ordered = t_launch ≤ t_compare_start ≤ t_ack` and `refund = t_ack − t_compare_start` if ordered, else 0. This is
   engine v4.5's own rule.
3. **Limits.** These are engine v4.5's main rules, on the same monotonic clock:
   - with no acknowledgement and `now − t_launch > 60 s` (the preflight limit): `time limit`, "preflight limit 60 s";
   - after acknowledgement and `(now − t_launch) − refund > rerun_s`: `time limit`, "engine analysis limit 240 s".

   `rerun_s = min(240, rest of the model's budget)`, as in v1. The guard store is read with the store's torn-tail
   rule (quarantine).
4. **Guard evidence in every v4.5 reconstruction record** (completed, time limit, crash, lost process), as
   `execution.guard = {guard_status, phase, reason, content}`, mirroring engine v4.5's `guard_fields` without its times:

   | Case | Fields |
   | --- | --- |
   | guard received without `guard_error` | `guard_status` from the guard, `content` = the guard without `t_compare_start_ns` |
   | guard with `guard_error` | `not_completed`, phase `comparison`, reason "error: …" |
   | no guard | `not_completed`, reason "worker died (exit code n)" or "preflight time limit reached with no stored result" |
   | lost process | from the last attempt with a guard line in the guard store, phase `lost process`; none: `not_completed`, reason "lost process; no guard persisted" |

   `phase` is `preflight` before acknowledgement and `analysis` after it.
5. **Identity correction (v1 defect).** In completed records, `payload.detail.rerun.guard` is the guard without
   `t_compare_start_ns`. The full message, timestamp included, is kept byte for byte in the guard store. v4.5
   reconstruction identities are then deterministic. Under v1 they were not: the timestamp entered the identity.

The engine is not modified. Its interface allows this integration: the guard message carries `t_compare_start_ns`, and
`_worker` blocks on `ack.wait()`.

## 4. Execution provenance (D8 C)

- The `record_id` convention is unchanged.
- Checkpoints (B2) fingerprint records, claims, logs, guard evidence and execution evidence.
- `report` keeps lost processes apart from component crashes. The aggregation is unchanged.
- The supervisor pins the bindings file.
- Mocks stay refused outside qualification bindings.

## 5. Mocks (qualification only; labelled MOCK in `components` and the log, as in v1)

| Mock | Behaviour |
| --- | --- |
| every kind | a mock may carry `attempts`, the attempts on which it acts. Default: every attempt, and `[1]` for `kill_driver`, as in v1. |
| `spawn_grandchild` | the component child forks a grandchild, which sleeps `seconds` without a parent-death signal; the child then sleeps `seconds` |
| `guard_timing` | for a v4.5 reconstruction, replaces the engine call by a mock worker that follows the engine protocol (see below). The mock may override `preflight_s` and `rerun_s`. |

The `guard_timing` worker:
1. Sleeps `pre_s`, takes `t_compare_start`, sleeps `cmp_s`.
2. Sends the guard `{guard_status: "completed", exact_zero_float_nonzero: [], float_zero_exact_nonzero: [],
   guard_uncomparable: [], guard_pairs: 0, mock: true, t_compare_start_ns}`.
3. Waits for the acknowledgement. With `observe`, it then writes whether its guard line was already in the guard store
   to the file `observe`.
4. Sleeps `post_s`, then ends by `end`: `result` (returns the saved census record of the file), `exit137` or
   `kill_driver`.

## 6. Qualification

Fixtures and setup are those of driver v1 (`driver_v1/qsetup`, bindings `B_QUAL_E2.json`). Expected values are in
`QUAL_EXPECTATIONS_DRIVER_v1_1.json`.

| Id | D8 | Control | Expected |
| --- | --- | --- | --- |
| V1 | 1 | `sleep` mock (60 s, limit 120, attempts [1]) on `endpoint a` of `F01_assembly_volume_L3V1.xml`, pass A; `SIGKILL` to the driver while the child sleeps | within 3 s, no process left in the driver's session; the next `run` proceeds, writes `confirmed inactive: lost` for it, and completes the task as attempt 2 |
| V2 | 2 | `spawn_grandchild` (seconds 120, attempts [1]) on the same task; `SIGKILL` to the driver | the child dies, the grandchild survives; `run` refuses (exit 5) and writes no claim; `cleanup` exits 0 with killed ≥ 1 and confirms; `run` then completes the task (attempt 2) |
| V3 | 3 | pass A on the six Q10 members: `sleep` mock (attempts [1]) on the 9th task, external `SIGKILL`, resume; then a store with attempts [1, 2], killed twice, and resumed | first: 8 records and one open claim, then attempt 2 and identities equal to an uninterrupted v1.1 run, no duplicate. Second: a terminal `crash` "lost process: no terminal record after 2 attempts"; a further run executes 0 tasks. |
| V4 | 4 | (a) `supervise launch --chunk 20` on the six members, pass A; (b) a run with a `sleep` mock, killed after at least 35 s | (a) the charge equals that execution's `end − start` to 1 s, status `clean stop` or `run end`. (b) the charge is at least the true elapsed time (start to kill) and at most that plus 21 s; flagged as an upper bound. |
| V5 | 5 | `supervise launch` with a budget smaller than 1,020 s more than the time already used; then one with enough budget | the first exits 6 with no new execution line; the second launches with `deadline ≤ launch + R − 960` |
| V6 | 6 | `guard_timing` (pre 0, cmp 0.2, post 0.2, observe) on `F01_assembly_volume_L3V1.xml`, pass D; and the real engine over pass D on QINV | the worker saw its guard line before its acknowledgement; for each of the 50 real v4.5 reconstructions, a guard line followed by an ack line, `t_receipt ≤ t_ack`, ordered true |
| V7 | 7 | `guard_timing` with (a) post 10 under `rerun_s` 3; (b) end `exit137`; (c) end `kill_driver` attempts [1], then resume; (d) end `kill_driver` attempts [1, 2], then resume | (a) `time limit` "engine analysis limit 3 s", `execution.guard` completed with phase analysis; (b) `crash` "worker died (exit code 137)", guard completed, phase analysis; (c) guard lines for attempts 1 and 2, terminal `completed` as attempt 2; (d) terminal lost process with guard completed, phase `lost process`. Guard lines persisted in every case. |
| V8 | 8 | `guard_timing` with `preflight_s` 2 and `rerun_s` 3 (V8-5 uses `preflight_s` 5) | V8-1 (cmp 1.0, post 0.3): `completed`. V8-2 (cmp 2.8): `time limit` "preflight limit 2 s", guard not_completed, phase preflight, no guard line. V8-3 (pre 2.0, cmp 0.2, post 1.6): `time limit` "engine analysis limit 3 s", the start-up charged. V8-4 (pre 1.0, cmp 0.2, post 1.0): `completed`. V8-5 (pre 0, cmp 3.0, post 2.0): `completed`, the comparison refunded. |
| V9 | B3, D8 | pass D twice on the six Q10 members, in two stores | identical `record_id`s and payloads, including the six v4.5 reconstructions |
| V10 | C | `supervise launch` with a wrong pin; `plan` on the production bindings with the mock variable set | exit 7, no launch; exit 2, "mocks are refused outside qualification bindings" |
| V11 | C | `report` on the V3 and V7 stores | lost processes counted apart from component crashes, with the counts of those stores |
| V12 | C | the checkpoint written by V4(a) | every listed file exists with the listed SHA-256, and it covers records, claims, log, environment and the `.exec` files |
| V13 | D8 D | the v1 qualification script (Q1–Q11, K1–K14) and S1, run against v1.1 with only their implementation path changed | `decide_driver.py` PASS 26/26; S1 5/5 |
| V14 | D8 D | the V13 main store against the v1 run of record's main store | payloads equal, except that the 50 v4.5 reconstructions lack `detail.rerun.guard.t_compare_start_ns`; added fields are `execution.guard` on those 50 only; the `driver` and component fields of the version, and so `record_id`, differ; `AGGREGATION_OUTPUT.json` equal in canonical JSON |

**Decision:** PASS only if V1–V14 all meet their expectations. No partial pass. The qualification and decision scripts
are hashed before the run of record.

## 7. Limits

- One author.
- Mocks show how the driver handles supplied states, not that the frozen components produce them.
- The upper-bound charge assumes `PR_SET_PDEATHSIG` behaves as documented on Linux. V1 and V2 test it in this
  workspace only.
- Boundary timeouts can still differ from the census of record, which ran on macOS under `spawn` and on other hardware.
- R1 remains failed. v1.1 is not used to revisit it.
