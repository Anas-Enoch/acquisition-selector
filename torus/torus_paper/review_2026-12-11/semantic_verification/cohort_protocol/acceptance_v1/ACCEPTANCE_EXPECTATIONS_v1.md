# TORUS cohort audit — wrapper acceptance expectations v1 (hand-derived)

12 December 2026. Written and hashed before any wrapper code exists. Machine-readable values:
`ACCEPTANCE_EXPECTATIONS_v1.json`. This file gives the derivations. Nothing here was produced by a TORUS engine, by
the frozen harness or by a reference simulator.

**What these expectations are for.** Protocol v0.2 with amendment A1 defines quantities that the frozen harness does
not output: the upper subspace `U`, the domain test, the dimension cap in every interval, the two parameter
projections, the restriction to absolute observations, movement, certificates. The wrapper will compute them. It is
accepted only if it reproduces every value below on the 18 existing L2-C fixture files (9 models at two SBML levels)
and on 24 new files (12 small cases at two levels). Fixture set v3 and its expectations are not changed.

**What they are not.** They are not a requalification of the harness. They have the same author as the protocol, so
a shared misreading of a definition would pass. The arithmetic check in `write_expectations_v1.py` recomputes ranks
and lists from the hand-typed bases and found no slip; it does not check the derivation of `L` and `U`.

## 1. Conventions

- Time and the compartment `c1` (size 1) are known and have weight zero. A reaction with rate `v` that changes
  species `x` imposes `weight(v) = w_x`.
- Coordinates are named. Vectors are written as `{coordinate: weight}`. `m_i = {p_i: 1, x_i: 1}`.
- Contract `a` is K-IA(a) (dependency-preserving, value-relaxed). Contract `b` is K-IA(b)
  (initial-assignment-preserving). "same as a" means that every value is identical.
- Regime "O-alg/O-rel" is the unrestricted algebra. Its `certificates` list is the claim under O-rel. Regime "O-abs"
  is the restriction to `w_x = 0` for every state.
- `pi_common`: projection on all parameter coordinates. `pi_independent`: projection on the parameters that are not
  targets of an assignment in scope. `pi_moving_h`: lower end, projection of `L` on parameters whose movement is
  certified; upper end, projection of `U` on parameters not certified identically zero.
- Every upper end is `min(dimension from U, cap)` when a cap exists.
- `R = [low, high, denominator]` with denominator `dim pi_common(g)` of the same regime; `null` when it is zero.
- `retained`: some vector of `L` is nonzero there. `lost`: every vector of `U` is zero there and some vector of `g`
  is not. `unresolved`: the rest of the support of `g`. `certificates`: retained and movement certified.
- `restriction_polynomials`: collected from the expression as written, before simplification: for every division
  `a/b`, the numerator of `b` in lowest terms, recursively. Constants are dropped.

**How a result is compared.** Integers, lists and status strings: equal. `g`, `L`, `U`: equal as subspaces, whatever
the basis. A witness: a member of `U` before closure, nonzero exactly on the listed coordinates up to a common
factor. Polynomials: equal up to a nonzero constant factor. The `analytic` notes are never outputs.

## 2. The base models

| Base | Reactions | Algebra `g` |
| --- | --- | --- |
| MOD | `-> x1` at `c1*p1`; `x1 ->` at `c1*k1*x1`; the same for `x2`, `p2`, `k2` | `w_p1 = w_x1`, `w_k1 = 0`, likewise for module 2: `span(m1, m2)` |
| ONE | module 1 of MOD | `span(m1)` |
| MOD3 | three such modules | `span(m1, m2, m3)` |
| KU | `x ->` at `c1*k*u*x` | `w_k + w_u + w_x = w_x`: `span({k: 1, u: -1}, {x: 1})` |
| KUP | KU and `-> x` at `c1*p*(x^2 + 1)` | `x^2 + 1` forces `2 w_x = 0`; then `w_p = w_x = 0`: `span({k: 1, u: -1})` |
| PP | `-> x` at `c1*p1*x`; `x ->` at `c1*p2*x` | `w_p1 = 0`, `w_p2 = 0`: `span({x: 1})` |
| FIA1 | `x ->` at `c1*(p1 + p2)*x` | the sum forces `w_p1 = w_p2`, the rate forces both to zero: `span({x: 1})` |
| FIA2 | `-> x` at `c1*p1`; `x ->` at `c1*p2*x` | `w_p1 = w_x`, `w_p2 = 0`: `span({p1: 1, x: 1})` |
| FIA3 | `x ->` at `c1*p*x` | `w_p = 0`: `span({x: 1})` |

