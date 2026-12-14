# Method enhancements drawn from the reference library, v0.1

Date: 2026-11-11. Applies to the consolidated acquisition paper v1.10. Nothing here was frozen in advance.
Every computation below used saved aggregate records or synthetic matrices. No NHANES participant file was opened
and no simulation was rerun. Labels: CERTAIN (recomputed here), SUPPORTED (follows from a cited theorem plus a
recomputed fact), HYPOTHESIS (derived, not yet checked numerically).

## 0. What was read

Folder `Desktop/books` holds 19 PDFs. Five were opened:

| File | What it is | Used for |
|---|---|---|
| Asymptotic Statistics.pdf | van der Vaart; a 47-page preview ending early in ch. 3 | Theorem 2.3 (continuous mapping) only |
| High-Dimensional Statistics.pdf | D. J. Olive, *High Dimensional Statistics: an Asymptotic Viewpoint* (2026 draft), not Wainwright | sec. 3.7 selection theory, sec. 3.11 data splitting |
| Introduction to Nonparametric Estimation.pdf | Tsybakov | sec. 2.3, Theorem 2.2 |
| Lectures on Stochastic.pdf | Shapiro, Dentcheva, Ruszczynski, *Lectures on Stochastic Programming* | Prop. 5.6, Theorems 5.16 and 5.17, sec. 5.6.1 |
| Modeling and Analysis of Compositional Data.pdf | Pawlowsky-Glahn, Egozcue, Tolosana-Delgado | sec. 2.2.1, 2.2.3, 2.3 |

Not opened: Golub and Van Loan and the Cambridge preview (transfer timed out twice); Information Geometry,
Algebraic Statistics and Constrained Optimization on Manifolds (not transferred); the topology, Lie-group and
quantum titles (not relevant). The limit-experiment chapters of van der Vaart are not in the Desktop copy, so no
result here leans on them.

## 1. E-D. The frozen floor makes G1 inconsistent at near ties (strongest item)

**Statement.** Let the shrinkage weight satisfy alpha_n -> alpha_0. The frozen score is a continuous function of the
sample covariance and alpha, so by the law of large numbers and the continuous-mapping theorem (van der Vaart,
Theorem 2.3) the selected candidate converges to argmax_j s_j(alpha_0) whenever that argmax is unique. The frozen
rule has alpha_n = max(0.05, d/(d+n)), so alpha_0 = 0.05. If argmax s(0.05) differs from argmax s(0), regret
converges to the population gap and does not vanish. With alpha_n -> 0 the selector is consistent.
**Prior art.** Elementary. Regularisation-dependent optimal designs are standard in Bayesian A-optimal design.
**Evidence, CERTAIN (S2 Table, `enhance_e4.py`).**

| n_train | alpha (A0) | A0 regret x1e3 | A3, no floor | A2', no regularisation | Conditions where A0 is stuck | Their share of A0 regret |
|---|---|---|---|---|---|---|
| 102 | 0.370 | 9.161 | 9.161 | 5.881 | 4 of 72 | 5.7% |
| 410 | 0.128 | 3.761 | 3.761 | 2.237 | 5 of 72 | 14.1% |
| 820 | 0.068 | 2.440 | 2.440 | 1.387 | 5 of 72 | 15.7% |
| 1640 | 0.050 | 1.461 | 1.248 | 0.905 | 6 of 72 | 19.8% |
| 3280 | 0.050 | 1.451 | 0.860 | 0.585 | 9 of 72 | 46.7% |

"Stuck" means A0 picks the optimum in under 20% of replicates while the unregularised arm exceeds 50%. All nine
stuck conditions at n = 3280 have top-two gaps of 2% or 5%. A0's regret is flat once the floor binds; the two arms
without a floor keep falling.
**Operational meaning.** The G1-R gain is the cost of the floor, which is why A2 (tuned ridge) and A2' (none) tie:
grid-mean regret 0.002201 against 0.002199.
**Failure condition.** The grid has n > d throughout. With d > n some shrinkage is needed and this says nothing.
**Still to do.** Compute, per condition, the population regret of argmax s(0.05) and compare its mean with the
n = 3280 plateau. That needs population algebra only.

## 2. E-B. The 75% benchmark fraction did not decide the verdict

CERTAIN (`enhance_e1_e2.py`). The 2013-14 lower limit is 16.51%; the 2011-12 point estimate is 15.77%.
- Under the frozen rule (development estimate treated as fixed) the class is "exceeded" for every fraction up to 1.047.
- Propagating the 2011-12 standard error as well (disjoint samples, 15 df), it is "exceeded" for every fraction up to 0.969.
- Retention ratio 1.182, delta-method SE 0.113, 95% interval 0.94 to 1.42.
**Use.** Two sentences in sec. 4.4, labelled post hoc. The fraction stays unjustified, but no defensible fraction below
0.97 changes the class. **Failure condition.** Conditions on fitted predictions, as E1 does.

