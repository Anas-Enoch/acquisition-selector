# Population and aggregate audit of the proposed method enhancements, v0.1

Date: 11 November 2026. Status: post hoc mathematical and engineering review.

This audit evaluates the supplied `METHOD_ENHANCEMENT_FROM_REFERENCE_LIBRARY_v0.1.md` without changing it. It rebuilds deterministic population covariance matrices and reads saved aggregate tables. It does not sample new data, rerun either frozen study, open any NHANES participant file, change a protocol, or amend the manuscript. The frozen G1-R joint criterion remains unmet: H1 supported, H2 not established.

## 1. Disposition

The floor produces persistent population decision bias in identifiable members of the frozen Gaussian family. This is supported by direct population calculation, not merely by the apparent flattening of two saved grid means. However, the observed n = 3,280 regret has not reached its calculated limit, and neither all G1-R recovery nor the D1 recovery is attributable to the floor.

The first-order index is a local diagnostic. A full-vector extension detects 26 of 27 NOVA-D population reorderings but adds nine false positives and selects the exact population winner in 60 of 72 conditions. This does not reproduce the entire ordering table. The previously reported 95.1% random-pair result is a different endpoint and was not rerun in this audit.

The benchmark sensitivity arithmetic and Bonferroni calculations reproduce. Their inferential limits must accompany them. They do not supply an assay-relevance justification or account for all model-fitting variability.

## 2. Shrinkage floor and population limits

Fix one population covariance, dimensions, candidate set, target weighting, ridge and tie rule. If the sample covariance and its standardised form converge, the population observed block is nonsingular, denominator clipping is locally inactive, and the limiting score has a unique maximiser, then the selected action converges to that maximiser. With finitely many candidates and finite population losses, expected regret converges to its population regret as well.

For frozen G1, alpha_n tends to 0.05. The limiting score retains the frozen epsilon = 10^-6 ridge and sample standardisation's population limit. A population winner different from the Gaussian optimum yields nonzero limiting regret. Alpha_n tending to zero alone is not a general proof of consistency for the zero-ridge Gaussian objective: the fixed epsilon ridge remains. In these 360 constructed conditions, the alpha = 0, epsilon = 10^-6 population pick and the genuinely unregularised pick both equal the Gaussian optimum. Equal target marginal variances make the standardised target objective equivalent to the declared gain here.

The following table holds each condition's own population structure fixed while calculating its limiting score. Regrets are fractions of no-acquisition Bayes risk. Values are multiplied by 1,000 for display.

| Structure group labelled by n_train | Floor-limit wrong picks / 72 | Floor-limit mean regret x 1,000 | Saved A0 mean regret x 1,000 | Limit / saved mean |
|---|---:|---:|---:|---:|
| 102 | 17 | 0.946166 | 9.160565 | 10.3% |
| 410 | 14 | 0.719786 | 3.760990 | 19.1% |
| 820 | 17 | 0.951202 | 2.440088 | 39.0% |
| 1,640 | 16 | 0.847222 | 1.461347 | 58.0% |
| 3,280 | 19 | 1.098202 | 1.451422 | 75.7% |

All floor-score maximisers have a positive numerical top-two score gap. The 19 wrong picks in the last group occur in 2% or 5% gap conditions. The saved nine-condition 'stuck' subset and its 46.7% share reproduce, but that thresholded subset is not the set of all population-inconsistent conditions.

Crucially, `g1r_run.py` seeds each population structure using `cond_string(c)`, which includes n_train. The n = 1,640 and n = 3,280 means average different covariance structures. Their similarity is not a sample-size convergence trajectory for a common population. The calculated limits themselves differ, 0.000847222 versus 0.001098202. At n = 3,280, saved mean regret exceeds the calculated limit by 0.000353220. The 75.7% ratio is descriptive; it is not an additive causal allocation of finite-sample regret. Sampling can improve or worsen decisions relative to a distorted population pick.

The matched floor-removal arm A3 isolates the change to alpha_n while retaining the frozen ridge and other score operations. Its saved mean regret equals A0's at n <= 820, where the floor is inactive. At n = 1,640 and 3,280, A0 minus A3 mean regret is respectively 0.000213491 and 0.000591339. A0 minus A2 is 0.000556862 and 0.000865916. The ratios 38.3% and 68.3% describe arm contrasts, not a general decomposition of A2's effect.

At D1, n = 410 and alpha = 60/470 = 0.127659574 > 0.05. A0 and A3 are identical there. D1's finite-sample improvement from A2 therefore cannot be the cost of the floor. The floor can nevertheless distort this same fixed population's asymptotic ordering if n is subsequently taken to infinity. These are different statements.

Suggested manuscript wording: **The nonvanishing shrinkage floor induces persistent population decision bias in some near-tie structures. At the largest training size, its calculated limiting mean regret was 0.001098, compared with saved mean regret of 0.001451. Removing the floor reduced finite-sample mean regret to 0.000860, while fully unregularised scoring reached 0.000585. These post hoc comparisons do not attribute the gains at smaller training sizes, where the floor was inactive, to the floor.**

