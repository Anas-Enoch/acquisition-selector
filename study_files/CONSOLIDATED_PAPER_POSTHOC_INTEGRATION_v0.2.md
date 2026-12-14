# Integration text separating frozen evidence from post hoc analyses, v0.2

Date: 11 November 2026. Base manuscript: consolidated paper v1.10. This replaces integration draft v0.1; v0.1 remains unchanged. This is paper-ready replacement/insertion text, not a rebuilt submission bundle.

## Revision log

The Objective A population orderings are pre-run outputs, and both secondary contrasts were specified by protocol v0.5. Calling them post hoc was an error in integration v0.1. This revision moves them into the G1-R results, splits S6 into a frozen-results panel and a post hoc cross-tabulation panel, and leaves only newly introduced analyses in Section 4.5. The frozen self-test checksum matches the freeze record and its historical committed bytes at `833c072`; all 360 entries match the later audit. No sampling, fitting, bootstrap or external evaluation was rerun.

## Replacement abstract

Selecting one additional metabolite for panel-based reconstruction requires a decision about the value of a measurement. We examined how prediction gain, selection and regret relate in two protocol-frozen simulations and two adjacent National Health and Nutrition Examination Survey (NHANES) cycles. In NHANES 2013–14, the five fixed block choices (three distinct analytes) reduced survey-weighted pooled squared reconstruction loss by 18.64% (95% design-based CI 16.51% to 20.77%) under within-cycle refitting, exceeding the pre-declared benchmark of 11.83%. The 2011–12 stability screen failed its sharpness criterion and held back the evaluation cycle. The later protocol fixed measurement value as its primary endpoint before data access. In the nonlinear simulation, the selector made no departures from the frozen Gaussian rule in either designated condition (0 of 500 decisions each) and met neither recovery criterion. An exact population diagnostic showed that the rule’s joint covariance shrinkage changed the Gaussian winner in 24 of 36 conditions with a 2% top-two gap and 3 of 36 conditions with a 20% gap. In a separate Gaussian study, replacing joint shrinkage with conditional-residual scoring raised optimal-pick frequency from 17.8% to 56.8% at the designated 2%-gap condition and reduced regret by 0.124 percentage points of base-panel risk; an unregularised control had slightly lower observed regret. The designated no-harm criterion remained unestablished. The fatty-acid evaluation replicated measurement value for the fixed choices in an adjacent cycle of one survey. The simulations show why changes in pick accuracy and their consequences for risk warrant separate reporting.

## G1-R results additions for Section 3.2

Insert the following pre-run population paragraph after the design description and before the designated results. Keep the existing account of how D1 and D2 were designated, including the operative alpha above the floor.

**Pre-run population checks (Objective A).** Before any replicate run, the hash-bound self-test recorded each arm's population argmax at every condition's operative regularisation setting. Frozen joint shrinkage changed the Gaussian winner in 38, 24, 20, 16 and 19 of 72 structures at the five respective training sizes. Removing only the floor gave 38, 24, 20, 14 and 7 changes, while the unregularised control gave none (S6 Table, panel A). These are exact population calculations fixed before the run, not significance tests or after-the-fact explanations of individual sampled errors.

Insert the following after the designated results paragraph, before the existing post hoc relevance-scale comparison. The primary decisions remain unchanged.

**Prespecified secondary contrasts.** The protocol separated the residual-versus-Schur form effect from the effect of tuning the conditioning ridge. At D1, mean regret of A2 minus the matched-Schur arm was -0.000180 (paired 95% interval [-0.000222, -0.000138]), favouring the residual form. Mean regret of A2 minus the unregularised control was +0.000012 (interval [0.000003, 0.000024075]), slightly favouring the unregularised control. At D2 the corresponding estimates were +0.000150 (interval [0.000030, 0.000300]) and zero. Across the 301 assessable form contrasts and 302 assessable tuning contrasts, mean differences were -0.000111 and +0.0000027, respectively (S8 Table). These secondary condition-level results are descriptive, with unadjusted pointwise intervals; they do not establish equivalence, an advantage from tuning at D1, or the unmet primary no-harm claim.

## New subsection following the pre-declared adjacent-cycle results

### 4.5 Additional post hoc analyses

The pre-run population orderings and prespecified secondary contrasts are reported in Section 3.2. The following analyses were introduced after the frozen studies and evaluation, use saved population objects or aggregate results, and do not modify the original decisions.

**Recovery by population-ordering status.** Using the pre-run Objective A flags to group structures, saved recovery from unregularised scoring was larger on average in structures whose operative population winner was reordered (S6 Table, panel B). For example, at n = 820 mean recovery was 0.003123 in the 20 reordered structures and 0.000257 in the remaining 52. These are post hoc associations across fixed populations, not an additive causal decomposition of finite-sample regret.

