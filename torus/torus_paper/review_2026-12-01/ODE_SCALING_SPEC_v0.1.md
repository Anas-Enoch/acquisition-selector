# TORUS item 3 — exact ODE-level scaling algebra versus the reaction-wise algebra (spec v0.1, 1 Dec 2026)

Written before any run of `ode_scaling.py`. Results are reported whichever way they come out.

**Question.** For the rational models of the 626-model census, how often does the reaction-wise algebra 𝔤_T equal the
full diagonal scaling algebra 𝔤_F of the model's ODE, and where do they differ?

**Object.** For each analysed model (`lie/runs/ebi_user_full_v44_derived`, status ok), the declared ODE
dx_i/dt = Σ_r N_ir v_r (division by a compartment volume is a constant factor and does not affect scalings), built
from the SBML file with:
- decimals in MathML as exact rationals (`exact_census.rewrite_literals`);
- stoichiometric coefficients read as exact rationals from the XML `stoichiometry` attributes (default 1 in Level 2);
- compartment sizes substituted by their exact declared values (they are known constants, weight 0);
- exponent parameters fixed at their exact declared values, as in the engine (v4.4 `fix_exponents`); time has weight 0.

Unknowns are exactly those of 𝔤_T: parameters, local parameters, boundary species and dynamic species.

**Eligibility (rational models).** Every f_i, after `cancel`, is N_i/D_i with N_i and D_i polynomial in the unknowns
(coefficients may contain time). Other models are reported as non-rational, with the reason.

**Algebra (Hubert & Labahn 2013).** With f_i = N_i/D_i in lowest terms, a diagonal scaling w leaves the ODE invariant
with time weight 0 iff N_i and D_i are each weighted-homogeneous and wt(N_i) − wt(D_i) = w_i (dynamic). At steady
state the last condition is dropped (each equation may rescale). The constraint rows are integer exponent
differences. 𝔤_F is their kernel over ℚ (FLINT); the maximal scaling matrix is the row Hermite normal form of an integer
kernel basis obtained from the HNF transform of the transposed constraint matrix. f_i ≡ 0 imposes nothing.

**Endpoints (dynamic regime primary; steady state secondary, compared on the weight coordinates).**
1. Inclusion 𝔤_T ⊆ 𝔤_F, checked exactly (it holds by construction; a failure is an implementation error).
2. Equality: dim 𝔤_F = dim 𝔤_T. Count of equal models among the rational ones.
3. Every gap: Δdim, the change in parameter-acting dimension, and the symbols moved by the extra directions.

**Cross-checks.** (a) desr (Tanburn's implementation of Hubert–Labahn, commit cbebb5db, ported to Python 3 with
syntax-only changes) on the same f_i, dynamic regime, 120 s per model: same lattice (identical FLINT HNF). (b) The
census's numerical gate 1 and the BM2-A adjudication (exact ODE-level symmetries missed in BIOMD 320, 321, 463, 863).

**Limits.** 900 s per model; a timeout is reported, not retried. No change to the census or the engine.

## Amendment A1 (1 Dec 2026, after 10 of 626 models; no comparison result had been read)

**Why.** In v0.1 the lowest-terms form was computed by SymPy `cancel(together(f))`. BIOMD 13 and 18 ran for more
than 3 minutes without finishing; with FLINT the expanded numerator of one species of BIOMD 13 (Pi_ch, 9 rate terms
with distinct denominators) exhausted 4 GB. Full expansion is infeasible for such models.

**Change (ode_scaling.py v0.2).**
1. Tier 1 (the specified Hubert–Labahn computation, unchanged in substance): the lowest-terms form is computed with
   FLINT multivariate gcd over ℚ (SymPy `cancel` kept as fallback for constants FLINT cannot represent). A model whose
   intermediate numerator or denominator exceeds 200 000 terms, or whose product would exceed 4·10⁶ terms by the length
   bound, is marked "tier 1 not computed". Check before the run: tier-1 v0.2 output identical to v0.1 (including the
   HNF hash) on all 13 models v0.1 had finished (the 10 of the run and BIOMD 27, 313, 320, 463).
2. Tier 2 (new, all rational models): f is w-homogeneous of degree d iff Σ_j w_j x_j ∂f/∂x_j = d·f. This system is
   evaluated, with exact forward differentiation, at s_i + 3 random points per species (s_i = unknowns in f_i) modulo
   the prime 2³¹ − 1, discarding points where a divisor vanishes. Each kept equation is the reduction of the exact
   rational equation, so rank mod p ≤ rank over ℚ and the null-space dimension D_p ≥ dim 𝔤_F. With 𝔤_T ⊆ 𝔤_F:
   D_p = dim 𝔤_T **certifies** 𝔤_F = 𝔤_T. D_p > dim 𝔤_T is only a candidate gap (the test is one-sided). Dynamic regime:
   d_i = w_i; steady state: d_i free (species with f_i ≡ 0 omitted). Also checked: every 𝔤_T basis vector satisfies the
   reduced system (a failure would be an implementation error).
3. Reporting: tier-1 results as specified; for tier-1-infeasible models, tier 2 certified equal / candidate gap; on
   tier-1 models, agreement of D_p with dim 𝔤_F as a cross-check.

**A1 revision (v0.3, same day; a partial summary of the v0.2 run, 119 models with no gap, had been read).** The v0.2 run was stopped at 283 models:
BIOMD 239 (360 unknowns) was killed by the container's out-of-memory killer inside tier 1, losing its tier-2 result.
v0.3 changes only resource handling: tier 2 runs first and its record is kept if tier 1 then fails; each model process
is capped at 3 GiB; the tier-1 size bound counts terms × max(1, unknowns/100). Results for models where neither bound
is reached are unchanged (checked on the 13 earlier test models).
