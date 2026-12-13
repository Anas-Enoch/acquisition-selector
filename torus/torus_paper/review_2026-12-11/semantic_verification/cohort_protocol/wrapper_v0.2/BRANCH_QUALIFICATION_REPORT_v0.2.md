# TORUS cohort wrapper v0.2 — branch qualification report

12 December 2026. Owner directive "Final Targeted Branch Qualification". Fixtures, acceptance cases and sixteen new
targeted cases only. No cohort model, no Julia extraction, no identifiability solver, no engine or manuscript change,
no git commit. R1 remains failed. The acceptance of wrapper v0.1 remains FAIL of record; corrective acceptance E1
remains PASS and is closed.

## 1. Decision

**Branch qualification of wrapper v0.2: PASS, 35 of 35 conditions**, under the criterion frozen before the wrapper was
changed (`BRANCH_EXPECTATIONS_v1.json`, field `criterion`), applied by `cw_decide.py` as hashed before the run.

| Part | Result |
| --- | --- |
| Regression suite, 22 models, expectations v2 with E1 | 4,688 of 4,688 compared values per engine (v4.3, v4.5) |
| Regression outputs against wrapper v0.1 | every field v0.1 wrote is unchanged in all 176 blocks (list order and numbers preserved) |
| Frozen harness control; engine v4.3 as side T | no difference as data; only the differences written down beforehand; rows 66 / 0 / 0 in both |
| E3 on fixtures | 64 of 64, 69 of 69, 67 of 67, dimension-zero control |
| Targeted cases, 16 models, 64 blocks per engine | 2,332 of 2,332 compared values per engine; 0 execution errors |
| Branch tags (the branch actually reached) | 248 of 248 rows |
| Witness verifications (B7) | 464 of 464 rows, negative and second-branch controls included |
| Tally (B3) and controls of rule W2 (B7) | as expected; 13 of 13 |
| Integrity | 57 of 57 before and after; supplements E1 20 of 20 and B1 45 of 45 |

Run of record: 2026-12-12T04:41:08Z to 04:41:50Z, exit 0, 41.29 s; peak memory 212.8 MB (driver), 601.3 MB (largest
child); 2 CPU cores; same environment as the earlier runs. Results `acceptance_results.json` `2122ad1d…`.

## 2. What this PASS is worth

- The targeted values matched at the first complete execution (development run 3). That is weaker evidence than it
  looks: the expectations and the wrapper have one author, who knew the source of v0.1 when writing the expectations.
  They were fixed before the code changed; they are not blind.
- The cases discriminate. Unchanged wrapper v0.1, run on the frozen cases before any change, differs from the
  expectations in 7 of 16 cases (section 4). Two of those are false certificates and one is a crash.
- Each branch is exercised on one or two models with at most 8 parameters. Nothing here says how often a branch
  occurs in BioModels, or how much resolution the fallbacks will cost there.
- The owner's reviewer has not inspected the wrapper source or reproduced any run.

## 3. Outcome per branch

| Branch | Cases | Outcome | Basis |
| --- | --- | --- | --- |
| B1 remaining auxiliary | B1a free, B1b fixed, B1c unresolved | free and fixed: qualified implementation; unresolved: **tested conservative fallback** | B1a `h = g` justified (a free parameter scales with its target); B1b contract b gives 0, contract a relaxes the value; B1c `[0, 1]`, no certificate |
| B2 rules and function calls | B2a, B2b | **tested conservative fallback** | `L = 0`, `U = g`, joint domain not established; the true value 1 lies in `[0, 2]` in both |
| B3 empty domain | B3a (and B6c under b) | qualified implementation | "no admissible configuration" under both contracts; no interval, ratio or regime in the output; the tally counts the block and puts no number in its place |
| B4 exp in a denominator | B4a, B4b | qualified implementation (v0.1 computation, now exercised) | B4a keeps `m2 + m3`, which preserves restriction and dependency; B4b reads the restriction and keeps nothing |
| B5 local parameters | B5a, B5b | injective: qualified implementation; collision: **tested conservative fallback** | B5a loses the global direction only and keeps both local ones; B5b `[0, 4]`, no certificate, no exclusion |
| B6 fixed-target substitution | B6a to B6d | qualified implementation (v0.1 computation, now exercised) | downstream, chain of three, denominator restriction surviving substitution, fixed zero |
| B7 restricted witness cap | B7a, B7b | qualified implementation (new) | explicit witness verified exactly; membership; first and second branch of A1 3.4; the bound changes in B7b (2 → 1) |

Three of the seven branches are qualified wholly or partly by fallback. A fallback is sound by construction: it
cannot issue a retention certificate (`L = 0`), an exclusion (`U = g`) or a movement certificate. Its cost is
resolution.

## 4. Demonstrated defects of wrapper v0.1 (baseline on the frozen cases, engine v4.3, before any change)

| Case | v0.1 | Truth or requirement | Kind |
| --- | --- | --- | --- |
| B1c | "certified compatible", [1, 1] | status of the auxiliary not established: [0, 1] | **unsupported retention certificate** |
| B3a, contract a | "certified compatible", [2, 2] | the expression has no value | **certificate for an undefined assignment** |
| B2b | NameError, no output | [0, 2] | **crash** |
| B2a | [0, 2], joint domain "established" | [0, 2], not established | bounds sound; flag wrong |
| B7a, B7b | no witness: [1, 2], [2, 4] | [1, 1], [2, 3] | loss of resolution, not unsoundness |
| B5b | [3, 3] | truth 3 | **no wrong value**: the mapping is not injective, and the order of the coordinates happened to give the right one |

