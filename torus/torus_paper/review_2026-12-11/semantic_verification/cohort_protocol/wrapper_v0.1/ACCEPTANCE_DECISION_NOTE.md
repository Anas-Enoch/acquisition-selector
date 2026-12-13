# TORUS cohort wrapper v0.1 — acceptance decision note

12 December 2026. Written by hand after the run of record; the numbers are those of `ACCEPTANCE_REPORT_v0.1.md` and
`acceptance_run/acceptance_results.json`.

## Decision: FAIL under the frozen criterion

The criterion is that every compared value equals its expectation. 4,676 of 4,688 values do, for each engine. Twelve
do not, the same twelve for engines v4.3 and v4.5.

## The twelve values

One field, `O-abs.cap`, in three models (FIA6, NC08, NC11), at both SBML levels and under both contracts.

| | Expectations v2 | Wrapper |
| --- | --- | --- |
| FIA6_nonrational | no cap (`null`) | 1 |
| NC08_witness_closure | no cap (`null`) | 0 |
| NC11_mixed_rational_nonrational | no cap (`null`) | 1 |

**Cause.** Two frozen texts disagree. Amendment A1, section 3.4, says that under absolute observations the cap is
the global cap whenever the witness does not lie in the restricted upper subspace. The expectations give no cap when
the restricted algebra is zero; that convention is one line of the frozen `write_expectations_v1.py` and is stated
nowhere in the protocol. The wrapper follows A1.

**What it does not touch.** In all three models the restricted algebra is zero. Every dimension, interval, ratio and
parameter list of the O-abs regime is as expected. A cap of 1 or 0 on a space of dimension 0 changes nothing.

**What was not done.** The wrapper was not changed to print `null`, and the expectations were not changed. Either
would have produced a PASS by adjusting one side after seeing the result.

## Everything else

- Integrity: 57 of 57 freeze entries verified, on the Mac and on the copies used in the workspace, before the run;
  the copies are unchanged after it.
- Control: the frozen fixture suite, unchanged, reproduces the results of record with no difference.
- Engine v4.3 as side T: the only differences from the results of record are on the two FG14 files, where the
  verdict of block L1-G is FAIL, as written in the expectations before the run. Mutation and control rows: 66
  matched, 0 mismatched, 0 unexecuted.
- E3: qualified on all four steps.
- One wrapper defect was found and corrected in development (NC12 classified as a dependency; ledger, run dev 2).

## A finding about the frozen harness

On five of the new cases the frozen harness block `l2c` gives a different answer from the protocol as amended:
"demonstrated reduction" with an exact dimension where the wrapper reports "unresolved". On NC13 it reports the
interval [0, 0]: it excludes the direction that is in fact compatible, which is the error amendment A2 guards
against. This is not a fault of the qualification, which predates A1 and A2 and has no such fixture. It means that
in the cohort the endpoint must be taken from the wrapper, and the `l2c` output of the harness kept as a cross-check
only. It also shows that NC13 discriminates: an implementation without the safeguard fails it.

## Rulings needed from the owner

1. The cap convention under absolute observations when the restricted algebra is zero: the global cap (A1 as
   written; the expectations then need a dated erratum for 12 values), or no cap (a one-line clarification of A1;
   the wrapper then needs a new version and a new acceptance run).
2. Whether acceptance is to be judged again after that ruling, by a new run, before any further gate.
