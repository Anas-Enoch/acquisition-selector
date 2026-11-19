# NOVA stage N2 result record (development evaluation), 20 Oct 2026

Protocol `N2_PROTOCOL_v1.0.md` `6bbafb3c3e1867d439675ff10211af7dce02602d32af2471724837ac8cd80e57`; script `p6_n2.py` v0.1.0
`681ce852609e6ab4fcaf0f0ff603477c64e2351e10bd119811d45f008d4bbe8e` (self-tests 6/6); both recorded in
`n2_freeze_hashes.txt` and checked by the run. 186 records, 0 unusable blocks, 4,760 block-folds per family. Output
`n2_summary.json` `4662e9c9b52c605bb8f79a20f5095acb9669043ed0619add39e37c8ead6b56d8`. Design rows only.

## Verdict under §4 (frozen)

Primary, NOVA-S (RBF nuisance), floored squared loss: **Δ_acq = +0.112%, record-bootstrap 97.5% bounds
[+0.029%, +0.221%]**. The lower bound is above zero; the point estimate is below the 0.29% floor.
**Does not qualify. §5.2 applies: NOVA closes on the archive; the Gate D pool stays sealed.**

## All cells (equal-record mean; 97.5% bounds; 186 records)

| nuisance | variant | floored squared loss | capped loss (sensitivity) | agreement with G1 |
|---|---|---|---|---|
| rbf | NOVA-V | −0.282% [−0.724, +0.066] | −0.263% [−0.703, +0.079] | 35.6% |
| rbf | NOVA-U | −0.209% [−0.846, +0.247] | −0.150% [−0.784, +0.304] | 32.9% |
| rbf | **NOVA-S** | **+0.112% [+0.029, +0.221]** | +0.135% [+0.056, +0.243] | 89.5% |
| add | NOVA-V | −0.920% [−1.383, −0.520] | −0.907% [−1.375, −0.508] | 27.3% |
| add | NOVA-U | −0.931% [−1.510, −0.474] | −0.855% [−1.443, −0.395] | 26.6% |
| add | NOVA-S | −0.079% [−0.200, +0.025] | −0.063% [−0.184, +0.039] | 89.8% |

Claim rate (NOVA-S departs from G1): 10.5% of block-folds (rbf), 10.2% (add); the N2 null self-test gave 5.0%.

## Reading

1. The nonlinear estimators alone lose to G1, as in Gate 3A: NOVA-V and NOVA-U are negative for both nuisances
   (−0.2 to −0.9%), and the additive nuisance is worse than RBF, as N1 predicted.
2. The gain is produced by the uncertainty gate, not by the value estimator. NOVA-S follows G1 in 89.5% of
   block-folds and departs in 10.5%; averaged over those departures the gain is about 1.1% of loss, which the
   fallback dilutes to +0.11% overall. The claim rate is twice the null rate, so roughly half of the claims carry
   signal and half are noise that the correct claims outweigh.
3. This is the first selector in the programme whose development interval excludes zero (z ≈ 2.3 on a development
   SE of 0.049%). It is one pre-registered primary test, on an archive that has now been used by Paper III, Paper IV,
   the 9 Oct benchmark, Gate 2, Gate 3A, N0 and N2; the protocol's own expectation was a tie, so the result is not
   a confirmation of a prior hypothesis but a development finding.
4. Confirmation on the Gate D pool is not warranted: with the pool's detectable effect of 0.29% (SE ≈ 0.104% at
   512 clusters), a true effect of 0.11% would be detected with power 0.29 at one-sided 5% (0.19 at 2.5%); even
   the upper bound, 0.22%, gives power 0.69. Opening the pool for this effect would spend the only untouched data
   on a test likely to be inconclusive.
5. The capped-loss sensitivity agrees in sign and magnitude (+0.135% [+0.056, +0.243]), so the result does not
   depend on the loss floor.

## Decision

NOVA closes on the archive under §5.2. The Gate D pool stays sealed. The programme's write-up is a methods result:
an acquisition selector that reduces to G1 under Gaussianity (N1), is calibrated against spurious claims (N1, N2
self-tests), detects large planted nonlinear value, and on the 186-record archive yields a small positive
development gain over G1 (+0.11%, lower bound +0.03%) that is below the practical-significance floor and below
what any available confirmatory test could detect. N0 (P3's remaining +4.2% predictive edge after regularization
parity) is reported with it.

What would change the decision: a larger pool. Detecting 0.11% at 80% power (one-sided 5%) needs SE ≈ 0.045%,
about 2,700 usable clusters, roughly five times the Gate D pool. That is a future data question, not an analysis.