**Fixed-population limit of the floor.** Holding each structure fixed while taking training size to infinity, the nonvanishing floor can preserve a population-suboptimal choice. For the 72 structures labelled by n = 3,280, calculated limiting mean regret was 0.001098, compared with saved finite-sample mean regret of 0.001451. Because each training size uses different seeded population structures, the cross-size means are not a convergence trajectory for one population. The conditioning ridge is retained, and neither this limit nor the cross-tabulation attributes the smaller-size gains to an inactive floor.

**Benchmark sensitivity.** Treating the development estimate as the fixed reference used in the protocol, the exceeded verdict would hold for benchmark fractions strictly below 1.047, including 1.00. An additional approximate calculation propagated both reported standard errors and used a t multiplier with 15 degrees of freedom, giving a cutoff of 0.969. These post hoc calculations neither justify the original 75% benchmark on assay-relevance grounds nor account for full fitting variability; the pre-declared result remains exceedance of 11.83%.

**Loss excess over the evaluated alternatives.** From the 40 saved fixed-choice-versus-alternative contrasts, nominal one-sided Bonferroni limits bounded each fixed choice's loss excess over the best of its nine evaluated candidates by 0, 4.27, 1.51, 4.21 and 0 percentage points of its block's base loss, respectively. These bounds use the reported design standard errors and 15-degree-of-freedom t limits, conditional on the fitted predictions. They do not include full fitting variability, and a zero clipped bound is not certainty that population regret is zero.

**Dependence of the NHANES choices on shrinkage.** On the saved full-development 2011–12 covariance, all five winners were unchanged at the frozen shrinkage weight, after removing its floor, and with zero joint shrinkage (S7 Table). Recomputed frozen scores matched the saved scores within 10^-13 relative error, although lower ranks changed. The zero-joint-shrinkage top-two score gaps ranged from 7.5% to 48.9%; the closest pair was EPA versus GLA in block 2, whose pre-declared descriptive adjacent-cycle interval crossed zero. This checks stated settings on one fitted development covariance; it does not establish stability across refits, all shrinkage weights, or counterfactual choices in the evaluation cycle.

## Discussion limitation insertion

The evaluation folds were participant-disjoint but were not grouped by primary sampling unit (PSU), allowing training and test observations from the same PSU; this is not PSU-disjoint validation. The reported design interval conditions on the fitted losses and does not include full fitting variability. Holding the observed gain, benchmark and 15-degree-of-freedom t rule fixed, the exceeded classification would persist for an assumed total standard error strictly below 3.196 percentage points (approximately 3.2 points); this algebraic sensitivity threshold is not an estimate or upper bound for omitted uncertainty.

## Replacement supporting-table captions

**S6 Table, panel A. Frozen pre-run population orderings.** Each row covers 72 G1-R structures at the indicated training size. Entries count departures of each arm's exact population argmax from the Gaussian optimum. A0 is frozen joint shrinkage at the operative weight; A3 removes its floor; A2' is unregularised. Source: `g1r_out/selftest.json`, field `objective_A`, whose checksum is bound by `g1r_out/FREEZE.json`, committed at `833c072` before the run. Protocol v0.5 Section 8 specifies these calculations. These entries are pre-run Objective A results, not post hoc findings.

**S6 Table, panel B. Post hoc recovery by frozen population-ordering status.** The frozen Objective A flags define the two groups. Recovery is mean regret of A0 minus mean regret of the named arm, in fractions of no-acquisition Bayes risk, averaged within each group. Positive values favour the named arm. Group means are not weighted contributions to the overall grid mean. Group sizes are given, and training-size groups use different population structures. Source: pre-run `selftest.json` for flags, frozen `g1r_result.json` for regret, and the pinned audit summary for this later cross-tabulation.

**S7 Table. Post hoc shrinkage sensitivity of the full-development NHANES choices.** Reuse the existing table `POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv` unchanged. All calculations use the saved 2011–12 covariance. The three reported joint-shrinkage settings retain the conditioning ridge of 10^-6; a separately labelled fourth setting removes that ridge as well. The five winners are unchanged in all four settings. Gaps and ranking changes do not certify stability across resampled fits.

