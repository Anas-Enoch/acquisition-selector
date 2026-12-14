# Symmetry-breaking measurement selection for pathway models (scaling-torus selector)

Status: derived and verified on 2026-10-11 with exact rational arithmetic (sympy) on four pathway motifs. Novelty is unverified; see Prior art.

## Why Lie theory does not improve the statistical G1 selector

Conditioning a Gaussian on X_j and then on X_k gives the same result as conditioning on both in either order: Schur-complement updates commute. The static acquisition problem is therefore a set function with no non-commutative structure, so Baker–Campbell–Hausdorff and other Lie-algebraic tools have nothing to act on.

Its symmetries also leave G1 unchanged:
- orthogonal transformations of the targets (O(p));
- invertible linear changes of the observed panel (GL(q));
- per-feature affine recalibration.

These explain why G1 is invariant. They do not create new value.

## Where Lie theory does act: structural identifiability of pathway dynamics

**Model.** A mass-action network: dx/dt = N diag(k) x^Y, with species x, rate constants k, stoichiometric matrix N and reactant complexes y_r.

**Scaling group.** Consider the one-parameter group x_i ↦ e^{t a_i} x_i, k_r ↦ e^{t b_r} k_r, time ↦ e^{t g}·time. It is a symmetry if and only if:
- **dynamic data:** a_i − g = b_r + y_r·a for every (i, r) with N_ir ≠ 0, with g = 0 when time units are known;
- **steady-state data:** b_r + y_r·a = s_i for every (i, r) with N_ir ≠ 0, with s_i free (each steady-state equation equals 0, so it may rescale).

The solutions form 𝔤, the Lie algebra of the maximal scaling torus. It is abelian, and its weights live in the lattice of the reactant complexes.

**Measurements.** Each measurement is a monomial y = c·x^μ, possibly multiplied by a rate constant k_r in the case of a flux.
- **Known scale c** (absolute quantification, a ratio of comparably calibrated signals, or a tracer flux): the output is invariant only if the functional v_μ(w) = μ·a(w) (+ b_r(w) for a flux) vanishes. This gives one linear functional on 𝔤.
- **Unknown scale c** (relative, untargeted intensity): c absorbs the scaling, so there is no constraint.

## Theorem A — symmetry breaking is a linear matroid; greedy is exactly optimal

After measuring a set S, the residual symmetry algebra is 𝔤_S = {w ∈ 𝔤 : v_μ(w) = 0 for all μ ∈ S}, and

dim 𝔤_S = dim 𝔤 − rank{v_μ : μ ∈ S}.

The rank function is that of the linear matroid represented by the vectors {v_μ} in 𝔤*. Consequences:
1. Greedy, which adds any measurement that raises the rank, attains max_{|S| ≤ B} rank(S) = min(B, rank(all)) for **every** budget B.
2. The minimum number of measurements that breaks all scaling symmetries reachable by the candidate pool is rank(all).
3. Relative intensities contribute nothing. Hence:

**Corollary A′ (structural limit of untargeted metabolomics).** Relative-intensity data cannot break any scaling symmetry, however many metabolites are measured.

For steady-state data, even absolute quantification of every species leaves the joint flux-scale symmetry; one measured flux removes it. Verified on the branch pathway: all four concentrations leave parameter-acting dimension 1, and one flux brings it to 0.

**Proof.**
1. 𝔤_S is the annihilator in 𝔤 of span{v_μ : μ ∈ S}, so its dimension is dim 𝔤 minus the rank of that span.
2. Rank functions of vector configurations are matroid rank functions.
3. In a matroid every maximal independent subset of a set has the same size, and greedy builds an independent set until it is maximal or the budget is reached. □

## Proposition B — the parameter-only objective is not submodular

Let K = {w ∈ 𝔤 : b(w) = 0} be the symmetries that act on states only. Then

dim b(𝔤_S) = dim b(𝔤) − [rank(S) − rank_K(S)],

where rank_K is the rank of the functionals restricted to K. This objective admits synergy, and greedy can stall.

**Exact criterion.** All parameter symmetries are broken if and only if K^⊥ ⊆ span{v_μ : μ ∈ S}.

**Realised example (calibration transfer).**
- Module 1 is X1 → X3; module 2 is 0 → X2 → 0.
- The absolute measurement [X1] alone leaves the parameter symmetry intact, and so does the ratio [X2]/[X1] alone.
- Together they break it. Verified: 1, 1 → 0.

