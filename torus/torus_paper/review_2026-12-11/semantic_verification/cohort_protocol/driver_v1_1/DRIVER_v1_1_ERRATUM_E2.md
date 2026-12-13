# TORUS cohort driver v1.1 — erratum E2 to the frozen qualification expectations (append-only)

**Found:** 2026-12-12 at 22:14 UTC, by development run 1 of the v1.1 qualification, before the run of record. Unlike
E1, a result found this one: the supervisor refused the V4(a) launch with exit 6, "budget".

## V4(a)

**Frozen:** `supervise launch --chunk 20` on the six Q10 members, pass A. Expected: the charge equals that execution's
`end − start` to within 1 s, with status `clean stop` or `run end`.

**Why it cannot occur:** the frozen correction specification (§2) sets `window = min(chunk, R − 960)` and refuses any
window below 60 s. A chunk of 20 s always gives a 20 s window, so the supervisor refuses, correctly by its specification,
and no execution exists to charge. The parameter contradicts the rule it was meant to exercise.

**Corrected:** `--chunk 60`, the smallest window the specification allows. The expected outcome is unchanged:
- an exact charge equal to `end − start` to within 1 s;
- status `clean stop` or `run end`.

Nothing else in the expectations or the specification changes. Development run 1 stopped at this control.
V1, V2 and V3 had run and behaved as the expectations state, but no qualification outcome is taken from that run.