## 3. E-A. A regret bound for the fixed choices

Idea from the optimality-gap estimator (Shapiro et al., sec. 5.6.1): bound the regret of a chosen candidate from
contrasts against every alternative. CERTAIN arithmetic on S5 Table (40 winner-versus-alternative contrasts, 15 df).

| Block | Choice | Regret bound, 8 alternatives per block | Regret bound, 40 jointly |
|---|---|---|---|
| 1 | TSA | 0.00 pp | 0.00 pp |
| 2 | EPA | 2.13 pp | 4.27 pp |
| 3 | DTA | 0.00 pp | 1.51 pp |
| 4 | EPA | 1.59 pp | 4.21 pp |
| 5 | DTA | 0.00 pp | 0.00 pp |

One-sided 95%, Bonferroni, in points of block base loss. Block gains run from 15.3% to 24.7%.
**Use.** One sentence: jointly, no alternative single measurement could have beaten the fixed choice by more than
4.3 points of base loss in any block. **Status.** Post hoc and conditional on fitted predictions. It goes beyond the
pre-declared descriptive role of E3 and must be labelled so.

## 4. E-C. First-order shrinkage-sensitivity index

With g_j = S_TO S_OO^-2 S_Oj and q_j = S_jO S_OO^-2 S_Oj, the frozen score satisfies
d log s_j / d alpha at 0 = -1 + D_j, where D_j = 2<c_j, g_j>/||c_j||^2 - (1 + q_j)/v_j.
To first order, candidates j > k swap under shrinkage alpha iff log(s_j/s_k) < alpha (D_k - D_j).
**Check, CERTAIN (`enhance_e3.py`).** Finite-difference error falls in proportion to the step (0.125, 0.015, 0.004
at h = 1e-4, 1e-5, 1e-6). On 2,000 random 29-analyte correlation matrices, 554 top pairs had log-gap under 0.10;
227 swapped at alpha = 0.05; the first-order rule agreed with the exact rule in 527 (95.1%).
**Meaning.** The -(1+q_j)/v_j term penalises candidates that the observed panel already predicts well.
**Still to do, HYPOTHESIS.** Show the index predicts the 27 of 72 NOVA-D reorderings.

## 5. E-E. A general near-tie lower bound

Let P0 and P1 be two populations whose best candidates differ, each wrong pick costing at least Gamma. For any
selector using n independent rows, Tsybakov's Theorem 2.2(iii) with K the per-row Kullback divergence gives
max regret >= Gamma max{ exp(-nK)/4, (1 - sqrt(nK/2))/2 }.
If K <= kappa Gamma^2 near a tie, taking Gamma = (2 n kappa)^-1/2 gives minimax regret >= 0.107 / sqrt(kappa n).
**Prior art.** Statistical treatment rules (Manski 2004; Hirano and Porter 2009; Stoye 2009), indifference-zone
selection (Bechhofer 1954), best-arm lower bounds. The paper's 0.170 constant belongs to that literature and should
cite it. **Use.** Places the 7.42% fixed-pair bound and NOVA-D's zero departures inside a standard theorem that
covers every selector. **Status.** HYPOTHESIS until kappa is computed for the NOVA-D near-tie pairs and the bound is
shown to sit below every arm's saved regret.
Companion planning rule (Shapiro et al., Theorem 5.17): a sample-average comparison over |X| candidates picks an
epsilon-optimal one with probability 1 - a once N >= 2 sigma^2 / epsilon^2 * ln(|X|/a). It applies to held-out loss
comparisons, not to the covariance score.

## 6. Scope items

- **Selection then inference.** Olive, sec. 3.7 and 3.11: estimators after selection have mixture limits; evaluating
  on an independent part restores standard inference. Cite this as the reason choices were fixed in 2011-12.
- **Winner's optimism.** Shapiro et al., Prop. 5.6: the optimal value of a sample problem is biased towards
  optimism. State it as the reason an adjacent cycle is needed at all.
- **Fitting variability.** No theorem in the library closes this. State the margin (the class survives any total SE
  up to 3.2 points) and, if wanted, run repeated and PSU-grouped cross-fitting on 2011-12 only.
- **Compositional coherence.** Pawlowsky-Glahn et al., sec. 2.2.3 and 2.3: with parts missing the total is
  undefined, so closure is unavailable on a partial panel. The paper's results hold for absolute concentrations.
  Sum-normalised metabolomics data would need log-ratios among measured parts.

## 7. What not to do

- Do not rerun or extend the 2013-14 evaluation. Items 2 and 3 use published aggregates only.
- Do not add a new selector. Item 1 explains the existing arms; it does not propose one.
- Do not present items 1, 4 or 5 as new theorems. The contribution is the measured consequence for this rule.