Under O-abs the algebras of MOD, ONE, MOD3, PP, FIA1, FIA2 and FIA3 become zero, because each basis vector has a
state coordinate that cannot be cancelled. KU keeps `{k: 1, u: -1}`. KUP is unchanged.

## 3. The nine existing fixtures

Each agrees with the hashed expectation of fixture set v3 (`d`, `compatible`, `dpi`, `dpi_compatible`, supports,
status, interval). The values added here are the new quantities only.

**FIA1_sum** (`p2 = 2*p1`). Graph condition `w_p2 = w_p1` holds on `g`. `L = U = g`. Certified compatible. No
parameter is in the support of `g`: every parameter projection is 0 and `R` is undefined.

**FIA2_certificate** (`p2 = 2*p1`). `w_p2 = w_p1` with `w_p2 = 0` on `g` gives `w_p1 = 0`. `L = U = 0`. Demonstrated
reduction. `pi_common`: 1 → 0, `R = 0/1`. `p1` is lost. Independent parameters `{p1}`: 1 → 0.

**FIA3_state** (`p = x(0)`). `w_p = w_x` with `w_p = 0` on `g` gives `L = U = 0`. Demonstrated reduction. No
parameter in the support of `g`; `R` undefined. The independent parameter set is empty.

**FBD_basis** (`p2 = 2*p1`). `w_p2 = w_p1` on `span(m1, m2)` gives `L = U = span(m1 + m2)`. `pi_common`: 2 → 1,
`R = 1/2`. Independent parameters `{p1, k1, k2}`: `g` projects to dimension 1 (only `p1`), and so does `h`. Retained:
`p1`, `p2`. `p2` is a dependent target that changes along the retained direction.

**FIA4_chain_mixed** (`q = c1*p1`, `p2 = q + p1`, `q` auxiliary). After elimination and `c1 = 1`: `p2 = 2*p1`. As FBD.

**FIA7_chain_elimination** (`q = p1 + 1`, `p2 = q - 1`). After elimination: `p2 = p1`. As FBD.

**FIA5_value_setting** (`p1 = 2*c1`, value 2). Contract a: not in scope, `L = U = g`, `R = 1/1`, `p1` retained and
certified. Contract b: `p1 = 2` forces `w_p1 = 0`, `L = U = 0`, demonstrated reduction, `R = 0/1`, `p1` lost. Under b
the only independent parameter is `k1`, which `g` does not move: independent projections are 0.

**FIA5z_value_zero** (`p1 = 0*c1`, value 0). Contract a: as FIA5 a. Contract b: `p1 = 0` puts no condition on
`w_p1`; `L = U = g`; `R = 1/1` at the level of weights. `p1` is identically zero, so it does not move:
`pi_moving_h = [0, 0]`, `retained_weight_not_moving = [p1]`, no certificate. This is the case where weight support
and movement differ.

**FIA6_nonrational** (`p2 = exp(p1)`). The calculus needs `w_p1 = 0` inside `exp` and then `w_p2 = 0`: `L = 0`.
`U = g`. The witness `m2` (zero on `p1`) at `p1 = 1`, `p2 = e`, `λ = 2` gives `2e ≠ e`: cap 1. `dim h ∈ [0, 1]`,
unresolved. `pi_common(h) ∈ [0, min(2, 1)] = [0, 1]`, `R ∈ [0, 1/2]`; without the cap the upper end would be 1.
Independent parameters: `[0, 1]`. Movement of `p2`: unresolved. `p1` and `p2` unresolved.