The reviewer's ruling ranked B5 as critical. On this file the collision did not corrupt the result. The mapping is
non-injective by construction and v0.2 falls back; a wrong value from it has not been demonstrated.

## 5. The frozen harness block L2-C on the targeted cases (historical comparison only)

| Case | Frozen L2-C | Wrapper v0.2 | Analytic value | Kind |
| --- | --- | --- | --- | --- |
| B1c | certified compatible, [1, 1] | unresolved, [0, 1] | not established | unsupported certificate |
| B2a | certified compatible, [2, 2] | unresolved, [0, 2] | 1 | **false retention through an assignment rule** |
| B2b | NameError | unresolved, [0, 2] | 1 | crash |
| B4b | demonstrated reduction, [2, 2] | unresolved, [0, 3] | 0 on a positive base domain | false retention |
| B5b | demonstrated reduction, [3, 3] | unresolved, [0, 4] | 3 | correct on this file |
| B6d, contract b | demonstrated reduction, [1, 1] | certified compatible, [2, 2] | 2 | false elimination (a zero value treated as a weight constraint) |
| B7a, B7b | unresolved, [1, 2], [2, 4] | [1, 1], [2, 3] | 1, 2 | less resolved |

These add to section 5 of the E1 report. The frozen harness is not modified, and its L2-C output must not certify the
endpoint.

## 6. Decisions taken inside this round that need the owner's confirmation

1. **Rule W2, a new exact rule.** The frozen witness search tries only directions with zero weight on the symbols
   inside the non-rational term, so it cannot find the directive's witness `(1, −1, 0)`. v0.2 verifies it with the rule
   "a non-zero rational function of `e^(1/D)` with rational coefficients is not zero" (`e` is transcendental). The
   frozen exact rules do not contain it. Its scope is narrow (change ledger, section 2) and thirteen controls pass,
   eight of them negative. If the owner does not accept the rule, B7 is not qualified and the caps of B7a and B7b
   revert to "no witness".
2. **The directive's B7 control does not discriminate on the bound.** Its lower algebra is `span({x: 1})`, not zero,
   so the global cap closes the interval and `h_O = 0` follows without the restricted cap. It is kept as directed.
   B7b was added: there the first branch of A1 3.4 lowers the bound from 2 to 1, and a witness outside the restricted
   algebra, on the same model, leaves it at 2.
3. **Classes of a remaining auxiliary.** Free: a global parameter that is not the target of a rule or of an initial
   assignment. Unresolved: anything else that remains. The "fixed, non-zero" experiment of the directive is contract b
   with a value-setting assignment of the auxiliary; under contract a values are relaxed by definition and that case
   gives `h = g`. Treating a free global parameter as scalable under both contracts is a contract decision.
4. **An identically zero denominator means no admissible configuration under both contracts**, including contract a,
   where a classifier by free symbols would call the expression value-setting and drop it.
5. **Targeted comparison uses core fields.** Descriptive fields of each assignment and two projections are not
   compared on the targeted cases; the regression suite compares them on the 22 models.

## 7. Limits

- No aggregation code of the protocol exists. B3 was tested on a minimal tally written for it.
- E3 is qualified on fixtures only. Its correspondence with the 470 stored census fingerprints is a cohort endpoint.
- v0.2 does not follow rules or expand function definitions, does not decide real zeros of restrictions, does not
  search a second witness when the frozen one lies outside the restricted algebra, and does not repair a
  non-injective mapping.
- One fixture-validity check ran before the freeze: engine status and names of unknowns on the 32 files. The algebra
  was not read.
- The frozen harness result files are compared as data; their bytes are hashed for provenance only.
- Run times come from models with at most 9 unknowns.

## 8. Integrity

| Moment | Where | Result |
| --- | --- | --- |
| Freeze of expectations, cases, matrix (04:33:10Z) | owner's Mac | supplement B1 `a556fbf7…` 45 of 45; freeze 57 of 57; E1 20 of 20; no wrapper v0.2 file existed |
| Before the run (04:41:06Z) | owner's Mac | wrapper v0.2 manifest `7d7120b4…` 5 of 5; freeze 57 of 57; E1 20 of 20; B1 45 of 45; wrapper v0.1 3 of 3; E1 deliverables 15 of 15 |
| During the run | cloud workspace | 57 of 57 before, no entry changed after; four constituent manifests; both supplements |
| After the run | owner's Mac | see `POST_RUN_INTEGRITY_v0.2.txt` |

## 9. Files

`branch_qualification_v1/` (frozen): `BRANCH_EXPECTATIONS_v1.json`, `BRANCH_COVERAGE_MATRIX_v1.md`, builders, 32 case
files, `ENGINE_PREFLIGHT_v1.json`. `COHORT_FREEZE_v1.0_SUPPLEMENT_B1.txt`.
`wrapper_v0.2/`: `cw_endpoint.py`, `cw_accept.py`, `cw_targeted.py`, `cw_aggregate.py`, `cw_decide.py`,
`WRAPPER_v0.2.sha256`, `CHANGE_LEDGER_v0.2.md`, baseline and development records, `qualification_run/` with
`acceptance_results.json` and `QUALIFICATION_DECISION_v0.2.json`, this report, `DELIVERABLES_v0.2.sha256`.
Unchanged: freeze v1.0, supplement E1, expectations v1, v2 and v2 with E1, amendments A1 and A2, wrapper v0.1 and all
earlier acceptance records.
