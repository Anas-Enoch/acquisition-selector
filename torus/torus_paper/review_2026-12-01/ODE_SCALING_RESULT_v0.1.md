# TORUS item 3 — reaction-wise algebra versus the ODE-level scaling algebra: result (1 Dec 2026)

Specification: `ODE_SCALING_SPEC_v0.1.md` with amendment A1 and its v0.3 revision. Code: `ode_scaling.py` v0.3.1
(v0.3 with the non-rationality label chosen deterministically). Two full runs (v0.3 and v0.3.1) gave identical
records for all 626 models, run time aside.
Run: all 626 analysed models (v4.4-derived census), 2 processes, Linux, Python 3.13, python-flint 0.9.0 (FLINT 3.6.0).
Outputs: `ode_scaling_results.jsonl` (one record per model), `ode_scaling_summary.txt`, `compare_gate1.txt`,
`desr_check.jsonl`, `desr_check_summary.txt`. Hashes in `HASHES_ITEM3.txt`.

## What was compared

𝔤_T: the census's reaction-wise algebra, rebuilt exactly. 𝔤_ODE: the full diagonal scaling algebra of the declared ODE
(exact literals, exact stoichiometry, exact compartment sizes, exponent parameters fixed as in the engine, time weight 0),
by Hubert & Labahn (2013): f_i = N_i/D_i in lowest terms; N_i and D_i weighted-homogeneous; wt(N_i) − wt(D_i) = w_i in
the dynamic regime, dropped at steady state. Kernel and integer lattice with FLINT (HNF).

Tier 1 = that computation. Tier 2 = certified upper bound D_p ≥ dim 𝔤_ODE from the Euler identity mod 2³¹ − 1; with
𝔤_T ⊆ 𝔤_ODE, D_p = dim 𝔤_T proves equality.

## Results

| | Dynamic | Steady state |
|---|---|---|
| Analysed models | 626 | 626 |
| Non-rational right-hand side | 139 | 139 |
| Rational | 487 | 487 |
| Tier 1 computed | 474 | 474 |
| 𝔤_T ⊆ 𝔤_ODE (tier 1) | 474 / 474 | 474 / 474 |
| 𝔤_T = 𝔤_ODE, tier 1 | 470 | 470 |
| 𝔤_T = 𝔤_ODE, certified by tier 2 (tier 1 too large) | 12 of 13 | 12 of 13 |
| **𝔤_T = 𝔤_ODE established** | **482 / 487** | **482 / 487** |
| Exact gaps | 4 (BIOMD 320, 321, 463, 863) | the same 4 |
| Unresolved | 1 (BIOMD 239) | 1 (BIOMD 239) |

Gaps (dim 𝔤_T → dim 𝔤_ODE; parameter-acting dimension):
- BIOMD 320: dynamic 3 → 6 (2 → 5); steady 10 → 13 (9 → 12). Moved only at ODE level: F_B, F_G, f_COMT.
- BIOMD 321: dynamic 2 → 5 (1 → 4); steady 5 → 8 (4 → 7). Moved only at ODE level: F_G, f_AADC, f_COMT.
- BIOMD 463: dynamic 5 → 6 (5 → 6); steady 27 → 28 (21 → 22). Moved only at ODE level: parameter_23 (and parameter_6, dynamic).
- BIOMD 863: dynamic 4 → 5 (4 → 5), direction alpha ↦ λ²·alpha, U ↦ λ⁻¹·U; steady 9 → 10 (9 → 10).

Non-rational reasons (139): non-integer power of an unknown 96, exp 31, log 8, Abs 2, tanh 2.

Unresolved: BIOMD 239 (363 unknowns). Tier 1 exceeded the 3 GiB cap; tier 2 does not apply because the rate laws contain
the constant π, which cannot be reduced mod p.

Checks:
- Tier 2 equals dim 𝔤_ODE in all 465 tier-1 models where it applies (9 contain log, exp or a non-integer power of a
  constant and are not evaluable mod p). No tier-1 model gave D_p < dim 𝔤_ODE (which would be an error).
- Every 𝔤_T basis vector satisfies the reduced Euler system in all 487 models.
- Exact stoichiometric coefficients equal the engine's doubles in all 487 rational models.
- desr (120 s per model): identical lattice (same FLINT Hermite normal form) in all 421 of the 474 tier-1 models it
  completed, including the gap models BIOMD 320 and 321; 53 tier-1 models timed out, among them BIOMD 463 and 863.
  `desr_check_summary.txt`.

## Against gate 1 and BM2-A (post hoc, `compare_gate1.txt`)

- The 4 exact gaps are exactly BM2-A's 4 "exact missed symmetry" models, with the same number of extra directions.
- Gate 1 (double precision) flagged all 4. It also flagged BIOMD 293 (both regimes) and 608 (steady state), where
  𝔤_T = 𝔤_ODE exactly; this agrees with their BM2-A label "near-symmetry".
- No rational model has a gap that gate 1 missed.
- The other 6 BM2-A models (217, 246, 385, 426, 1022, 1042) are non-rational; BIOMD 1042 stays unresolved.

## Limits

- Non-rational models (139 of 626, 22%) are outside this comparison.
- The comparison is of diagonal scaling algebras only; it says nothing about non-scaling symmetries.
- Amendments: A1 (after 10 models: FLINT gcd reduction, size bound, tier 2); a fix after 112 models of the v0.2 run
  (three non-rational models, BIOMD 172, 176 and 177, had passed because rationality was checked species by species
  after expansion had started); and the v0.3 revision (after 283 models of the restarted run, an out-of-memory kill; a
  partial summary of 119 models, all equal, had been read). Results of models in which no
  bound was reached are identical across versions where compared (14 models against v0.1, 298 against v0.2, all
  626 between v0.3 and v0.3.1); one v0.2 record differed only in the non-rationality label (BIOMD 411: sin versus exp), which v0.3.1 fixed. Superseded
  outputs are in `superseded/`.
