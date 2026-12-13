# Amendment A1 — test T11 record

| Attempt | Folder | Outcome |
| --- | --- | --- |
| 1 (01:27Z) | `tests/A1/` | invalid setup; crashed in the test, with no result file |
| 2 (01:29Z) | `tests/A1_rerun/` | invalid setup; crashed in the test, with no result file |
| 3 (01:30Z) | `tests/A1_final/`, source `tests/A1_src/` | **PASS** (`OPS_TEST_T11.json`) |

## Why attempts 1 and 2 were invalid

Their source store, `tests/run1/T1`, was made at 01:12Z on boot `ce2653b6…`. The workspace rebooted between turns,
between 01:16Z and 01:24Z, and the current boot is `0259426d…`. The clearance tool correctly treats every process of an
earlier boot as ended, so it never looked for the synthetic survivor, which was alive on the new boot, in that session.
The first check reported clear, containment killed nothing, and the test then waited 10 s for a survivor that was
still alive and crashed. A diagnostic call confirmed it: with a live session substituted on the current boot,
the same function found the process.

## Attempt 3

A fresh source store was made on the current boot by `run_chunk_a1.py`: two fixture members, pass A, exit 0, both
clearances clear. That also exercised the amended launcher. T11, unchanged from its hashed form, then gave:
- first check: exit 12, live process in the recorded session of an execution with its own `end` line;
- containment: exit 0, contained;
- second check: exit 0, with the execution charged 8.374 s "exact; survivors charged through containment", against
  6.0 s exact before.