Biologically, a ratio to an absolutely quantified internal reference transfers calibration across modules. This is the structural analogue of the XOR synergy in the statistical setting.

## Verification (`verify_torus.py`)

Greedy matched brute force at every budget for all four motifs:
- Michaelis–Menten (dynamic): dim 𝔤 = 1;
- branch pathway with a bimolecular step (dynamic): dim 𝔤 = 1;
- branch pathway (steady state): dim 𝔤 = 5;
- calibration-transfer network.

The flux and calibration-transfer statements are verified exactly.

## Scope

- Covers scaling (torus) symmetries only. Translation, linear-combination and other non-abelian Lie symmetries need the full generator computation, as in Massonis & Villaverde.
- Structural identifiability is necessary for practical identifiability but not sufficient.
- Requires a mechanistic network with stoichiometry. `biomodels_torus.py` extends it from mass-action to general SBML rate laws (Michaelis–Menten, Hill, rational, transcendental) through homogeneity, i.e. dimensional analysis. It computes the reaction-wise algebra, which is a subalgebra of the ODE's scaling symmetries when contributions cancel across reactions. It does not apply to the static cross-sectional benchmark archive, except through Corollary A′.

## Prior art (quick search; full check needed)

- Massonis & Villaverde (2020), "Finding and breaking Lie symmetries: implications for structural identifiability and observability in biological modelling", *Symmetry*: finding symmetries and breaking them by adding measurements.
- Castro & de Boer (2020), scaling-based identifiability testing (PLoS Comput Biol), and the 2021 follow-up debate on the limits of simple scaling methods.

- Hubert & Labahn, "Scaling invariants and symmetry reduction of dynamical systems", *Foundations of Computational
  Mathematics* (2013). They compute the maximal scaling symmetry of a rational dynamical system as the integer
  lattice kernel of its monomial-exponent matrix (Hermite normal form; their Prop. 5.1). A Python implementation is
  `desr` (github.com/tanbur/desr).
  - Consequence: computing the full ODE-level scaling algebra of a rational system is known. It is not a new
    contribution, and a "TORUS v5 ODE-level completion" for rational models would be an implementation of it.
  - TORUS's reaction-wise algebra is a cheaper subalgebra. It needs no expansion of the full right-hand side and
    also covers non-rational rate laws through homogeneity.
  - Added 2026-10-14; volume and pages still to be verified.

What may be new here, pending a check: the linear-matroid formulation with greedy-exactness, measurement-type awareness (absolute vs relative, ratios, fluxes), Corollary A′, and the non-submodular parameter objective with its exact containment criterion.
- *Resolved 2026-10-14; see the Anguelova update below.* The rank criterion itself is pre-empted. Corollary A′ follows
  directly from Anguelova's gain-parameter treatment. The matroid/greedy structure and Proposition B are not
  pre-empted.

### Prior-art comparison on four questions (2026-10-14)
The four questions:
- **Q1:** does the paper represent the symmetries left after a measurement as linear constraints?
- **Q2:** does it give exact greedy selection for maximum rank?
- **Q3:** does it separate breaking every symmetry from breaking only those that act on parameters?
- **Q4:** does it treat calibration (absolute versus relative data) in its constraints?

| Paper (depth read) | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Joubert, Stigter & Molenaar 2018, *PLoS ONE* (full text: thesis ch. 2, edepot.wur.nl/507603) | Partly: numerical null space of an SVD of the normalised sensitivity matrix, with a 3-decade gap threshold | No: iterative branching search plus random sampling for large models; "evidence (but not a complete mathematical proof)"; no minimum-cardinality claim, no matroid | No: initial conditions are appended to the parameters in a single test | No: sensitivities are normalised; relative versus absolute data are not discussed |
| Massonis & Villaverde 2020, *Symmetry* 12:469 (abstract, introduction, workshop slides) | Symmetries are found by solving linear systems (C·r = 0), but symmetries left after adding a measurement are not formulated | No measurement optimisation; symmetries are broken by reformulation, by fixing parameters, or by "measuring more variables" (a remark only) | Not seen | Not seen; no special treatment of scalings |
| Anguelova, Karlsson & Jirstrand 2012, *Math Biosci* 239:139 (**full text read, all 15 pp., 2026-10-14**) | **Yes.** §4.6, eq. (45): an output set destroys the symmetries iff no nonzero constant combination Σ aᵢ∂ᵢ annihilates every output, tested as a trivial intersection of per-output null spaces Vᵢ. This is the whole-algebra criterion, the same as ker(V_S B) = 0 | **No.** Exhaustive enumeration of subsets by increasing size (singletons, pairs, …), pruning supersets, returning all inclusion-minimal sets. No greedy, budget, cost, complexity or optimality statement | **No.** The target is local identifiability of all parameters and unknown initial conditions (§2, eqs. 4–5). §4.5 only filters symmetries that violate known initial conditions | **Partly.** §5.2: unknown observation gain p·y and unknown offset p + y are output functions with an extra parameter; the offset case fails through an affine symmetry. No general statement and no typed measurement classes |

