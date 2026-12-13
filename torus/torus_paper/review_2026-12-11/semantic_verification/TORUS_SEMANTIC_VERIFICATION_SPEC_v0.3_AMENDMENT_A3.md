# TORUS — semantic verification specification v0.3: amendment A3

12 December 2026. Records the owner's decisions of 12 December (01:16): O8 approved, the FIA6 reporting correction,
and the provenance requirements for the Julia extraction. Written before fixture set v3, before any change to the
harness, and before the Julia extraction. The v1.0 record, erratum E1, amendment A2 with its erratum, fixture set v2
and the v2 development records are kept unchanged. Where A3 and earlier texts differ, A3 governs the corrective
qualification. Status: qualification failed in v1.0; corrective qualification pending.

## 1. Tolerance (O8; replaces A2, Section 1, "Pair scales")

**1.1 Rule.** Every reaction-rate comparison, for every pair of sides, side T included, uses

  `s_r(a, b) = max(U_r, |a|, |b|)`, agreement when `|a - b| <= 1e-9 s_r(a, b)`.

The band (`1e-6`), the all-zero rule and the 50-digit re-evaluation of side T are unchanged. The rule also replaces
side T's term scale in the local-parameter pass (P2) and in the constrained configurations (L1-H), which in harness v2
still used it. Side T's term scale `T_r` is computed and reported as a diagnostic (largest `T_r / U_r` per file). It
enters no acceptance decision.

**1.2 Source of `U_r` (author's addition; not in the owner's directive).** A2 took assignment-rule targets and
compartment sizes from R1. Under the principle of O8 no evaluator should set the tolerance of a comparison it takes
part in, and R1 takes part in T–R1 and R1–R2. A3 therefore derives `U_r` from the SBML file alone: the kinetic law
after function-definition expansion, assignment-rule targets evaluated from their own SBML expressions (in dependency
order, by the same evaluator), compartment sizes from the file. Where a symbol cannot be valued this way (an unset
compartment size, an unsupported construct), `U_r` is undefined, `s_r = max(|a|, |b|)`, and the reaction is listed.
If the owner rejects this item, the A2 sourcing is restored before the harness is hashed.

**1.3 Cancellation is recorded, not thresholded.** For each comparison where the scale is defined and
`max(|a|, |b|) > 0`, the harness records `kappa = scale / max(|a|, |b|)` (scale `U_r` for rates, `S_i` for
derivatives). Per block and pair it reports the largest `kappa` and the number of comparisons that agree under the
term-scaled tolerance but not under `1e-9 max(|a|, |b|)`. No acceptance threshold is attached. Term-scaled agreement
does not bound the relative error of a strongly cancelled rate: for `v = 1e12 - (1e12 - 1) = 1` the scale is about
`2e12` and the tolerance about 2000. Conversely, two correct double-precision evaluators can differ by about
`1.1e-16 kappa` in relative terms, so for `kappa` above about `1e7` no relative criterion at `1e-9` could be met
without reference evaluators of higher precision.

## 2. Controls (replaces A2, Section 1, controls table, for C-O1c only)

| Control | Injection | Expected |
| --- | --- | --- |
| C-O1a | side T's rate of `r1` forced to 0 | L1-C FAIL; R1–R2 agree; R1–R2 sub-verdict unchanged by the injection (unchanged from A2) |
| C-O1b | R2's rate of `r1` x (1 + 1e-4); `T_r` x 1e12 | L1-C UNRESOLVED; R1–R2 disagree; R1–R2 sub-verdict unchanged by the `T_r` injection (unchanged from A2) |
| C-O1c | side T's rate of `r1` x (1 + 1e-4); `T_r` x 1e12 | **L1-C FAIL** (was PASS); R1–R2 sub-verdict unchanged; **new row:** the block verdicts are the same with and without the `T_r` inflation |

C-B1, C-B2 and C-D1, and every mutation, keep their A2 expectations.

## 3. L2-C: intervals and the exact witness (replaces the witness rule of v0.3 and A1)

For each relation set the harness reports three quantities, and the expectations hold the fourth:

| Quantity | Definition |
| --- | --- |
| certified compatible dimension | dimension of the subspace satisfying every condition derived (exact or sufficient) |
| interval from the weight conditions | `[certified, dim g_x]`, where `g_x` is the subspace satisfying the exact (necessary and sufficient) conditions only; `g_x = g` when no relation is rational |
| interval with an exact witness | `[certified, dim g_x - 1]` when an exact incompatibility witness exists, otherwise the interval above |
| analytic dimension | hand-derived; in the expectations only, never in the algorithm |

**Exact witness (constructive).** For a relation `t = f` with a non-rational part:

1. Let `A` be the symbols occurring inside a non-rational subterm of `f` (an applied function such as `exp`, `log`,
   or a power with a non-rational exponent). The witness direction `v` is sought in `g_x` with weight 0 on every
   symbol of `A`. Its membership in `g_x` is checked by rank and recorded.
2. Admissible point: every free symbol equal to 1, initial-assignment targets computed from their own expressions.
3. With `lambda = 2`, the residual `R = 2^{w_t} f(z0) - f(2^{w_z} z0)` is formed with each non-rational subterm kept
   as a symbol `c_k` (its arguments are fixed by step 1, so its value does not change).
4. `v` is an exact witness if, at `z0`, numerator and denominator of `R` are each a single monomial in the `c_k`
   with a coefficient proved nonzero by its minimal polynomial, and each `c_k` value at `z0` is proved nonzero by
   one of: `exp` of a rational; `log` of a positive rational other than 1; a nonzero algebraic number.

Then `v` lies in `g_x` but not in the compatible subspace, so the compatible dimension is at most `dim g_x - 1`. If no
direction meets these conditions, the interval from the weight conditions is reported. A 50-digit numerical
evaluation is reported as a numerical observation and never changes an interval.

**FIA6_nonrational (expectation v3).** Relation `p2 = exp(p1)`; `g` is spanned by `(p1: 1, x1: 1)` and
`(p2: 1, x2: 1)`. Expected: certified compatible dimension 0; interval from the weight conditions `[0, 2]`; an exact
witness with weight 0 on `p1` and nonzero weight on `p2` (at `p1 = 1`, `p2 = e`, `lambda = 2`, the image `(1, 2e)`
violates `p2 = exp(p1)`); interval with the witness `[0, 1]`; analytic dimension 0; status "unresolved".

## 4. Julia extraction (O4, provenance)

`extract_models.jl` v3 records, in its first line: the Julia version; the active project (`Base.active_project()`)
with the SHA-256 of its `Project.toml` and of the `Manifest.toml` beside it; the versions of StructuralIdentifiability,
AbstractAlgebra and Nemo (`pkgversion`, with `Pkg.dependencies()` as fallback); the SHA-256 of the script itself.
Each model record holds the SHA-256 of the file and of the evaluated `@ODEmodel` block. Two robustness changes: a
fraction is recognised as `AbstractAlgebra.FracElem` instead of a concrete type name; versions do not require
`pkgversion`. The extraction counts as complete only with one environment record and one record with status ok for
each of the 12 Julia fixtures. An emulated extraction is development evidence only and never an input of record.
Any change to the script or to the reader after the real extraction is logged before the harness is hashed.

## 5. Versioning of expectations

Fixture set v3 = every file of fixture set v2, byte for byte, plus `expected_v3.json` and `mutations_v3.json`, with
its own manifest. The v2 manifest and expectation files are kept.

## 6. Reading of PARTIAL

An expected PARTIAL on a deliberately unsupported fixture qualifies the harness's handling of that case. It does not
establish semantic verification of that fixture.

## 7. Order and stop

A3; fixture set v3 hashed; harness v3 written and run in development; Julia extraction on the owner's machine; any
script or reader correction logged; harness hashed; the single corrective qualification; report of every fixture,
mutation, control and required block as matched, mismatched or unexecuted; stop. No further run is authorised
automatically. No cohort, BM3 or BM2-B execution; no change to the production engines, the manuscript, CA-1 or the
failed R1 status.
