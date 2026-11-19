# N2 replay record (exploratory diagnostic), 20 Oct 2026

`p6_n2_replay.py` v0.1.0 `e3a6b7381202984d5040df9fb69be74bf3d1d85b9cf58a0b20bbf1b578d7bbfe`, importing the frozen
`p6_n2.py` `681ce852…be8e`; outputs `n2_replay_summary.json` `d72f35d86c564d3186a73841445a3300bf71c420931c7c655c6a32be5aabe4ed`,
`n2_blockfolds.csv` `b7934523cfc124510fdb72c0469089eecd8b8f4f3676b68552eb28618957d3bf` (4,760 block-folds, kept with
the development data). RBF nuisance only. Run time 2,127 s.

## Reproduction gate: passed, 9 of 9

Frozen `run_block` and the instrumented twin agreed exactly on every one of the 952 blocks (per-arm sums, picks,
claims, folds); the RBF cells of `n2_summary.json`, the claim rate and the per-record RBF columns of
`n2_records.csv` were reproduced to the last digit; the primary +0.1118% is recovered from the block-fold file.

## Diagnostic: realized gain of the NOVA-V pick over the G1 pick, by pre-selection evidence

All 3,062 block-folds with j_V ≠ j_G1; t = inner paired statistic; bins fixed before the run; record-clustered
bootstrap. Gain = 1 − sq_jV / sq_G1 on the held-out fold.

| t bin | block-folds | records | mean gain | 95% CI | share > 0 |
|---|---|---|---|---|---|
| [0, 1) | 1,482 | 174 | −2.44% | [−5.63, −0.74] | 0.45 |
| [1, 2) | 1,078 | 150 | −0.17% | [−0.57, +0.24] | 0.52 |
| [2, 3) (departures) | 394 | 109 | −0.00% | [−2.21, +1.57] | 0.62 |
| [3, 4) (departures) | 95 | 46 | +1.10% | [−0.13, +2.39] | 0.72 |
| ≥ 4 (departures) | 13 | 8 | +3.81% | [+0.55, +5.43] | 0.92 |

Spearman(t, gain) = 0.155, record-clustered 95% [0.106, 0.203]. No block-fold had t < 0 with j_V ≠ j_G1 (the
NOVA-V pick maximizes V̂, so its paired difference against any other candidate is nonnegative by construction).

## Hindsight threshold envelope (descriptive; no threshold is chosen)

The overall Δ_acq that the frozen pipeline would have produced had NOVA-S departed at t > τ, computed from the
same block-fold losses:

| τ | 0 | 0.5 | 1 | 1.5 | 2 (frozen) | 2.5 | 3 | 4 |
|---|---|---|---|---|---|---|---|---|
| departures | 64% | 49% | 33% | 21% | 10.5% | 4.9% | 2.3% | 0.3% |
| Δ_acq | −0.280% | −0.007% | +0.123% | +0.158% | +0.112% | +0.052% | +0.025% | +0.006% |

The maximum over every threshold is +0.158% (τ = 1.5), a hindsight quantity on data used eight times; it is below
the 0.29% qualification floor. The frozen choice τ = 2 was not the hindsight optimum and sits on the flat top of
the curve.

## Reading

1. m(t) is monotone: pre-selection evidence does predict realized acquisition advantage, from −2.4% at t < 1 to
   +3.8% at t ≥ 4, with the sign crossing between t ≈ 2 and t ≈ 3. The relationship is the one the heterogeneity
   hypothesis required, and it is descriptive evidence only (reused archive; clustered intervals; 13 block-folds in
   the top bin).
2. The +0.112% is carried by the 108 block-folds with t ≥ 3 (+0.025% alone) and by the 394 with 2 ≤ t < 3
   (+0.086% alone), whose mean gain is zero but whose share of positive outcomes is 0.62; most of the gain comes
   from the bin whose average is indistinguishable from zero, i.e. from many small positive-skewed decisions, not
   from a sparse set of large ones.
3. No threshold on this evidence statistic would have qualified: the envelope peaks at +0.158%. The heterogeneity
   is real but too thin, at this sample size per decision, for any departure rule based on t to reach the
   detectable effect. Exploiting it would need a better pre-selection statistic, not a better threshold.
4. The departure rate at the frozen τ = 2 is 10.5%, but below t = 2 the NOVA-V pick is harmful on average (bins
   [0,1) and [1,2) both negative), which is why NOVA-V itself is −0.28%: the gate removes the harmful decisions
   rather than finding good ones.

## Status

Exploratory; changes no frozen result; proposes no new rule. The block-fold file stays with the development data.

## Addendum (20 Oct, estimand audit `ESTIMAND_AUDIT_RECORD.md`)

The m(t) table above is E[1 − L_jV/L_G1] over block-folds, which is not the estimand of the primary (equal-record
mean of a within-record ratio of sums) nor of the inference theory (mean difference). Recomputed under the
primary's normalization, record-clustered 95% intervals: [0,1) −0.27% [−0.59, +0.12]; [1,2) +0.37% [−0.04, +0.81];
[2,3) +0.89% [+0.34, +1.60]; [3,4) +0.87% [−0.08, +1.64]; ≥4 +5.69% [−0.48, +6.54]. Reading 2 is withdrawn: the
[2,3) bin is the clearest positive signal, not "indistinguishable from zero"; the sign crossing is between t ≈ 1
and 2. Readings 1 (rank), 3 (envelope, already on the primary's estimand) and 4 (subtractive gate) stand. The
original table is retained above as the record of what was run.