## 3. First-order index, including the frozen ridge

Use the standardised population covariance S, with mu = tr(S)/d = 1. Write epsilon = 10^-6, A = S_OO, E = S_OP and B = S_TO. For the matched conditioning representation,

    lambda(alpha) = (alpha*mu + epsilon)/(1-alpha)
    h(alpha)      = alpha*mu/(1-alpha)
    C(lambda)    = S_TP - B (A + lambda I)^(-1) E
    v_j(lambda)  = S_PP,jj - E_j' (A + lambda I)^(-1) E_j
    s_j(alpha)   = (1-alpha) ||C_j(lambda(alpha))||^2 / [v_j(lambda(alpha)) + h(alpha)].

At alpha = 0, evaluate C and v at lambda = epsilon. Define

    g = B (A + epsilon I)^(-2) E
    q_j = ||(A + epsilon I)^(-1) E_j||^2.

Then, wherever the numerator is nonzero and the clip is inactive,

    L_j = d log(s_j)/d alpha |_(alpha=0)
        = -1 + 2(mu+epsilon) <C_j,g_j>/||C_j||^2
             - [(mu+epsilon) q_j + mu]/v_j.

The submitted formula is the epsilon = 0 special case. Including epsilon also requires evaluating the base score at the same ridge. The corrected formula agrees with central numerical derivatives across all 72 NOVA-D structures, with maximum relative-to-vector-scale discrepancy 2.46 x 10^-8 at step 10^-7. Independent direct joint-shrinkage scoring agrees with the existing frozen population mirror to the precision recorded in the JSON.

For a global prediction, this audit explicitly extends the proposed pairwise rule to

    predicted_pick(alpha) = lowest-index argmax_j [log(s_j(0)) + alpha L_j].

This is a first-order extrapolation, not a new selector proposal. It is assessed at both actual outer-fold training sizes for every NOVA-D condition. The full-vector prediction, not just the original top-two pair, must be compared with the global population argmax.

| Overall n | Conditions | Actual argmax changes | True positive / false positive / false negative / true negative | Exact winner reproduced |
|---|---:|---:|---|---:|
| 128 | 24 | 11 | 10 / 5 / 1 / 8 | 16/24 |
| 512 | 24 | 9 | 9 / 4 / 0 / 11 | 20/24 |
| 1,024 | 24 | 7 | 7 / 0 / 0 / 17 | 24/24 |
| All | 72 | 27 | 26 / 9 / 1 / 36 | 60/72 |

These summaries are identical at the two training sizes. The predictor misses condition 54 and falsely predicts changes at 0, 1, 3, 29, 47, 50, 59, 65 and 68. It predicts 35 changes in total. For the original Gaussian top-two pair alone, its sign prediction agrees in 69/72 cases. Successful pairwise sign prediction is not successful global winner prediction. Retaining epsilon changes no predicted winners in this table, although it is necessary for a correct derivative of the frozen implementation.

The exact operative-alpha winners reproduce the saved 27/72 result at both fold sizes. The approximation is most accurate at the smallest operative shrinkage and degrades at larger shrinkage. It belongs in an appendix as an explanation with measured errors, not as a claim to predict all 27 changes exactly.

## 4. Benchmark-fraction sensitivity

Using the saved estimates and standard errors, the original E1 lower limit is 0.165128326505 and the development estimate is 0.157707945082. Holding the latter fixed, the original classification is exceeded for fractions **strictly below** 1.047051411510. At equality, the lower limit equals the benchmark and the strict exceedance condition is not met.

An additional calculation propagating both reported standard errors under an independent-cycle normal/delta approximation, using a t(15) multiplier, gives a strict cutoff of 0.969415204704. The ratio estimate is 1.181953334454, delta standard error 0.113278410374, and approximate t interval [0.940506118141, 1.423400550768]. This is a post hoc sensitivity analysis, not the pre-declared test or an exact ratio interval. The assertion that the propagated calculation is necessarily conservative is not established. Independence across cycles does not resolve uncertainty omitted by either cycle's standard error.

The frozen result remains 'exceeded a pre-declared benchmark of 11.83%'. The robustness calculation does not provide a scientific relevance rationale for 75%, establish retention of three quarters with both cycles' uncertainty, or justify a new superiority or improvement test.

## 5. Simultaneous upper bound from saved E3 contrasts

For each of the 40 fixed-choice-versus-alternative contrasts, let d_hat estimate alternative loss minus fixed-choice loss and s its reported design standard error. Applying the nominal one-sided lower limit d_hat - t_(1-0.05/m,15)*s, the upper bound on the fixed choice's loss excess over the best of the nine specified candidates is

    max(0, max_alternatives [t_(1-0.05/m,15)*s - d_hat]).

