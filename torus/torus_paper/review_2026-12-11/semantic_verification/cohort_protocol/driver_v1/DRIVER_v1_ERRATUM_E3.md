# TORUS cohort driver v1 — erratum E3 (documentation only; append-only)

**Date:** 2026-12-12, during the production preflight authorised by D7. **Frozen text corrected:**
`COHORT_DRIVER_SPECIFICATION_v1.md`, which stays unchanged on disk. This erratum is read alongside it. **Code changed:**
none. The driver, its hashes and its qualification are untouched.

D7 asked for item E3-1. I found items E3-2 and E3-3 while answering D7 §C. They correct statements in the frozen text,
not the driver's behaviour.

## E3-1. §10 step 2: the builder's `--maps` argument (D7 ruling)

The frozen text reads:

> 2. `build_case_table.py --bindings B_PROD --out CASES.json`, then add its hash to `B_PROD`.

It should read:

> 2. `build_case_table.py --bindings B_PROD --out CASES.json --maps MAPS`, then add the hashes of `CASES.json` and of
> every file in `MAPS` to `B_PROD`, so that `verify` checks them.

`build_case_table.py` requires `--maps`. Without it, the command stops with a usage error.

## E3-2. §10 Resources: the length of a chunk

The frozen text reads:

> The cloud workspace stops background programs soon after a reply, so production runs as foreground chunks of at
> most 9 minutes (`--max-seconds 540`), each resumable.

This is wrong by §5 of the same specification, whose clean-stop rule the driver follows: "with `--max-seconds T`, no
task starts once `T` has passed". `T` bounds when tasks start, not how long a chunk lasts. A running task is never
interrupted, and one task may take up to 900 s, so a chunk lasts up to `T` plus one task. A foreground command in the
cloud workspace is stopped after 600 s. A foreground chunk could therefore be killed during a task. That task would be
recorded as a lost process, using up its one retry, and a second such kill would make it a terminal `crash`.

Corrected arrangement (preflight report §9):
- each chunk runs as a detached background process within an active session;
- the session does not end while a chunk runs;
- before every launch, no driver process or orphaned child may be alive.

The qualification report v1.0 §7 repeats the error and is superseded on this point.

## E3-3. §4 reconstruction: how the v4.5 limits are charged

The frozen text says that the 60 s and 240 s limits apply "as engine v4.5's main charges them". That is not exact:

| | Charge |
| --- | --- |
| Engine v4.5's main (CA-1) | 60 s from launch to acknowledgement. 240 s charged as (now − launch) − (acknowledgement − start of the guard comparison), that is, launch-to-comparison-start plus acknowledgement-to-now. |
| Driver | 60 s from launch to receipt of the guard message (acknowledged at once). 240 s from receipt of the guard message. |

The guard comparison itself is excluded from the 240 s in both. The driver does not charge the interval from launch to
the start of the comparison. Under `fork`, as in this Linux workspace and in the engine on Linux, that interval is
milliseconds. The census of record ran on macOS under `spawn`, where it included the module's start-up. The driver
also does not write the guard to disk before letting the worker go on, as the engine's own main does; the guard is kept
in the record's `detail`.
