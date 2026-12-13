# TORUS cohort wrapper v0.2 — change ledger

12 December 2026. Owner directive "Final Targeted Branch Qualification". Wrapper v0.1 (`WRAPPER_v0.1.sha256`, `044aee91…`)
is preserved unchanged; v0.2 is a new folder. `cw_endpoint.py` and `cw_accept.py` of v0.2 were produced from the v0.1
files by a list of exact text replacements, each required to match once. No frozen expectation was changed.

Order of events: branch expectations, cases and coverage matrix frozen (`COHORT_FREEZE_v1.0_SUPPLEMENT_B1.txt`,
`a556fbf7…`, verified on the owner's Mac 04:33:10Z) → baseline of unchanged v0.1 on the frozen cases → v0.2 written →
development runs → manifest → run of record.

## 1. Baseline: wrapper v0.1, unchanged, on the 32 frozen case files (engine v4.3; informative, not an acceptance run)

| Case | v0.1 result | Against the frozen expectation | Reading |
| --- | --- | --- | --- |
| B1a, B1b | as expected | values equal | no defect |
| B1c unresolved auxiliary | "certified compatible", [1, 1] | expected unresolved, [0, 1] | **demonstrated defect: a retention certificate from an unsupported extension** |
| B2a rule-defined symbol | unresolved, [0, 2] | joint domain reported "established"; movement not all unresolved | bounds already conservative; flags wrong |
| B2b function call | NameError, no output | expected unresolved, [0, 2] | **demonstrated defect: crash** |
| B3a zero denominator | contract a: "certified compatible", [2, 2]; contract b: as expected | expected "no admissible configuration" under both | **demonstrated defect: a certificate for an expression that has no value** |
| B4a, B4b | as expected | values equal | no defect |
| B5a | as expected | values equal | no defect |
| B5b collision | "demonstrated reduction", [3, 3], lost `r1__k` | expected fallback [0, 4] | the mapping is not injective; the answer equals the truth (3) on this file because of the order of the coordinates. No wrong value demonstrated |
| B6a to B6d | as expected | values equal | no defect |
| B7a, B7b | no witness: [1, 2] and [2, 4] | expected [1, 1] and [2, 3] | loss of resolution, not unsoundness: the frozen search cannot find a witness with weight on the exp argument |

## 2. Changes of `cw_endpoint.py` (v0.1 → v0.2)

| # | Branch | Change | Effect on the 22 regression models |
| --- | --- | --- | --- |
| 1 | all | every output carries `branches` (the branches taken), `version`, `fallback`, `auxiliary_classes`, `interval_defined` | new fields only |
| 2 | B1 | a model quantity outside the unknowns that remains in an assignment is classed free (global parameter, not the target of a rule or initial assignment) or unresolved (anything else). Any unresolved one → fallback | none has a remaining auxiliary |
| 3 | B1 | tag when a value-set auxiliary target is eliminated by substitution | tag only |
| 4 | B2 | a missing dependency (rule-defined symbol, function call, unknown identifier below an unread node) → fallback: `U = g` as well as `L = 0`; no witness search | none has a missing dependency |
| 5 | B2 | identifiers of function definitions are read as applied functions (v0.1 crashed) | none has a function definition |
| 6 | B3 | a written denominator that is identically zero is detected for every assignment before classification, under both contracts | none has one |
| 7 | B4 | tag only; the v0.1 computation is kept | tag only |
| 8 | B5 | the symbol mapping is tested for injectivity; if two identifiers are one symbol → fallback, and the rows are not built | all are injective |
| 9 | B6 | tag only; the v0.1 computation is kept | tag only |
| 10 | B7 | `verify_direction`: exact verification of a witness, separate from discovery; `supplied_witness` argument | not used unless supplied |
| 11 | B7 | second search, only when the frozen search finds nothing and only inside the scope of rule W2; restricted algebra first | the frozen search finds the witness in FIA6, NC08, NC11; NC13 is outside the scope (sqrt; joint domain not established) |
| 12 | B7 | `cap_trace` under O-abs: which branch of A1 3.4, membership, restricted upper dimension before closure. The cap formula is the v0.1 one | new field only |
| 13 | all | fallback: `L = 0`, `U = g`, joint domain "not established", every movement "unresolved", no "domain" reason | none is a fallback |
| 14 | all | the frozen `l2c` comparison is wrapped: an error of the frozen block is recorded, not raised | none raises |

**Rule W2 (new exact rule, B7).** A number that is a rational function with rational coefficients of `t = e^(1/D)` and is
not the zero function is not zero, because `e` is transcendental. Scope: the joint domain is established, no fallback, no
remaining auxiliary, every non-rational term is `exp`, no restriction polynomial in scope; point = the admissible point
of the frozen construction (free symbols 1, targets from their expressions); direction scaled to integer weights;
`λ = 2`. The frozen rules (A3 section 3, step 4) do not contain it. Thirteen controls are run with the acceptance.

**Fallback.** Conservative by construction: it can issue neither a retention certificate (`L = 0`) nor an exclusion
(`U = g`), and no movement certificate.

## 3. Other new files

- `cw_targeted.py`: comparison with the frozen branch expectations (values, tags, verification). No model computation.
- `cw_aggregate.py`: minimal tally for B3. Not the cohort aggregation of the protocol.
- `cw_accept.py`: the v0.1 driver with the regression expectations read from v2 with E1, supplements E1 and B1 in the
  integrity checks, the targeted section, the comparison of regression outputs with v0.1, controls of rule W2.
- `cw_decide.py`: the frozen criterion as a script; tested on development run 4 (PASS, 35 of 35) and on a copy with one
  targeted row edited by hand to a mismatch (FAIL, 33 of 35). The edited copy is not a result.

## 4. Development runs and corrections

| Run | Scope | Result | Correction |
| --- | --- | --- | --- |
| dev 1 | targeted cases, engine v4.3 | 1,804 values compared, 0 mismatched; 8 errors, all in B7: `ilcm()` called with one argument | least common multiple with a leading 1 |
| dev 2 | same | the same 8 errors: `ilcm(1)` with an empty list is still one argument | own helper `_lcm` |
| dev 3 | same | 2,332 compared, 0 mismatched, 0 errors | none |
| dev 4 | full driver | regression 4,688 of 4,688 per engine; 176 of 176 blocks unchanged against v0.1; targeted 2,332 of 2,332 per engine; tally, rule W2 controls, E3 as expected; 35 of 35 conditions | none |

One correction was made before dev 1 and is change 5 above: the baseline had shown the crash on the function call.
No expectation was changed at any point. No targeted value mismatched in any development run: the only failures were
the two crashes of the least-common-multiple call.

## 5. What v0.2 does not do

- It does not follow assignment rules or expand function definitions: those blocks are fallbacks.
- It does not decide real zeros of restrictions (NC02 stays [0, 1]).
- It does not search a second witness when the frozen search finds one outside the restricted algebra.
- It does not make the symbol mapping injective; it detects non-injectivity and falls back.
