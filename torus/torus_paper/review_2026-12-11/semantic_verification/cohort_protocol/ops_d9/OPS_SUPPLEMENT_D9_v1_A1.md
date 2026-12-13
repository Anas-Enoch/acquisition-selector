# TORUS production audit — operational supplement D9 v1, amendment A1 (append-only)

**Authority:** the owner's adoption of D9 at 01:24 UTC on 13 December: "Charge any surviving descendant through
confirmed inactivity, even if the driver has already recorded its termination." Written before any production
execution. `OPS_SUPPLEMENT_D9_v1.md` stays unchanged on disk; this amendment is read with it.

## Change to §1 (accounting)

Supplement v1 charged an execution with its own `end` line exactly, as `end − start`. Under A1, if a surviving
descendant of that execution's session is contained after its end (a containment record for that execution in the
ops ledger), the execution is charged `t_containment − start`, the later of the two.

The same holds for an execution without an `end` line: when a containment record exists, its charge is at least
`t_containment − start`, whatever earlier bound also exists.

Survivors are found only by clearance. A descendant that ended on its own between two clearances, after the driver's
end, cannot be observed, so it cannot be charged. The clearance before and after every chunk keeps that window to the
time between two checks.

## Code

The change is in `clearance.py` (`conservative_budget`) and nothing else; the diff is
`ops_d9/DIFF_clearance_v1_to_A1.diff`. No driver, supervisor or frozen file changes.

## Test (expected outcome fixed here)

| Id | Test | Expected |
| --- | --- | --- |
| T11 | a copy whose ended execution carries the session id of a live process (synthetic); check, contain, check | the first check stops; containment kills it and confirms; the second check charges that execution at least `t_containment − start` and labels the charge as through containment |