**S8 Table. Prespecified G1-R secondary contrasts.** The form effect is mean(r_A2 - r_A2-S), so positive values favour A2-S. The tuning effect is mean(r_A2 - r_A2'), so positive values favour the unregularised arm. Means across conditions use only assessable contrasts. Counts retain their exact recorded thresholds: a positive one-sided lower 95% bound (LB5), a negative two-sided 95% upper endpoint, and a positive two-sided 95% lower endpoint. The first two columns therefore do not use matched tails. The D1/D2 contrasts and intervals are unchanged frozen outputs. Protocol v0.5 Section 10 prespecified both contrasts; `g1r_out/g1r_result.json` supplies their values, and result record v1.1 Section 6 reports their grid summaries. Intervals are pointwise and unadjusted.

For transparency, the form-effect counts are 122 with positive LB5 and 128 with negative two-sided upper endpoint; using two-sided endpoints in both directions gives 115 positive and 128 negative. The tuning counts are 48 with positive LB5 and 46 with negative two-sided upper endpoint; matched two-sided counts are 37 positive and 46 negative. None of these counts is a new multiplicity-adjusted success criterion.

## Evidence classification ledger

| Item | Status and source | Location in paper |
|---|---|---|
| Objective A argmax tables and floor-removal control | Pre-run, hash-bound self-test; protocol Section 8 | G1-R results; S6A |
| Form and tuning contrasts | Prespecified secondary contrasts; frozen aggregate results | G1-R results; S8 |
| Recovery cross-tabulation using Objective A flags | New post hoc aggregation | Section 4.5; S6B |
| Floor-limit regret and comparison with saved finite-sample means | New post hoc population analysis | Section 4.5 |
| Benchmark-fraction sensitivity and loss-excess bound | New post hoc aggregate analyses | Section 4.5 |
| NHANES shrinkage sensitivity | New post hoc saved-covariance analysis | Section 4.5; S7 |
| Total-SE sensitivity threshold | New algebraic limitation/sensitivity statement | Discussion, without changing E1 |

The secondary contrasts' prespecification does not make them primary or multiplicity-adjusted. The pre-run orderings do not establish the causes of individual replicate errors. The frozen G1-R joint criterion remains unmet.

## Unchanged scope and citation notes

Retain the compositional measurement-representation scope statement and omit the approximate first-order index from the paper. The normal-decision constant citation remains Hu, Zhu, Brunskill and Wager, arXiv:2403.01386, Lemma 2.2 and supplementary equations S40–S44, with no version/date stamp required. Hirano–Porter is cited for the asymptotic framework under its assumptions.

The participant-based fold implementation was inspected without loading participant data. Actual PSU-by-fold overlap was not recounted; the limitation describes the design, which does not enforce PSU-disjointness. The strict SE threshold is 3.196063115365 percentage points; at equality the rule is unresolved. It is not literally an inclusive 3.2-point guarantee.

## Deposit status, still open

No archive was rebuilt, DOI reserved, manuscript bundle changed, commit made, or submission uploaded by this revision. Inspection of the existing v1.10 ZIP confirms:

1. The original frozen `nhanes_fa_out/FAS_G_development_v04_result.json` is absent; the redacted reading copy is present. The original must be included alongside it for self-contained replay of the frozen runner and its overlap check.
2. The primary Gate 3A and N2 aggregate records are absent from that ZIP and need direct citations and index/licence/manifest entries. `PAPER3_REML_CORRECTION.md`, already cited in the appendix, is also absent and needs its own archive/index treatment. Merely retaining the evidence matrix does not replace those primary sources.
3. The deposit metadata has no reserved DOI. A real authenticated draft reservation and consistent DOI insertion into manuscript/README are still required; no identifier has been invented.

## Provenance and reproduction

`G1R_EVIDENCE_TIMING_CHECK_v0.1.json` records the source hashes, historical commit byte checks, all-360 agreement, secondary summaries and SE calculation. Reproduce it into an absent path:

```sh
python3 -I -B g1r_evidence_timing_check_v0.1.py --project . --out fresh_timing_check.json
```

The companion files are `S6A_FROZEN_OBJECTIVE_A_v0.1.csv`, `S6B_POSTHOC_RECOVERY_v0.1.csv`, and `S8_PRESPECIFIED_SECONDARY_CONTRASTS_v0.1.csv`. S6B is byte-identical to the previous recovery table under its corrected timing label. The original integration draft and scientific outputs are preserved.

Replacement abstract word count under the checker's token rule: 253.

Additional identity ledger:

| File | SHA-256 |
|---|---|
| `CONSOLIDATED_PAPER_POSTHOC_INTEGRATION_v0.1.md` | d6c92bb42da7c9395de5b1a08e478fe3c8594b67aedc5b33bc298a6f8248d389 |
| `CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/Manuscript.md` | f5938d3623c7db84a9437e431800799499dd7725e3fc52ff0e59ea470a000e9e |
| `POSTHOC_S6_OPERATIVE_SHRINKAGE_v0.1.csv` | 6ef858963f242da20e558f3520f55a5410c925c49b212b0b9bd61592299084d7 |
| `POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv` | c1bbd2111f56ae35f1432ea2aab5baacaf20c442dfc116c73608fffcf4f65c1d |
