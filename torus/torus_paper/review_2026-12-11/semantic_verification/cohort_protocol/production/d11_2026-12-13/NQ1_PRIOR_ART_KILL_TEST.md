# NQ1: prior-art kill test for compositional two-sided certificates of diagonal scaling symmetry

13 December 2026. Research qualification only: no implementation, no production rerun, no frozen artifact changed, no manuscript edit.

**Verdict: documented negative novelty finding.** The proposed procedure is available in prior work or follows from it with standard modifications, and TORUS already ran it on 1 December as item 3. The reuse component has no cost to reduce on the BioModels workload, and the cancellation-recovery component has four test models, all already recovered exactly. No research gap survives that would justify a feasibility experiment.

## Prior art

### Hypothesis tested

"Reaction-wise biochemical network structure permits efficient construction, independent verification and reuse of two-sided certificates for diagonal scaling symmetry spaces." Mechanism as proposed: reaction-wise identities give a certified lower subspace; exact Euler-residual rank witnesses give an upper subspace; coincidence certifies completeness within the diagonal class; exact residual identities recover directions missed reaction-wise; dependency-aware reuse lowers certification cost across model variants. The underlying identities were treated as classical from the start, as the amendment required.

### Closest existing algorithm

The closest algorithm is the evaluation scheme of [Hubert and Sedoglavic 2006](https://doi.org/10.48550/arxiv.cs/0604060) (arXiv preprint), combined with the exact lattice computation of [Hubert and Labahn 2013](https://doi.org/10.1007/s10208-013-9165-9). Hubert and Sedoglavic reduce the infinitesimal conditions for scaling and translation symmetries to a linear system, evaluate it at random specialisations of the variables and parameters until the system is square, and take its kernel by Gaussian elimination (their Section 4.1, Remark 9). They name one error mode: an unlucky specialisation adds spurious symmetries, never removes true ones. A spurious symmetry is caught by evaluating the computed symmetry on the original system (Remark 10), at cost linear in the size of the straight-line program. That is the upper-bound-plus-verification structure of NQ1, in polynomial time (their Theorem 1).

Hubert and Labahn compute the maximal scaling of a rational system exactly. Write each right-hand side in lowest terms, collect the exponent differences of numerator and denominator monomials into an integer matrix K, and read the maximal scaling off the unimodular multiplier of the row Hermite normal form of K; every other integer scaling is an integer combination of it (their Section 5, Proposition 5.1). The method is complete within diagonal scalings and needs no bounds, and the authors mention no probabilistic or evaluation-based variant. [Tanburn et al. 2025](https://doi.org/10.48550/arXiv.2512.13455) (arXiv preprint) implement this algorithm as desr, prove maximality the same way, and show it on models up to a cell-cycle network; they report no census and no evaluation-based check.

TORUS item 3 (`ODE_SCALING_SPEC_v0.1.md` with amendment A1, result of 1 December) already combines these pieces. Tier 1 is the Hubert–Labahn computation. Tier 2 evaluates the Euler identity at random points modulo 2^31 − 1, giving the upper bound D_p ≥ dim 𝔤_ODE, and D_p = dim 𝔤_T certifies equality. The inclusion 𝔤_T ⊆ 𝔤_ODE is checked exactly. NQ1's mechanism is therefore not new to TORUS either.

### Claim-by-claim novelty matrix

| # | NQ1 component | Closest prior result | Status |
|---|---|---|---|
| C1 | Reaction-wise identities give a lower subspace 𝔤_T ⊆ 𝔤_ODE | A scaling that leaves each term of a sum homogeneous of the right weight leaves the sum so. Hubert–Labahn's K computed from unreduced terms gives a sublattice of the one from lowest terms | Elementary; recorded in the TORUS spec as holding by construction |
| C2 | Exact Euler-residual rank witnesses give an upper subspace | Euler's identity for weighted-homogeneous functions (classical); random specialisation errs only towards extra symmetries ([Hubert and Sedoglavic 2006](https://doi.org/10.48550/arxiv.cs/0604060), Remarks 9–10); repeated specialisation until the rank stabilises ([Sedoglavic 2007](https://doi.org/10.1007/978-3-540-73433-8_20), Remark 22); modular evaluation for rank in polynomial time ([Sedoglavic 2002](https://doi.org/10.1006/jsco.2002.0532) (not read in full)); reduction mod p can only lower rank | Prior art with a standard modification (reduction mod p) |
| C3 | Coincidence of the bounds certifies completeness | Sandwich argument; the verification step of Hubert and Sedoglavic (Remark 10); probability that a random point is unlucky bounded by [Schwartz 1980](https://doi.org/10.1145/322217.322225) (not read in full) | Elementary; excluded as a novelty basis by the amendment |
| C4 | Exact residual identities recover directions missed reaction-wise | Computing 𝔤_ODE directly ([Hubert and Labahn 2013](https://doi.org/10.1007/s10208-013-9165-9), Proposition 5.1); desr ([Tanburn et al. 2025](https://doi.org/10.48550/arXiv.2512.13455)) | Established prior art; TORUS tier 1 recovered all 4 exact gaps |
| C5 | Dependency-aware reuse lowers certification cost across variants | Rank maintenance under low-rank updates ([Frandsen and Frandsen 2009](https://doi.org/10.1016/j.tcs.2009.06.012) (not read in full)); incremental Gaussian elimination | Follows with standard modifications; fails feasibility (below) |
| C6 | Independent certificate checker | A nonsingular r × r minor mod p certifies rank ≥ r over F_p, hence over ℚ; certificates for rank in linear algebra ([Kaltofen et al. 2011](https://doi.org/10.1145/1993886.1993915) (not read in full)); exact lower-bound check is an integer product with K | Standard; adding portable witnesses to tier 2 is engineering |
| C7 | Reaction-wise versus ODE discrepancy as a modelling diagnostic | Representation dependence of the symmetry count is documented by Tanburn et al. (renaming a sum as one constant changes the count from 2 to 3, their Section 4.7); TORUS item 3 reports the discrepancy rate | Empirical result already in TORUS; no new capability |

Related work that does not change the verdict: symbolic ansatz searches for general Lie symmetries in identifiability ([Merkt et al. 2015](https://doi.org/10.1103/physreve.92.012920) (not read in full); [Massonis and Villaverde 2020](https://doi.org/10.3390/sym12030469) (not read in full)), the analytical scaling test of [Castro and de Boer 2020](https://doi.org/10.1371/journal.pcbi.1008248) (not read in full), dimensional analysis as linear algebra ([Meinsma 2019](https://doi.org/10.1137/16m1107127) (not read in full)), and the output-set criterion of [Anguelova et al. 2012](https://doi.org/10.1016/j.mbs.2012.04.005) (not read in full), which TORUS already credits. [Boulier et al. 2009](https://doi.org/10.1007/s11786-008-0062-6) reduce biochemical reaction-system models by scalings, but compute symmetries of the assembled ODE through the ExpandedLiePointSymmetry package and do not use the reaction structure for them. None of the papers examined uses per-reaction rate laws to build a lower bound, so C1 in that exact form has no located precedent, but C1 is a one-line consequence of linearity and carries no novelty by itself.

## Feasibility

### Recorded discrepancies and cost

Every number in this section comes from the frozen item-3 records (`ode_scaling_results.jsonl`, sha256 `32af2c28…`, and `ODE_SCALING_RESULT_v0.1.md`); none was recomputed.

- **Cost.** The whole 626-model pass, exact tier 1 included, took 844 s: median 0.18 s per model, 90th percentile 1.02 s, maximum 156.4 s. On the 13 models too large for tier 1, tier 2 finished in 0.29 to 30.8 s each. Reuse across variants can save at most a fraction of 844 s on the full census, so C5 has nothing to reduce at BioModels scale.
- **Coverage.** 477 of 487 rational models carry a mod-p upper bound. Tier 2 equals dim 𝔤_ODE in all 465 tier-1 models where it applies, and it certified equality in 12 of the 13 tier-1-infeasible models. BIOMD 239 remains unresolved because its rate laws contain π.
- **Discrepancies.** The reaction-wise bound is strict in exactly 4 rational models (BIOMD 320, 321, 463, 863), and tier 1 computed all four exactly; desr matched 320 and 321 and timed out on 463 and 863. BIOMD 217, 293, 426, 608 and 1022 are near-symmetries of the double-precision gate, with 𝔤_T = 𝔤_ODE exactly; they test numerical tolerance, not cancellation. Four positives cannot discriminate between recovery methods, since any method that computes 𝔤_ODE recovers them.

### Assumptions, counterexamples and complexity

The two-sided certificate assumes rational right-hand sides with coefficients that reduce modulo p, and evaluation points where no denominator vanishes. Its upper bound is rigorous whatever points are drawn; only its tightness is probabilistic. Recorded counterexamples to the working assumptions: the reaction-wise bound is not tight in BIOMD 320, 321, 463 and 863; modular evaluation does not apply to BIOMD 239 (π) or to the 9 tier-1 models containing log, exp or a non-integer power of a constant; and the method does not reach the 139 non-rational models at all (non-integer powers of unknowns 96, exp 31, log 8, Abs 2, tanh 2). Checking a witness costs the evaluation of the system at the recorded points plus one r × r determinant mod p; the Hubert–Labahn Hermite multiplier costs Õ(n^(ω+1) d) bit operations by their Section 2.2.

### Falsification criteria and outcomes

| Criterion | Kill condition | Outcome |
|---|---|---|
| F1 prior art | The procedure is explicit in prior work or follows with standard modifications | Met (C2–C6) |
| F2 cost | Reuse cannot save a meaningful share of the intended workload | Met: the full census costs 844 s |
| F3 recovery | Too few discrepancies to show a recovery capability that exact computation lacks | Met: 4 models, all recovered by tier 1 |

## Outlook

### Two coverage observations, not novelty

Both concern TORUS item 3 and would need separate authorisation; neither is proposed here.

1. BIOMD 239 could be bounded by treating π as an indeterminate T. Because π is transcendental, a polynomial identity in π with rational coefficients holds only if it holds in T, so the rank over ℚ at π equals the rank over ℚ(T), and specialising T at random modulo p can only lower it. The result is still a valid upper bound. This is a one-line argument, not a contribution.
2. The 139 non-rational models lie outside Hubert–Labahn, Hubert–Sedoglavic and item 3. Rational exponents can be cleared to integers in the exponent matrix. For exp, log and tanh, weighted homogeneity requires invariant arguments, and a rigorous upper bound would need certified evaluation of a nonsingular minor, for instance by verified floating-point methods ([Rump 2010](https://doi.org/10.1017/s096249291000005x) (not read in full)). This would extend coverage, built from standard tools. Its kill criterion would be failing to settle at least, say, 90% of the 139 models, or finding that their reaction-wise and ODE-level algebras never differ. Either outcome would leave it a coverage note rather than a paper.

### What would reopen NQ1

A model class where exact Hermite-form computation and random-specialisation methods both fail or become unreliable, at a scale where certification cost matters (for example, rule-based network expansions with 10^4 or more species), together with a measured cost or reliability gap against desr and a Hubert–Sedoglavic-style baseline. Nothing in the TORUS records points to such a class.

Coverage: The papers read here came as an automatic summary of their full text, not the text itself, so check an exact remark, theorem or section number against the paper before reusing it. Sedoglavic 2002 could not be opened (its site refused the fetch), and Hubert–Labahn 2013 and Boulier et al. 2009 were read from the authors' and an archive's copies after HAL refused the fetch. Preprints from the last few weeks may be missing; I can search arXiv directly if you need them.