## 4. The twelve new cases

**NC01** MOD, `p2 = p1*(p1 - 1)/(p1 - 1)`. Reduced `p1`. Restriction `p1 - 1`. Graph: `w_p2 = w_p1`,
`U = span(m1 + m2)`. `p1 - 1` is homogeneous only for `w_p1 = 0`: `L = 0`. No witness is searched for a domain.
`dim h ∈ [0, 1]`, unresolved (domain). `pi_common(h) ∈ [0, 1]`, `R ∈ [0, 1/2]`. `p1`, `p2` unresolved.

**NC02** MOD, `p2 = p1*(p1^2 + 1)/(p1^2 + 1)`. Restriction `p1^2 + 1`, not homogeneous for `w_p1 ≠ 0`. Same outputs
as NC01. Over the reals the factor has no zero and the true answer is `U`; the audit does not decide this.

**NC03** MOD, `p2 = 1/(1/p1)`. The inner division gives the restriction `p1`; the outer denominator `1/p1` has
numerator 1. Reduced `p1`. A monomial is homogeneous for every weight: `L = U = span(m1 + m2)`. As FBD, with one
restriction recorded.

**NC04** MOD, `p2 = 1/(1/(p1 - 1)) + 1`. Restriction `p1 - 1` from the inner division. Reduced `p1`. As NC01.

**NC05** MOD, `p2 = p1 - p1`. Reduced 0: value-setting, zero. Contract a: not in scope, `L = U = g`, `R = 2/2`.
Contract b: `p2 = 0`, no weight condition, `L = U = g`, `R = 2/2`; `p2` identically zero: `pi_moving_h = [1, 1]`,
`retained_weight_not_moving = [p2]`, certificate `p1` only. Independent parameters `{p1, k1, k2}`: 1.

**NC06** ONE, `p1 = x1(0)`. Graph `w_p1 = w_x1` holds on `g`. `L = U = g`, certified compatible, `R = 1/1`. The only
independent parameter is `k1`: independent projections 0 while the common projection is 1. `p1` is a dependent
target that changes along the retained direction, with a certificate under O-rel.

**NC07** KU, `k = 2*x(0)`. Graph `w_k = w_x`. In `a·{k: 1, u: -1} + b·{x: 1}` this is `a = b`:
`L = U = span({k: 1, u: -1, x: 1})`. Demonstrated reduction, 2 → 1. Unrestricted: `pi_common` 1 → 1, `R = 1/1`,
`k`, `u` retained. O-abs: `g_O = span({k: 1, u: -1})`, and `w_x = 0` leaves nothing of `h`: `R = 0/1`, `k`, `u` lost.
The same model keeps its parameter-acting direction in one regime and loses it in the other.

**NC08** ONE, `p1 = exp(k1)`. Calculus: `w_k1 = 0` (true on `g`), `w_p1 = 0`: `L = 0`. `U = g = span(m1)`. Witness
`m1` at `k1 = 1`, `p1 = e`, `λ = 2`: `2e ≠ e`. Cap `1 − 1 = 0 = dim L`: closure, `h = L = 0`, `U := L`. Demonstrated
reduction by witness closure. `R = 0/1`, `p1` lost.

**NC09** KUP, `p = 0*c1`. Contract a: not in scope. Contract b: `p = 0`, no weight condition, and `w_p = 0` on `g`
anyway. `L = U = g` under both, in both regimes; `R = 1/1`; `k`, `u` retained with certificates under O-rel and
O-abs. Under b the model is `dx/dt = -k*u*x`, which also admits `{x: 1}`. That direction is not in `g` and must not
be reported.