**Update (2026-10-14, PLoS ONE full text of Joubert et al. 2018, Introduction; verified by fetching the article).**
Joubert et al. describe Anguelova et al. (2012) as:
- "an algorithm tasked with identifying symmetries, i.e. sets of totally correlated parameters";
- in which "the states and parameters that destroy these symmetries are included into minimal output sets";
- with "a symbolic computation to test for structural identifiability" as the final step.

Joubert et al. reproduce Anguelova's minimal output sets for the NF-κB and JAK/STAT models.
- **Consequence.** Symmetry-guided measurement selection, meaning choosing measured states or known parameters
  because they destroy symmetries, predates TORUS. It cannot be claimed.
- **The question the Anguelova PDF must answer.** Does it treat the symmetries as a vector space, recomputing them or
  using rank, or as a list of generators to be hit one by one?
  - **Two-generator example.** g₁ acts on {x₁, x₂, p} and g₂ on {x₁, x₃, q}, each with weight 1. Measuring x₁
    "destroys" each generator individually. But g₁ − g₂ acts on {x₂, p, x₃, q} and not on x₁, so it survives.
  - A rule that hits one generator at a time would wrongly accept {x₁}. The rank formulation (Theorem A) does not.
  - If Anguelova uses the list form, Theorem A's rank criterion is a real technical difference. If it recomputes the
    symmetries after each addition, the difference is only in efficiency and exactness guarantees.

**Update (2026-10-14, Raue, Karlsson, Saccomani, Jirstrand & Timmer 2014, *Bioinformatics* 30:1440; verified by fetching
the article).**
- **EAR (§2.2).** "based on applying the inverse function theorem to the system of algebraic equations"; "provides means
  to efficiently compute the generic rank of the Jacobian matrix"; computed "for a random specialization of the
  unknown parameters". With it, "it is also possible to find minimal sets of outputs giving identifiability" (citing
  Anguelova et al. 2012).
  - Revised expectation [Likely]: Anguelova's selection is rank-based, a vector-space criterion, not a list of
    symmetries hit one at a time. The list-versus-vector-space difference will then probably not survive.
- **Unknown scaling parameters in the observation function** (immunoblotting, §1) are treated as standard. That
  calibration affects identifiability is established. Corollary A′ is a sharp statement of known folklore; only the
  census figures (584/628 and so on) are new.
- **What probably remains distinctive.**
  - In general (EAR), each output contributes a block of rows: the output and its time derivatives. Choosing minimal
    output sets is then combinatorial.
  - Under a torus action, every TORUS candidate is weighted-homogeneous and contributes exactly one linear functional on
    𝔤. Selection is therefore a linear matroid, and greedy is exact at every budget in polynomial time.
  - Further distinct elements: the typed calibration functionals (absolute, relative, ratio, flux, known input),
    Proposition B, and the BioModels census.
  - All of this still has to be checked against the Anguelova PDF.

**Update (2026-10-14, Anguelova, Karlsson & Jirstrand 2012 full text, supplied by the user; all 15 pages read).**
- **Pipeline (§4.1, §4.8).**
  1. A connectivity step: a Boolean minimal-DNF over the output graph (§4.2).
  2. Translation, scaling and affine symmetries of the ODE, computed as null spaces with random integer
     specialisation (§4.3, after Ürgüplü [18]). Rational right-hand sides only.
  3. Keep the symmetries that leave the chosen outputs invariant (§4.4) and respect known initial conditions (§4.5).
  4. Destroy the rest by adding outputs (§4.6).
  5. A Sedoglavic-type local identifiability test, adding outputs until the system is identifiable. This catches
     non-affine symmetries (§4.7).
