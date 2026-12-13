# TORUS cohort driver v1.1 — erratum E1 to the frozen qualification expectations (append-only)

**Found:** 2026-12-12, after the v1.1 code was written and before any qualification run, development runs
included. I found it by checking the frozen timings against engine v4.5's charging rules, not from any result. The
frozen files `COHORT_DRIVER_CORRECTION_SPEC_v1.1.md` and `QUAL_EXPECTATIONS_DRIVER_v1_1.json` stay unchanged on disk;
this erratum is read with them.

## V8-3

**Frozen:** `pre_s` 2.0, `cmp_s` 0.2, `post_s` 1.6, under `preflight_s` 2 and `rerun_s` 3. Expected: `time limit`,
"engine analysis limit 3 s".

**Why it cannot occur:** the mock worker sends its guard 2.0 + 0.2 = 2.2 s after launch, and the 2 s preflight limit
(launch to acknowledgement) expires first. Under the engine's rules and the specification, the outcome would be
"preflight limit 2 s", so the control would not test what it is for: that the time from launch to the start of the
comparison is charged to the analysis limit.

**Corrected:** `pre_s` 1.4, `cmp_s` 0.2, `post_s` 2.0, with the same limits and the same expected outcome, `time limit`
"engine analysis limit 3 s".
- The guard is sent at about 1.6 s, within the 2 s preflight limit (margin 0.4 s).
- The engine's charge reaches 3 s when 1.4 + (time after acknowledgement) = 3, that is 1.6 s after acknowledgement,
  before the worker's 2.0 s (margin 0.4 s).
- Charging from the guard's receipt, as v1 did, would give 2.0 s < 3 s and `completed`, so the control still tells
  the two rules apart.

V8-1, V8-2, V8-4 and V8-5 were checked the same way and stand as frozen.