**NC10** PP, `p2 = p1`. Graph `w_p2 = w_p1` holds on `g` (both zero). `L = U = g`, certified compatible, no
parameter in the support, `R` undefined. The constrained model is `dx/dt = 0` and admits `{p1: 1, p2: 1}`, which is
not in `g` and must not be reported.

**NC11** MOD3, `p2 = 2*p1`, `p3 = exp(p1)`. Rational part: `w_p2 = w_p1`, `U = span(m1 + m2, m3)`, dimension 2.
Non-rational part: `w_p1 = 0`, `w_p3 = 0`; on `a(m1 + m2) + b·m3` this gives `a = b = 0`: `L = 0`. The witness is
searched in `U`: the directions with zero weight on `p1` are the multiples of `m3`; at `p1 = 1`, `p2 = 2`, `p3 = e`,
`λ = 2` gives `2e ≠ e`, and `p2 = 2*p1` still holds. Cap `2 − 1 = 1`. `dim h ∈ [0, 1]`, unresolved.
`pi_common(h) ∈ [0, min(2, 1)] = [0, 1]`, `R ∈ [0, 1/3]`. Independent parameters `{p1, k1, k2, k3}`: `[0, 1]`.

**NC12** MOD, `p2 = 3*(p1 - 1)/(p1 - 1)`. Reduced 3: value-setting, nonzero, with the restriction `p1 - 1`.
Contract a: the assignment is relaxed together with its restriction; `L = U = g`, `R = 2/2`. Contract b: `p2 = 3`
forces `w_p2 = 0`, `U = span(m1)`; the restriction forces `w_p1 = 0` in `L`: `L = 0`. Unresolved (domain).
`R ∈ [0, 1/2]`. `p2` lost, `p1` unresolved.

## 5. Coverage asked for by the directive

| Required | Cases |
| --- | --- |
| Cancelled factor that restricts the domain; factor with no admissible zero | NC01, NC12; NC02 |
| Nested denominator restrictions | NC03, NC04 |
| Identically zero targets; weight support against movement | FIA5z, NC05, NC09 |
| Common and independent-target projections | FBD, FIA5 b, NC05 b, NC06 |
| Observation-restricted compatibility | NC07, NC09 |
| Witness cap tightening; exact closure | FIA6, NC11; NC08 |
| Both examples of symmetries introduced by constraints | NC09, NC10 |
| Mixed rational and unresolved constraints | NC11 |
| Movement unresolved | FIA6, NC08, NC11 |

Not covered, and why: an auxiliary free quantity that remains after elimination (no such fixture exists, and the
frozen harness already reports that case as unresolved without new quantities); the steady-state regime (amendment
A1 limits the new quantities to the dynamic regime).

## 6. Engine v4.3 as side T on fixture set v3

Expected: every block verdict equals `results_v3.json`, except block L1-G on
`FG14_dynamic_species_in_exponent_L2V4.xml` and `…_L3V1.xml`, where the expected verdict is FAIL.

Derivation. The fixture is `A ->` with modifier `B` and law `c1*k1*A^B`, and `-> B` with law `c1*k2`. Engine v4.3
replaces the exponent symbol `B` by its model value 2 and goes on. The constraints `w_k1 + w_A = 0` and
`w_k2 = w_B` are linear, so no exclusion is raised and the engine's status is `ok`. The scanner and the hand list
both give class G14. By the frozen verdict rule (hand list equals the scan, engine disagrees) the verdict is FAIL.

Other blocks on these two files: not applicable. Fixture set v3 uses the FG files in block L1-G only.

All other files: engines v4.3 and v4.4 differ by the guard alone; the bodies of `load`, `fix_exponents` and `weight`
are identical in v4.4 and v4.5 (compared in this session); no other fixture has a species in an exponent.

Confidence: likely, not certain. `analyze` of v4.3 has not been run on these files. If v4.3 raises a different
exclusion there, the reason is outside the frozen table and the verdict would be PARTIAL. Either outcome is recorded
as found; neither changes the expectation after the fact.
