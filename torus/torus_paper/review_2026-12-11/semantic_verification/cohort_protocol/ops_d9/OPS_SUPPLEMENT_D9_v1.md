# TORUS production audit — operational supplement D9 v1 (append-only)

**Status:** written 2026-12-13 under D9 §B, before any production execution. It is procedure only:
- driver v1.1, its supervisor and every frozen component stay unchanged (`DRIVER_v1_1_PRE_RUN.sha256`);
- the tools here import the qualified driver's helpers read-only and add no scientific step.

**Tools:**
- `ops_d9/clearance.py`: checks and containment;
- `ops_d9/run_chunk.py`: one supervised chunk with a launch lock and clearance before and after.

**Runtime folder** `/home/claude/torus_production/ops/`, outside the store and its execution evidence:
- the lock;
- `ops_ledger.jsonl`;
- one clearance report per check.

**Observed fact that shapes the rules:** this workspace restarted between the last two turns. The boot identity
changed from `dd3682ac…` to `ce2653b6…`, and the uptime was under a minute at 01:08 UTC on 13 December. Files persist
across restarts; processes do not.

## 1. Conservative budget accounting (D9 B1)

For each driver execution in `<RUN>.exec/executions.jsonl`:

| Evidence | Charge |
| --- | --- |
| its own `end` line, and its session inactive | `end − start`, exact |
| no `end` line | `T − start`, where `T` is the earliest reliable proof that it had stopped |
| its session still has live processes | active: charged to now, and a stop |

The reliable proofs of inactivity, taken as wall-clock or kernel timestamps:
- a `confirmed inactive` line (driver or `cleanup`);
- the current boot's start (`/proc/stat btime`) when the execution started on an earlier boot, since every process of
  that boot had ended by then;
- this tool's own confirmation (ops ledger) that the session is empty on the current boot.

**Rules applied to the charge:**
- **Larger of two estimates.** Each execution is charged the larger of this and the supervisor's heartbeat estimate.
  The remaining budget is `86,400 − Σ charges`, never more than the supervisor's own figure.
- **When no bound holds, stop.** That covers a negative interval, a boot that began before the execution's start, and
  a ledger time after the current clock.
- **The supervisor sees the conservative figure.** `run_chunk.py` passes the supervisor a budget argument that makes
  its remaining time equal the conservative remaining time. The frozen window rule then reserves 960 s for an active
  task and shutdown: `window = min(chunk, R − 960)`, and a window under 60 s is refused.
- **Frozen limits unchanged.** The 900 s per-model budget, the task limits and the lost-attempt rule are untouched.

**Consequence:** a chunk still running when a turn ends is charged up to the next proof of inactivity, which may be
the next boot hours later. So no turn ends with a chunk running: each chunk is waited for before the turn ends.

## 2. Complete execution clearance (D9 B2), before and after each chunk

| Check | Rule | On failure |
| --- | --- | --- |
| Execution ledger | every line parses and the last is terminated; one start per execution with `pid`, `sid`, `boot_id`, `t`; at most one closing line, not before its start; no unknown event | stop |
| Supervisor ledger | every line parses; launches and ends pair in order; every launch is followed by a driver execution within 60 s; every driver execution has a supervisor launch (no direct runs in production) | stop |
| Inactivity | every recorded session on the current boot, ended ones included, has no live process (session id read from `/proc`) | stop; survivors of recorded sessions may be contained (below) |
| Unidentified processes | no process other than the checker and its ancestors has a command line naming `cohort_driver.py`, `supervise.py` or `run_chunk.py`, a working folder in the store, its evidence or the driver code, or a file open there | stop: identity uncertain |
| Concurrency | `run_chunk.py` holds an exclusive lock for the whole chunk. A launcher still alive keeps it held; a second launch exits 11. | stop |
| Checkpoint | the store and its evidence equal the last checkpoint, unless an execution started after that checkpoint, as with an interrupted chunk | stop |
| Code and pin | driver v1.1 files equal `DRIVER_v1_1_PRE_RUN.sha256`; bindings hash equals the pin `11e9abfb…`; `verify` exit 0; no mock variable | stop |

A recorded `end` and an empty name search are never taken as proof of inactivity; the session scan is.

**Containment (`clearance.py contain`):** used only for live processes whose session id is that of a recorded
execution on the current boot, since only their identity is certain. It sends `SIGKILL` and confirms with a 5 s grace.
If any unidentified process exists, it refuses (exit 12), and the audit stops for the owner.

**After every chunk the clearance report records:**
- terminal records by kind and status;
- open claims and quarantine;
- session inactivity;
- cumulative charged time and remaining conservative budget;
- binding and checkpoint integrity.

## 3. Stopping conditions (D9 §D)

The audit stops on any of:
- a substantive soundness defect;
- a binding mismatch;
- store corruption (driver exit 4);
- an unexplained ledger inconsistency;
- unresolved process containment;
- a conservative budget below one window plus 960 s.

The one-retry rule stands. Model timeouts, component crashes, unresolved endpoints and comparator disagreements are
audit outcomes.

## 4. Tests of these tools (fixtures, qualification bindings; expected outcomes fixed here)

| Id | Test | Expected |
| --- | --- | --- |
| T1 | a clean chunk, six members, pass A | clearance before and after clear; supervisor exit 0; the execution charged exactly; checkpoint matches |
| T2 | a second chunk on the same store (nothing left to run) | clearance before reports "matches last checkpoint"; exit 0 |
| T3 | a second launcher while the lock is held | exit 11, nothing launched |
| T4 | a chunk on all 50 members, its driver killed after 10 s | clearance after is clear. The interrupted execution is charged at least the supervisor's heartbeat estimate, to the ops confirmation. The next chunk is clear before, completes the pass, and the killed task finishes as attempt 2. |
| T5 | a copy whose execution ledger gains a malformed line (synthetic) | stop: "line … malformed" |
| T6 | a copy whose ended execution carries the session id of a live process (synthetic) | stop: "live processes in recorded sessions"; `contain` kills it and confirms; a later check finds the session empty |
| T7 | a copy with a supervisor launch that no driver execution follows (synthetic) | stop: "supervisor launch … without a driver execution" |
| T8 | a copy with an execution from an earlier boot and no end (synthetic) | charged from its start to the current boot time, not the 20 s heartbeat estimate; clear |
| T9 | a process holding a store file open while the check runs | stop: "unidentified processes touching the audit" |
| T10 | production paths before any production run | clear; remaining 86,400 s; pin and `verify` pass |

Synthetic copies are labelled as such. They never touch a real store.
