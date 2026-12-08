# Paper III — final perturbation-mean qualification and downstream partition check: frozen protocol

Frozen 7 December 2026, before any quantity defined below was computed. AI-run; not the human sign-off.
The 21 fixed-input losses, the primary endpoint and all earlier results are preserved and are not re-scored here.

## Already seen (disclosed)
- Everything in the first protocol's disclosure, plus my own results of today: the primary HMP of every well, the expanded
  intervals under each tie rule, and VPS21's expanded lower end of 0.01046 with the three means recomputed at a point.
- v0.9 Methods and Results on the conditional cohort: counts 127 / 62 / 10 / 52; thresholds 70.77 and 82.1; rejections 31 and
  15 (asymptotic), 29 and 11 (bootstrap); the four changed wells at 70.77 with their p-values (SHH4 0.050, AYR1 0.061,
  YGL007C-A 0.081, ERG6 0.035); the names of the changed wells at 82.1.
- Still not read, and not to be read: any Paper III analysis script or output table.

## PART A — the three perturbation-mean descriptors

### A0. Definitions (from the authors' script 1.0; verified today to reproduce the deposit exactly on 13 of 17 plates)
Plate P = all deposited wells of the plate (library and control sheets, duplicates removed). Grid G = 0, 0.5, ..., 20 h.
C_i(t) = fitted curve of well i on G. m(t) = median over i in P of C_i(t).
Perturbation_starvation   = mean over t in G, t < 12, of C_w(t) - m(t)
Perturbation_replenishment = mean over t in G, t >= 12, of C_w(t) - m(t)
Perturbation_overall      = mean over all 41 t of C_w(t) - m(t)
For these three, Value = Perturbation. The 15 fitted descriptors use x_k = D_k(w) - median over P of D_k.
All 18 quantities of a well are functions of one fitted curve; all 56 reference quantities (15 medians, 41 curve medians)
are functions of one plate membership.
Reference plate P_w = P with the scored well's 15 values and its curve replaced by those of the improved fit.

### A1. Is there a defensible uncertainty domain? Evidence to be computed
E1. Across all 81 plates x 15 descriptors: in how many cells does the deposited median (Value - Perturbation) differ from the
    median of the deposited wells, and in those cells, does it lie inside the interval [second value strictly below, second
    value strictly above] built around the deposited-well median? This tests the Methods' range against the only observed
    instance of median uncertainty in the deposit.
E2. The same for the three perturbation means on plates where they are not reproduced: size of the discrepancy in percentage
    points, set against the half-width that the candidate domains give.
Gate (mandate steps 5 and 6): the domain is treated as justified, and the analysis is extended beyond VPS21, only if in E1 the
deposited median lies inside that interval in at least 95% of the non-reproduced cells. If it does not, I report VPS21 only,
state that the size of the Methods' range is not supported by the deposit, and stop Part A.

### A2. Domains (no new range is introduced; both apply the Methods' rule or stay inside it)
U15  = the existing expanded analysis with strict tie exclusion: 15 medians each between the second deposited values on either
       side of the deposited median; three means at deposited p; weights within +-25/5759, non-negative; null bracket.
R18  = rectangular transfer of the same rule to all 56 reference quantities on P_w: each of the 15 medians and each of the 41
       m(t) independently between the second values strictly below and above its P_w median; weights box; null bracket.
       This is an outer bound; its extreme configurations need not be attainable together.
J    = joint attainable subset: all 56 medians recomputed after deleting one common set S of at most k wells other than w from
       P_w, with k = 4 if |P_w| is odd and k = 3 if even (the largest deletion for which every median stays inside its R18
       range). Exhaustive over all S. Scored (i) with deposited weights and (ii) with the weights box; null bracket in both.
       Nesting J within R18 is checked numerically.
Plates whose deposited medians are not reproduced by the deposited wells (DAmP 1, KO 50, KO 70, KO 72): each reference
quantity = its deposited (or implied) value + the displacement computed on the deposited wells; results flagged approximate.

### A3. Classification (three-way; uses the existing cutoff and the existing meaning of "lower end")
robust      : lower end over R18 >= 0.01.
borderline  : lower end over J with the weights box < 0.01 (the deleted set S is reported and its score reproduced with the
              independent scoring function of the first protocol).
unresolved  : lower end over R18 < 0.01 <= lower end over J.
Also reported for J with deposited weights: the smallest lower end, and whether any S puts the whole interval below 0.01.
VPS21 first. The other wells only if the gate in A1 passes. No further domain will be tried.

## PART B — downstream partition

B1. Cohort rule, from S2 with my own code: hit wells with 18 descriptors whose normalised B2 (deposited slope2Param x largest
    observed time of the well) >= 180 x (1 - 0.001); HMP recomputed from deposited p and w with slope2Param, slope2,
    Dynamic_range_2, T_lag_2, T_final_2 omitted; crossings to >= 0.01; minus the ten wells named in v0.9. Expected 127 / 62 / 52.
B2. Threshold: 97.5th percentile of normalised B2 over the 185 deposited WT wells (expected 70.77); a 10,000-resample
    percentile bootstrap of it (expected about [66.49, 82.11]; seed 20261207; agreement of the upper end within 1.0).
B3. Asymptotic test for the 52 wells at b0 = 70.77 and 82.1, my own model and optimiser: alternative with B2 <= 5000 (best of
    relaxed and original-box searches), null with B2 <= b0, statistic max{n log(RSS0/RSS1), 0}, p = half the chi-square(1)
    upper tail, p = 1 at zero. Search: 40 random starts plus two fixed, plus cross-starts between null and alternative.
    Expected rejections at 0.05: 31 and 15; at 0.01: 20 and 3.
B4. Per-well parametric bootstrap at 70.77, and at 82.1 if computing time allows, following the Methods paragraph: 999
    trajectories on the observed normalised grid from the constrained curve with Gaussian noise of variance RSS0/(n - 6); each
    trajectory renormalised by its own minimum and range; alternative from six random and two fixed starts (B2 <= 5000);
    constrained from four random and two fixed starts and the three best alternative solutions; alternative refitted from the
    constrained solution; p = (1 + number of simulated statistics >= observed)/1000. Seeds: my own, fixed by well, threshold
    and replicate. The observed statistic goes through the same procedure.
B5. Non-rejected wells (bootstrap p >= 0.05) rescored at fixed inputs from their constrained fits, Paper III rule and my
    primary rule.

Frozen agreement rules
- B1, B2 (point), B3 counts: equality with the expected values. Any difference is reported with the wells involved.
- B4, per well where a recorded p is known to me: agreement if |p_mine - p_recorded| <= 3 x sqrt(2 p(1-p)/999), p = their mean.
- Partition at 70.77: REPRODUCED if my non-rejected set has 23 wells, contains SHH4, AYR1 and YGL007C-A and excludes ERG6.
  REPRODUCED WITHIN MONTE CARLO ERROR if it differs only in wells whose 95% Wilson interval for the tail proportion, in my
  run, contains 0.05. NOT REPRODUCED otherwise.
- I do not have the archived membership list. My full list is delivered for comparison.

What Part B is: a second implementation with different seeds and a different optimiser. Agreement shows the partition does not
depend on the implementation; it cannot make a Monte Carlo boundary case stable.