- **§4.6 is Theorem A's criterion.** Quote: "no linear combination of the basis vectors of infinitesimal generators
  of the symmetries is allowed to be an infinitesimal generator of a symmetry for all the outputs".
  - For each output i, Vᵢ = the constant-vector null space of (∂₁yᵢ, …, ∂ᵣyᵢ). They search for "combinations of
    {V₁,…,V_q} with empty intersections" (meaning trivial intersections).
  - For scaling generators and a weighted-homogeneous output, Vᵢ is the hyperplane annihilated by that output's weight
    functional. Hence ∩_{i∈S} Vᵢ = ker(V_S B), and a trivial intersection ⟺ rank(V_S B) = dim 𝔤 [Certain].
  - **The two-generator example above is handled correctly by Anguelova.** V_{x₁} = span(1, −1) ≠ 0, so {x₁} is not
    accepted. The list-versus-vector-space difference does not survive. The necessary-but-not-sufficient remark
    applies only to Shi & Chatzis's later per-group wording (2022), not to the 2012 method.
- **Search (§4.6).** "we explore all combinations of Vᵢ's starting from single ones, then pairs and so on". Supersets
  of sets already found are excluded "so as to avoid a combinatorial explosion".
  - There is no greedy, no budget or partial elimination, no costs, and no complexity or optimality result.
  - Runtimes: NF-κB about 18 h with parameterised initial conditions and 1 h 15 min without (§5.3); JAK-STAT 1 h 36
    min (§5.4). Most of the time is the final identifiability test.
- **Target (§2).** Local structural identifiability of θ and x(t₀) together. No parameter-only objective appears, so
  Proposition B and its containment criterion are not pre-empted [Certain for this paper].
- **Calibration (§5.2, FitzHugh–Nagumo).** With output p·y(t) (unknown gain) the system is identifiable. With
  p + y(t) (unknown offset) no output set exists, because of the affine symmetry ∂/∂y + ∂/∂l + b∂/∂a + ∂/∂d − ∂/∂p (y shifts by 1, offset p by −1).
  - Corollary A′ follows directly in their framework: a gain that enters only the output has its own scaling, which
    absorbs any weight on the measured state.
- **NF-κB consistency check (by hand; four sets only).** Their scaling generators (eq. 34) give the weight functionals
  x₄ → (1,1,0), x₅ → (0,0,1), x₁₀ → (0,1,0), θ₂ → (1,1,0), θ₁₉ → (0,−1,0) and θ₂₇ → (−1,0,0).
  - The sets {x₄,x₅,x₆,x₁₀,x₁₂}, {θ₂,x₅,x₆,x₁₀,x₁₂}, {θ₂₇,x₅,x₆,x₁₀,x₁₂} and {θ₁₉,x₄,x₅,x₆,x₁₂} from eq. (46)
    each contain x₆ and x₁₂ (connectivity) plus exactly three elements of rank 3.
  - This is what the matroid structure predicts: every inclusion-minimal destroying set is a basis of size dim 𝔤 = 3.
    Anguelova does not state this.
- **Conclusion.**
  - **Pre-empted:** the whole-algebra symmetry-destroying criterion, symmetry-based minimal output sets, and calibration
    through unknown gain or offset parameters.
  - **Not pre-empted:**
    - (a) in the scaling case with weighted-homogeneous candidates (at most one scalar constraint each), the
      destroying sets form a linear matroid. Inclusion-minimal sets that eliminate the whole detected algebra then
      have dim 𝔤 elements (not Anguelova's full-identifiability sets, which add connectivity and other elements),
      greedy is exact at every cardinality budget, and no subset
      enumeration is needed;
    - (b) Proposition B (the parameter-only objective);
    - (c) reaction-wise derivation from SBML rate laws, including non-rational ones;
    - (d) the typed calibration census and the BioModels-scale validation against SI.jl.
  - **Their method is more complete for full identifiability.** The connectivity step and the final identifiability
    test catch non-scaling obstructions, which TORUS misses (BM2-B: 41/58 with absolute data). TORUS is the cheaper,
    scaling-only stage.

**Update (2026-10-14, two PDFs supplied by the user, read directly).**
- **Shi & Chatzis, "Lie symmetries of nonlinear systems with unknown inputs"** (preprint, July 2022; submitted to
  *Mech. Syst. Signal Process.*).
  - p. 3: "Ürgüplü [16] and Anguelova [17] established a framework for robust computation of translation, scaling,
    affine and quadratic types of Lie symmetries. The computed Lie symmetries were further employed in [17] for
    determining minimal sets of outputs." [17] is Anguelova, Karlsson & Jirstrand 2012 (confirmed in the reference
    list).
  - **Consequence: higher overlap.** Measurement selection using scaling symmetries predates TORUS.
  - **New prior art to cite: Ürgüplü (2010), PhD thesis, Univ. Lille 1**, on scaling symmetries of biochemical reaction
    networks. Its kernel-from-stacked-random-realizations method (Shi & Chatzis §4) is the same idea as TORUS's numeric
    Lie-algebra check.
  - **Sensor placement (§5.2.1, eq. 48; §5.2.4).** They destroy each one-parameter group separately and state that the
    system can be rendered observable once all groups are destroyed.
    - Destroying each basis group is necessary but not sufficient for destroying the whole symmetry algebra; see the
      two-generator example above. In the PK example (§6.4) both groups act on x3, so eq. 48 holds for {x3} alone, yet
      only pairs are listed as sufficient. That is consistent with the rank criterion, which the paper does not state.
    - TORUS's Theorem A is the exact criterion for scaling algebras.