| Block | Separate block family, m = 8, percentage points | Joint family, m = 40, percentage points |
|---|---:|---:|
| 1 | 0.0000 | 0.0000 |
| 2 | 2.1327 | 4.2665 |
| 3 | 0.0000 | 1.5105 |
| 4 | 1.5884 | 4.2120 |
| 5 | 0.0000 | 0.0000 |

Thus the arithmetic of the proposed 4.3-point maximum reproduces. Bonferroni does not require independent contrasts. It does require valid marginal limits. Here these are nominal survey-design Taylor/t limits conditional on the fitted prediction procedure, not a finite-sample simultaneous guarantee over new training samples, arbitrary assays, or Bayes-optimal acquisition values. A clipped zero bound is a confidence-set statement under those assumptions, not certainty that true regret is zero. The candidate list and block-specific base-loss denominator must remain explicit. No Shapiro theorem removes these limitations merely by analogy with an optimality-gap estimator. E3 remains pre-declared descriptive; this additional inference is post hoc.

Suggested manuscript wording: **In a post hoc calculation conditional on the fitted predictions, nominal one-sided Bonferroni limits over the 40 specified contrasts bounded loss excess of each fixed choice over the best evaluated alternative by 0, 4.27, 1.51, 4.21 and 0 percentage points of its block's base loss. These bounds do not include full model-fitting variability.**

## 6. Two-hypothesis bound

The supplied inequality yields its stated exponential constant exp(-1/2)/(4 sqrt(2)) = 0.107220486 when Gamma = (2 n kappa)^(-1/2). Its Pinsker branch yields the stronger constant 1/(4 sqrt(2)) = 0.176776695 at the same choice. The smaller constant is valid under the stated conditions, but not the strongest consequence of that inequality.

Both require an admissible opposite-optimum pair at that separation, wrong-action regret at least Gamma under both populations, and per-row KL no greater than kappa Gamma^2, with a common declared normalisation. These are obligations, not verified properties of every saved NOVA-D condition. The conclusion is minimax over that pair/class; it need not lie below every named arm's pointwise regret at either population. In particular, the proposed test against every saved arm at a single structure is not a valid check of a minimax theorem. The attribution of the separate 0.170 constant to a specific treatment-rule source remains unverified here and should not enter the bibliography as a fact from memory.

The local copy of Tsybakov was checked at Theorem 2.2, printed page 90, PDF page 101. This is a classical testing-to-decision lower-bound argument, not a new theorem or a pointwise explanation of every frozen result.

## 7. Compositional scope

The proposed statement that closure is unavailable on a partial panel is incorrect. For any observed positive subvector, dividing by its own sum defines a closed subcomposition. The cited book explicitly defines subcomposition that way and permits closing observed parts. An unobserved full-panel total is a different object and generally cannot be recovered from the partial panel alone.

Consequently, 'absolute concentrations only' does not follow. A valid scope statement is that the evaluated reconstruction loss and acquisition values depend on the supplied measurement representation; transfer to whole-composition proportions or a log-ratio target requires specifying that estimand and loss. Ratios between observed parts can remain well defined without knowing the missing total. Positivity/zero handling and compatibility across changing panels need explicit treatment for a compositional application.

The local copy of Pawlowsky-Glahn, Egozcue and Tolosana-Delgado was checked at Definitions 2.3 and 2.5 and the following paragraph, printed pages 9-11, PDF pages 24-26.

## 8. Reproduction, provenance and boundary

Deliverables in the project root:

- `method_enhancement_population_audit_v0.1.py`, the population and aggregate checker.
- `METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json`, all 144 NOVA-D fold-size rows, 360 G1-R population rows, summaries and 22 input SHA-256 identities.
- This review.
- `SHA256SUMS_METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.txt`, the three-file manifest.

Reproduction into a **new** output path:

```sh
python3 -I -B method_enhancement_population_audit_v0.1.py --project . --out fresh_population_audit.json
```

The checker verifies the imported G1-R and NOVA-D code hashes against their frozen records, verifies the frozen G1-R bound self-test identity, checks all S2 mean-regret and pick-frequency entries against `g1r_result.json`, reproduces the saved exact operative NOVA-D winners, checks the derivative numerically and verifies all 22 source-file hashes are unchanged after computation. Covariance fingerprints and floating-point outputs describe this runtime; roundoff can differ on another platform.

Reviewed book identities, recorded separately from the executable input list:

| Book | SHA-256 |
|---|---|
| Introduction to Nonparametric Estimation.pdf | fbdd1fc02957aa0014205e23bd20b64ae3df700f37ed8d1584e91d635827a39e |
| Modeling and Analysis of Compositional Data.pdf | 860aa16f4786dd39319b6ecc89de1942a888f8d4b7849f67a14046851301f6dc |

No participant data, frozen outcomes or preregistrations were modified. No manuscript changes, commit, push, new freeze, deposit or journal upload are part of this audit. The useful additions are scoped population-bias evidence and saved-aggregate sensitivities; none opens a successor programme or alters the frozen scientific decisions.
