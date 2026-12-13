# TORUS cohort wrapper v0.3 — corrective qualification report

12 December 2026. Owner directive "D2 Corrective Specification Approval". One run of record, 17:44:34 to 17:45:21
UTC, exit 0, with a driver and a decision script hashed before it. Fixtures, acceptance cases, corrective cases and
probe files only. No cohort model, no identifiability solver, no Julia, no engine or harness change, no commit.

## 1. Result

**PASS, 55 of 55 conditions.** Defects C1 and C2 are each qualified with zero mismatches, with safeguard S1.

What the pass does not establish:

- It is a pass on fixtures. Correspondence with the cohort is not tested.
- The code was developed with the frozen expectations in view. Development runs already matched them; the run of
  record shows reproducibility (it equals development run 5 as data), not independence.
- v0.3 contains three changes the approved specification did not list (section 3). They were recorded and given
  controls before the run of record. They need the reviewer's ruling.
- The frozen criterion on the v0.2 outputs is met with one named exception: the label in the field `version`.

## 2. Baseline of unchanged v0.2 (before any v0.3 code)

88 blocks, no error. Nine of ten predictions held. **The prediction for C2e failed in all 8 blocks:** v0.2 gives the
expected `[1, 2]` and status, but "joint domain not established", because its walker counts `<pi/>` as unread. I had
misread the v0.2 source. Detail: `corrective_qualification_v1_S1/baseline_v0.2/`.

Consequence, recorded in S1 section 3 before implementation: v0.3 reads `<pi/>` inside the argument of an
exponential, and only there. The frozen expectation of C2e requires it.

## 3. Three findings beyond the specification (addendum A1)

| Finding | Evidence | Treatment in v0.3 |
| --- | --- | --- |
| **A third defect of v0.2.** libSBML prints `root(n, x)` and `log(b, x)`; sympy reads the arguments the other way (`n**(1/x)`, `log(b)/log(x)`). Only an integer degree 2 (printed `sqrt`) and base 10 (printed `log10`) are safe | Probe `p2 := root(1, p1)`: truth 1; v0.2 and the frozen L2-C certify `[2, 2]` under contract a. Contrived example; conservative where the misread term stays non-rational | Such forms are not read: fallback |
| **C1 in its natural form.** The engine holds every compartment fixed, with or without a `size` attribute. The specification covered only compartments with a size | Probe: case C1b with the size attribute removed. v0.2 and the frozen L2-C: certified compatible `[1, 1]`; required `[0, 1]` | As a target, every compartment is a known quantity |
| A known quantity defined by a rule | None for the wrapper: both engines refuse a rule-defined compartment. A guard only | No attribute value is used: fallback |

All three move results toward fallback only. Without the first, v0.3 would have read every square root wrongly,
which v0.2 does not; development run 1 showed it as a changed description in NC13.

One further fact, about the engines and not about the wrapper: they turn the double of an exponent into a fraction
with `sympy.nsimplify`, which is not a reading of the decimal text (`0.30000000000000004 → 3/10`,
`0.3333333333333333 → 1/3`). v0.3 takes the exponent from the engine, checks that it reproduces the engine's rate
laws, and falls back when the value in the file differs. I did not reopen the engine or the exact census.

## 4. Run of record

| Part | Result |
| --- | --- |
| Integrity before | 57 of 57 freeze entries; four constituent manifests; supplements E1 (20), B1 (45), D2 (42), S1 (9), S1-A1 (10) |
| Frozen harness control | reproduces the results of record as data; rows 66 / 0 / 0 |
| Engine v4.3 as side T | only the differences written down beforehand; rows 66 / 0 / 0 |
| Regression suite, 22 models | 4,688 of 4,688 per engine, against expectations v2 with E1 |
| Branch suite, 16 models | 2,332 of 2,332 per engine; tags, verifications, tally, its 13 W2 controls; B1 to B7 still qualified |
| Outputs against v0.2 | 176 regression blocks, 128 branch blocks, 40 verification runs: no field differs except `version` (new label everywhere) and `branches` (gains `literals:exact` in 176 regression blocks, `known:argument-substituted` in 16) |
| Outputs against v0.1 | 176 blocks, no difference |
| Corrective cases, 11 models | 1,622 of 1,622 per engine; 88 blocks, 24 verification runs; C1 1,160 values, C2 2,084 |
| Controls of the expectations | rule W2 21 of 21; literal reader 18 of 18; guards 7 of 7 |
| Controls of S1 | 79 of 79 |
| Controls of addendum A1 | 17 of 17; two probe files, 8 blocks, 284 values |
| Floating-point search | 464 blocks and runs searched, none with a floating-point number on an exact path; provenance exact in 452, unavailable in 12 |
| E3 on fixtures | qualified (64 of 64 hashes; saturation 69 of 69; order 67 of 67) |
| Integrity after | freeze manifest and every verified entry unchanged |