- **Browning, Taşcă, Falcó & Baker 2024, *Proc. R. Soc. A* 480:20230911:** differential algebra for linear
  reaction–advection–diffusion PDEs.
  - **Homogeneity extends to these PDEs.** With space and time units known, diffusion and advection coefficients have
    weight 0, and the species weights are unchanged. This is consistent with their Corollary 2.2: spatial terms cannot
    shrink the identifiable set.
  - **Chemotaxis example (§2e(i)), model as printed:** ρ_t = D_ρ ρ_xx + χ(ρ c_x)_x; c_t = D_c c_xx + kρ − αc; c(x, 0) = 0;
    ρ observed.
    - Homogeneity gives the scaling (c, k, χ) → (λc, λk, χ/λ), so **kχ** is the identifiable product and α is
      identifiable. The paper reports {D_ρ, D_c, k, αχ}.
    - `prior_art/chemotaxis_check.py` (method of lines, BDF, rtol 1e-10):
      - χ×2 with k×½: ρ unchanged to 5e-12, and c halves (as in their Fig. 3);
      - χ×2 with α×½: ρ changes by 6e-3.
    - So with the printed model the invariant product is kχ. Their result line probably swaps α and k [Likely].
  - Not needed for the TORUS paper. A possible later illustration that the homogeneity check carries over to spatial
    models.

**Bates, Hauenstein & Meshkat 2019, *PLoS ONE* 14:e0226299** (fetched; citation only).
- Numerical algebraic geometry: identifiability degree, identifiable functions, and which parameters must be known.
- No measurement-selection algorithm, no scaling symmetries, no relative data.
- It mentions "identifiable scaling reparametrizations … for a certain class of linear compartment models" (its
  ref. 23, probably Meshkat & Sullivant 2014, *J. Symb. Comput.*; not verified). Check that paper before claiming that
  invariant-monomial reparametrizations are new.

**Thompson et al. 2025, "A new method for a priori practical identifiability"** (ν-identifiability; identifiability
with only finitely many output derivatives).
- Reported by the outside reviewer; **not read here**.
- Its logical relevance holds regardless. An exact symmetry preserves the whole trajectory, so a TORUS certificate
  stays valid when fewer derivatives are available. The absence of a scaling symmetry says nothing about
  ν-identifiability.
- Cite it only in the limitations.

**Attribution wording for related work (draft, revised 2026-10-14 after reading Anguelova et al. 2012 in full;
supersedes the earlier draft).** Cite the original sources in chronological order, each for its own contribution.
> Scaling symmetries of rational dynamical systems can be computed by linear algebra (Ürgüplü 2010; Hubert & Labahn
> 2013).
>
> Anguelova et al. (2012) used translation, scaling and affine symmetries to select minimal output sets. An output
> set destroys the symmetries when no nonzero linear combination of the generators leaves every output invariant;
> they test this as a trivial intersection of per-output null spaces and enumerate subsets by increasing size. In the
> same framework, unknown observation gains and offsets enter as output functions with extra parameters.
>
> Shi & Chatzis (2022) break unobservability by adding sensors or constraining parameters.
>
> TORUS specialises the symmetry-destroying step to reaction-wise scaling symmetries derived from SBML rate laws.
> - Every candidate measurement (absolute, relative, ratio, flux or known input) is weighted-homogeneous. It
>   therefore imposes at most one linear constraint (relative data impose none), and Anguelova et al.'s condition
>   becomes rank(V_S B) = dim 𝔤.
> - In this case the destroying sets form a linear matroid. Greedy selection attains the maximum rank at every
>   cardinality budget, so no subset enumeration is needed. Every inclusion-minimal set that eliminates the whole
>   detected algebra has exactly dim 𝔤 elements; such a set exists only if the candidate constraints span 𝔤*.
>   This size statement does not extend to output sets for full identifiability, which may need further
>   measurements.
> - These guarantees concern the scaling algebra only. They do not cover the parameter-only objective, which is not
>   submodular (Proposition B), nor full structural identifiability, for which Anguelova et al.'s final
>   identifiability test remains necessary, nor candidates that impose several constraints at once.
- Optional, only if measurement costs are used in the paper: with arbitrary positive costs, greedy in order of
  increasing cost gives a minimum-cost destroying set (the matroid greedy theorem; Edmonds 1971). This is standard. It
  has not been checked in code here.
- Do not present "breaking each generator separately is necessary but not sufficient" as a contrast with Anguelova;
  her criterion is already the whole-algebra one.
- **On Shi & Chatzis.** Describe their per-group condition (eq. 48) neutrally, as necessary but not sufficient.
  - Their text does state sufficiency in hedged form. §5.2.1: "Optimally, if all the groups of Lie symmetries … can
    be destroyed, i.e. Eq. (48) is true for all i …, the unobservable system can become fully observable". §5.2.4:
    "as long as all the groups of Lie symmetries … can be destroyed, the unobservable system can be rendered fully
    observable".
  - Keep the quotes on file in case a reviewer asks. Do not characterise the paper beyond what it states.

**Status (revised 2026-10-14, Anguelova full text read).**
- The Anguelova overlap is resolved: the whole-algebra symmetry-destroying criterion (Theorem A's rank condition) is
  theirs, from 2012. TORUS must not claim it.
- What remains: (a) the matroid structure and its consequences in the scaling case; (b) Proposition B; (c) SBML
  reaction-wise derivation, including non-rational rate laws; (d) the census and the SI.jl validation.
  (a) is a proposition, not a deep theorem. The paper's weight now rests on (b)–(d).
- **Positioning decision (2026-10-14; outside reviewer and this audit agree).** TORUS becomes a computational-methods
  and large-scale benchmarking paper.
  - **Contributions:** (1) the SBML reaction-wise scaling construction; (2) exact restricted greedy selection, with
    Proposition B on the parameter objective; (3) the 628-model census, with BM2-A and BM2-B as validation.
  - **Demotions:** Theorem A's rank identity is a proposition, credited to Anguelova et al. 2012 for the criterion.
  - **Conditions attached:**
    - **Report H1 and H2 together.** "Zero contradictions" (H1, sufficiency) must always appear next to completeness:
      absolute data 41/58 (70.7%) in stratum A; 37/42 runs completed; BIOMD863 inconclusive. Alone, it reads as full
      agreement.
    - **Proposition B is also elementary**: linear algebra plus one counterexample. Non-submodular sensor-selection
      objectives are known in control (e.g. Summers, Cortesi & Lygeros 2016 [Likely; not re-checked]). What is
      specific is the parameter-versus-state containment criterion K^⊥ ⊆ span, not non-submodularity as such.
    - **No TORUS manuscript draft exists** in the project or workspace (only Paper IV versions). "Revise the abstract
      and introduction" means writing them.
  - **Prior-art check on the new centre: Ürgüplü 2010 thesis** (public full text: pepite-depot.univ-lille.fr, NNT
    2010LIL10013; read through a fetch summary, which may cover only part of the thesis; [Likely]).
    - Reactions are entered (NewReaction) and converted to ODEs (ReactionSystem2ODEs) before the scalings are
      computed on the whole polynomial ODE system.
    - Polynomial systems only; symbolic Hill exponents are not supported.
    - No SBML, no identifiability or output selection, no database-scale application.
    - So the reaction-wise, homogeneity-based, non-rational, SBML-scale construction is not pre-empted there.
  - **Residual risk [Guessing]:** a referee may call reaction-wise homogeneity "dimensional analysis on SBML units".
    The paper should state how the reaction-wise algebra differs from unit scaling: species-specific weights versus
    one concentration unit. It should also report, from the census, how often dim 𝔤 exceeds what unit scaling alone
    gives. Not yet checked.
- **Remaining claim (now checked against Anguelova).** For a torus (diagonal scaling) action, every candidate TORUS
  measurement (concentration, ratio, flux, known input) is weighted-homogeneous, so it contributes exactly one linear
  functional on 𝔤. Selection is therefore a linear matroid, and greedy is exact at every budget.
  - For non-homogeneous outputs (for example a pool x_i + x_j, which imposes w_i = w_j = 0), or for general Lie
    algebras where the outputs and their Lie derivatives give blocks of constraints, this structure is lost.
  - This explains why general minimal-output-set methods are combinatorial while TORUS selection is polynomial.
  - Present it as a proposition, not a deep theorem; the matroid step itself is standard.
- **Other prior art to cite.**
  - Yates, Evans & Chappell 2009 (*Automatica*): symmetries and identifiability.
  - Structural-observability sensor placement via matching and matroids in control theory (Liu, Slotine & Barabási
    2013, *PNAS*; Pequito, Kar & Aguiar 2016, *IEEE TAC*). That object is different (structured linear systems), but
    reviewers will ask about it.

## BioModels test (TORUS-BM1, 2026-10-11/12; exploratory, not preregistered)

Code `biomodels_torus.py` v4.2 (SHA-256 8032cd1b…); spec and amendment log in `TORUS_SPEC.md`; full write-up in
`TORUS_BM1_RESULTS.md` (project copy: `claude/torus_bm1_results.md`). SBML comes from the sys-bio/temp-biomodels
mirror of curated BioModels. Of BIOMD 1–100, 72 were analysed; of all 1021 mirror models, 605.

**EBI replication.** The user reran 1–100 with v4.1 on EBI files, which differ byte-wise from the mirror in all 100.
Results were identical in 99/100 models. The exception (BIOMD42) exposed a rank-tolerance bug in which the
parameter floor and selection depended on round-off. v4.2 fixes it and leaves 𝔤 unchanged everywhere; 54 of 605
models change. With v4.2 the user's EBI run is identical to the mirror run in 100/100 models (BIOMD 1–100); the models that changed between versions were exactly the three predicted (42, 63, 91). BIOMD 101+ has been run on the mirror only.

**Validity (v4.1 checks; they carry over because 𝔤 is unchanged).**
- BIOMD 1–100: the numeric Lie algebra equals the symbolic one in 72/72 models in both regimes; the trajectory
  identity holds in 71/71; the parse check passes.
- One negative control is weak: BIOMD72.
- All 605 models: 7 have additional exact ODE-level symmetries from cancellation across reactions, so counts
  there are lower bounds. 3 sensitive models exceed the 1e-5 trajectory threshold. 7 trajectory checks are vacuous.

**Findings (v4.2; 1–100, then all 605).**
- **Corollary A′.** Relative-only time courses leave a parameter-acting scaling symmetry in 71/72 and 562/605.
- **Time-course data.** A median of 1 (1–100) or 2 (all) absolute concentrations breaks every symmetry that
  concentrations can break. Fluxes add nothing (0/605, as the theory predicts).
  - A parameter symmetry survives all concentrations and fluxes in 37/72 and 267/605.
  - About half of these involve boundary inputs. Post hoc, absolute quantification of the inputs resolves 17/37 and 92/267.
- **Steady-state data.** All concentrations still leave a parameter symmetry in 72/72 and 590/605. Fluxes reduce it
  in 72/72 and 582/605. Everything measured still leaves one in 37/72 and 267/605.
- **Proposition B.**
  - Synergy pairs exist: 20/62 and 102/495 steady-state models.
  - Myopic parameter-greedy stalls: 22/71 and 120/584.
  - Greedy misses the brute-force minimum in only 3 steady-state cases, each by one measurement, and in no dynamic case.
- **Theorem A.** Greedy equals brute force in every check.
- **Predictions.** One recorded prediction was wrong: under 30% of models keeping a symmetry after all
  concentrations. The observed share was 51%.

**Additional prior art found:** Anguelova et al. 2012 and Joubert, Stigter & Molenaar 2018 (minimal output sets for
identifiability; no matroid or optimality guarantee), and Merkt, Timmer & Kaschek 2015 (higher-order Lie symmetries).

## TORUS-BM2-A (2026-10-12; exploratory)

**Full EBI run (v4.2).** 697 models; identical substantive results in 372/372 models analysed on both sources.

**Adjudication of the 12 numeric-dimension exceptions in 60-digit arithmetic** (`bm2/BM2A_REPORT.md`):
- **4 certified exact ODE-level symmetries** missed by the reaction-wise algebra (BIOMD 320, 321, 463, 863). The
  mechanism is cancellation across reactions; examples are dose × bioavailability, and a clearance fraction that
  drops out of the ODE.
- **5 near-symmetries** (217, 293, 426, 608 steady state, 1022), violated at 1e-20 to 1e-8 relative.
- **2 numerical artifacts of the check** (246, 385); 𝔤 is certified exact in both.
- **1 unresolved** (1042).

**Two corrections to the framing:**
1. 𝔤_rxn is sound: no false symmetry was found. It is complete only up to cross-reaction cancellation; the
   summed-term algebra 𝔤_sum closes the gap in the 4 certified cases.
2. Double-precision finite tests cannot separate exact symmetries from near-symmetries. Exactness claims need
   high-precision or exact verification.

## TORUS-BM2-B (independent identifiability check; 2026-10-13)

The specification was frozen before any run (`bm2/BM2B_SPEC.md`, amendments 1–3). Closed 2026-10-14.

**StructuralIdentifiability.jl (v0.5.34, user's Mac).** 37 of 42 runs completed, on 19 models.
- **Soundness gate passed.** SI.jl classified all 212 TORUS-predicted model-parameter instances and all 75 initial
  conditions as non-identifiable, with 0 contradictions.
- **Completeness.** TORUS predicts 212 of SI.jl's 234 non-identifiable model-parameter instances (90.6%). Of the 22 misses:
  - 4 are the BM2-A-certified exact symmetries outside the reaction-wise algebra (BIOMD321);
  - 18 are non-scaling (Km's, v0, and F_G in BIOMD321, all with absolute data).
- **H3 (BIOMD321).** All four pre-stated expectations were met. BIOMD863 is inconclusive: SI.jl gave no verdict globally (900 s and 10800 s) or locally (3600 s, amendment 3b); its symmetry rests on the BM2-A exact certificate alone.
- **Negative direction.** In 8 runs both methods find no parameter non-identifiability.
- **Scope of SI.jl's verdicts.** "Non-identifiable" comes from SI.jl's single-experiment local test. Its global
  step warned in 10 runs that its results hold for multi-experiment identifiability only. That affects only
  `globally` versus `locally`, which no criterion uses.
- **Stratum A, the census of small rational models.** Completeness is 167/167 (100%) with relative data and 41/58
  (70.7%) with absolute data. These figures describe this cohort only.

**StrikePy.** Too slow: 1 of 12 runs completed.

**EBI source audit.** 1005/1005 parseable overlapping models are semantically identical to the mirror copies in every
analysed field, so the earlier mirror results stand for the EBI content. 112 EBI files lack a provenance record.

## Extensions proposed and parked (2026-10-14)
Proposed by another assistant; assessed here against prior art and against TORUS's own structure. None is a new
result as stated.

| Proposal | Status |
|---|---|
| Observational equivalence classes [z]_e; measurement as partition refinement | The standard definition of structural identifiability and indistinguishability (Bellman & Åström 1970; Walter & Lecourtier). An organising frame, not a theorem. |
| Two-point minimax bound when P_z = P_{z'} | Le Cam's two-point method (Tsybakov 2009, ch. 2). Usable as a one-paragraph remark in the paper: the obstruction does not shrink with sample size. |
| Symmetry directions lie in the Fisher-information null space | Rothenberg (1971); the profile-likelihood and sloppiness literature (Raue 2009). A remark, not a result. |
| ODE-level diagonal scaling completion | Solved for rational systems by Hubert & Labahn (2013). |
| "Intervention-aware TORUS" (joint experiments, g_joint = ∩ g_e) | See below. |
| Topology of equivalence classes; bifurcation geometry | No tractable route. Parked. |

**Why interventions add no new mathematics within TORUS.**
- TORUS's algebra comes from the functional form of the rate laws. An experiment that changes only unknown values
  (unknown dose, unknown initial conditions, unknown perturbation level) has the same 𝔤_e, so intersecting adds
  nothing.
- An intervention helps only by making a quantity known. Examples are a known dose, a known initial condition, a known
  infusion rate (which forces w(x_i) = 0, the same functional as an absolute measurement of x_i), a known enzyme
  amount, or a spike-in.
- Each known quantity contributes one linear functional w(q) = 0 in the same dual space as the measurement
  functionals. Theorem A therefore applies unchanged to the enlarged candidate pool, and greedy stays exact.
- Only an intervention that fixes several quantities at once contributes a block. Choosing k blocks to maximise rank
  generalises maximum coverage: it is NP-hard, and greedy gives the (1 − 1/e) guarantee (Nemhauser, Wolsey &
  Fisher 1978). This is a known result.
- BM1 already contains the main intervention result: absolute quantification of boundary inputs resolves 17/37
  (BIOMD 1–100) and 92/267 (all mirror models) of the parameter symmetries that concentrations cannot break.