Time 45.5 s; peak memory 232 MB in the driver, 601 MB in the harness subprocesses. Python 3.13.18, sympy 1.14.0,
libSBML 5.21.2, python-flint 0.9.0.

### Corrective cases (both engines and both SBML levels agree in every block)

| Case | Contract a | Contract b | Unchanged v0.2 gave |
| --- | --- | --- | --- |
| C1a exponent targeted by a dependency | fallback `[0, 1]` | the same | certified `[1, 1]` |
| C1b compartment targeted by a dependency | fallback `[0, 1]` | the same | certified `[1, 1]` |
| C1c known quantities as arguments | reduction `[1, 1]` | the same | the same |
| C1d compartment set by a constant | certified `[2, 2]` | certified `[2, 2]`, `p2` does not move | reduction `[1, 1]` |
| C2a decimal cancellation | reduction `[1, 1]` | the same | reduction `[0, 0]` |
| C2b zero denominator | no admissible configuration | the same | reduction `[1, 1]` |
| C2c e-notation | reduction `[0, 0]` | reduction `[1, 1]`, `p2` does not move | b: `[0, 0]` |
| C2d rational exponential argument | reduction `[1, 1]` by witness closure, record exact | the same | same dimensions, record in floating point |
| C2e irrational argument | unresolved `[1, 2]`, joint domain established | the same | `[1, 2]`, joint domain not established |
| C2f not a number | fallback `[0, 2]` | the same | `[0, 2]` by another route |
| C2g 22-digit literal | reduction `[0, 0]` | the same | reduction `[1, 1]` |

The witness of C2d as recorded: direction `{p1: −1, p2: 1}`, point `p1 = 1`, `p2 = exp(1/2)`, scaled target
`2·exp(1/2)`, required `exp(1/4)`.

## 5. Mismatches, unresolved results, fallbacks

- **Mismatches in the run of record:** none, in 17,284 compared values (regression 9,376, branch 4,664, corrective
  3,244, both engines), 142 controls and 284 probe values.
- **Unresolved, corrective suite:** 32 of 88 blocks, all expected: C1a, C1b (fallback), C2e (no proof for an
  irrational argument), C2f (fallback).
- **Fallbacks, corrective suite:** 24 blocks: 16 "assignment that targets a known quantity is a dependency", 8
  "exact value not available". Probes: 8 blocks. Branch suite: 32 of 128 blocks, as in v0.2.
  Regression suite: none.
- **No admissible configuration:** C2b, 8 blocks; branch suite, 12 blocks, as in v0.2.
- **Frozen L2-C**, recorded beside each output and not changed: on the corrective cases it gives the v0.2 interval in
  C1a, C1b, C1d, C2a, C2c (contract b) and C2g, where that interval is wrong. On C2b v0.3 stops before calling it;
  in the baseline it gave `[1, 1]` for an undefined expression. On C2f it gives `[1, 2]`, a lower bound of 1 on an
  assignment that has no value.

## 6. Departure from the wording of the frozen criterion

"Every field wrapper v0.2 wrote is unchanged except `branches`." The field `version` cannot be unchanged. Decided in
S1 section 6 before any v0.3 code: it is compared apart and must read "cohort wrapper v0.3" in every block. It does.
The owner or reviewer should accept or reject this reading of the criterion.

## 7. Limits

- No level-set analysis; every dependency assignment of a known quantity is a fallback.
- The reader handles a fixed list of MathML forms. `<piecewise>`, roots other than `sqrt`, logarithms other than
  `log10` and anything outside the list are fallbacks. The cost in resolution on the cohort is not known.
- The decimal-rational reading applies to the assignments. It does not certify the engine's reading of the
  dynamics.
- Three probes are single files at one SBML level. They demonstrate; they are not a qualification of v0.2's
  failure modes.
- The production aggregation does not exist. The cohort audit remains blocked.

## 8. Records

Wrapper `WRAPPER_v0.3.sha256` (`52dc5ece…`, 7 files, verified on the owner's Mac at 17:44:29 UTC, before the run).
Results `qualification_run/acceptance_results.json` (`96848931…`), decision
`QUALIFICATION_DECISION_v0.3.json` (`6740afff…`). Change ledger `CHANGE_LEDGER_v0.3.md` (`7d55d726…`). Safeguard
S1: supplement `192d3cfb…`; addendum A1: supplement `8795c29e…`. All earlier PASS and FAIL records are preserved:
v0.1 FAIL, E1 PASS, v0.2 PASS 35 of 35 with production clearance withdrawn. R1 remains failed.
