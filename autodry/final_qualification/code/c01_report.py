"""Build the report for protocol 2 from the output tables. python3 -I c01_report.py <out> <outB> <report.md>"""
import sys, os, numpy as np, pandas as pd
od, ob, rp = sys.argv[1:4]
D = pd.read_csv(f"{od}/domains_summary.csv").sort_values("R18_lo"); B = pd.read_csv(f"{ob}/bootstrap_70.77_all.csv")
have82 = os.path.exists(f"{ob}/bootstrap_82.1_all.csv"); B82 = pd.read_csv(f"{ob}/bootstrap_82.1_all.csv") if have82 else None
f = lambda x: f"{x:.4f}"
t = ["| Well | Mutant | All 18 recomputed, no variation | 15 medians + weights (three held) | Rectangular, all 18 | Worst deletion set, deposited weights | Worst deletion set, weights box | Class |", "|---|---|---|---|---|---|---|---|"]
for r in D.itertuples():
    star = "" if r.anchor.startswith("exact") else " †"
    t.append(f"| {r.well}{star} | {r.name} | {f(r.point_lo)} | {f(r.ties_excluded_lo)} | {f(r.R18_lo)}–{f(r.R18_hi)} | {f(r.J_fixedw_min_lo)} | {f(r.J_box_min_lo)} | {r.classification} |")
tabA = "\n".join(t); v = D[D.name == "VPS21"].iloc[0]
bw = B[B.name.isin(["SHH4", "AYR1", "YGL007C-A", "ERG6", "AIM32", "YPL034W", "SWI6", "YML048W-A"])].copy(); bw["pool"] = (1 + bw.k_ge + (bw.rec * 1000 - 1).round()) / 1999
tb = ["| Well | Mutant | Asymptotic p | Recorded bootstrap p | My bootstrap p (95% interval) | Both runs pooled | Side in the record / in my run |", "|---|---|---|---|---|---|---|"]
for r in bw.sort_values("p_asym").itertuples():
    tb.append(f"| {r.well} | {r.name} | {r.p_asym:.4f} | {r.rec:.3f} | {r.p_boot:.3f} ({r.ci_lo:.3f}–{r.ci_hi:.3f}) | {r.pool:.4f} | {'rejected' if r.rec < 0.05 else 'not rejected'} / {'rejected' if r.p_boot < 0.05 else 'not rejected'} |")
tabB = "\n".join(tb)
if have82:
    m = B82.dropna(subset=["rec"]); side = m[(m.p_boot < 0.05) != (m.rec < 0.05)]; nr = B82[B82.p_boot >= 0.05]; pbar = (m.p_boot + m.rec) / 2; ag = ((m.p_boot - m.rec).abs() <= 3 * np.sqrt(2 * pbar * (1 - pbar) / 999) + 5e-4)
    s82 = (f"At 82.1 my run gives {int((B82.p_boot < 0.05).sum())} rejections at 0.05 (record: 11) and {int((B82.p_boot < 0.01).sum())} at 0.01 (record: 3), so {len(nr)} wells are not rejected (record: 41). "
           f"Per-well p-values agree within the frozen tolerance in {int(ag.sum())} of the {len(m)} wells listed in the record. "
           f"{len(side)} listed wells fall on a different side of 0.05 ({', '.join(side.name)}), {int((side.cls == 'within MC error of 0.05').sum())} of them within Monte Carlo error in my run. "
           f"Rescored from their constrained fits, my non-rejected wells are {int((nr.p3_call == 'non-hit').sum())} non-hits, {int((nr.p3_call == 'borderline').sum())} borderline and {int((nr.p3_call == 'hit').sum())} hits (record: 34, 5 and 2 among its 41). ERG6 is one of the wells that changes side at this threshold.")
else: s82 = "The 82.1 bootstrap was not completed in this session; only the asymptotic counts and the constrained rescoring were checked at that threshold."
open(rp, "w").write(f"""# Paper III — final perturbation-mean qualification and downstream partition check

7 December 2026. AI-run (Claude). Protocol frozen before computation, SHA-256 `43848657ea45e010d0243c1d64514be68006e7c24bad7a59a8f230c374a01808`. Not the independent human sign-off. The 21 fixed-input losses and all earlier results are untouched.

## Outcome

1. **VPS21 is borderline once the three perturbation means are included.** An attainable configuration puts its lower end at {f(v.J_box_min_lo)}. The split becomes 17 robust and four borderline (CSL4, ALG1, PRP43, VPS21), with none unresolved.
2. **The range used for the medians is supported by the deposit.** It equals the largest median discrepancy that the deposit itself shows.
3. **The downstream partition is reproduced in count and in the named wells, and differs in one pair of boundary wells.** Cohort rule, threshold and asymptotic test reproduce exactly.

## Part A — the three perturbation means

### Definitions
Plate P: all deposited wells of the plate, library and control sheets together. Grid: 0, 0.5, …, 20 h. C_i(t): fitted curve of well i. m(t): median over P of C_i(t).

- Perturbation_starvation = mean over grid times t < 12 of C_w(t) − m(t)
- Perturbation_replenishment = mean over t ≥ 12 of C_w(t) − m(t)
- Perturbation_overall = mean over all 41 times of C_w(t) − m(t)

For these three descriptors Value equals Perturbation. These definitions reproduce the deposited values to rounding error on 70 of 81 plates. All 18 descriptors of a well are functions of one fitted curve. All 56 reference quantities (15 medians and 41 curve medians) are functions of one plate membership.

### Is there a defensible domain?
- On 11 of 81 plates the deposited medians differ from the medians of the deposited wells (155 plate-by-descriptor cells). The authors' medians were therefore computed on a well set that differs from the deposited one on those plates.
- In all 155 cells the deposited median lies between the second values on either side of the deposited-well median. In 132 it lies between the first values. The largest displacement is two order statistics.
- The same holds for the perturbation means: on those plates the implied shift of the reference curve is inside the second-value band in 31 of 31 cells, and reaches 96% of the band at most.
- So the Methods' rule ("second observed value on either side") is as wide as the worst case in the deposit and no wider. The gate in the protocol passed (100%, threshold 95%).
- On the other 70 plates, including VPS21's, the medians are reproduced exactly. There the domain is a stress test sized by the worst plates. It is not a measured uncertainty for that plate.

### Domains
- **15 medians + weights, three held**: the existing expanded analysis with strict tie exclusion.
- **Rectangular, all 18**: the same rule applied independently to each of the 15 medians and to the reference curve at each of the 41 grid times, on the plate with the improved fit inserted. An outer bound.
- **Joint deletion**: all 56 medians recomputed after deleting one common set of up to k other wells, k = 4 on plates with an odd number of wells and 3 otherwise. This is the largest deletion that keeps every median inside the rectangular range (checked: no violation in 13,589,072 sets). Every set was enumerated.

No new range was introduced. The weights box (±25/5,759) and the null bracket are those of the manuscript.

### VPS21 (KO Mix 1 / H02)
| Configuration | Lower HMP end |
|---|---|
| All 18 recomputed, deposited weights, no variation | 0.0126 |
| + weights box only | 0.0117 |
| + any deletion of up to four wells, deposited weights | {f(v.J_fixedw_min_lo)} (minimum over 2,028,355 sets; none below 0.01) |
| + deletion and weights box | {f(v.J_box_min_lo)} |
| Rectangular bound | {f(v.R18_lo)} |

- The configuration: remove G01, G12, H01 and H11 from the reference set (library wells YNL276C, ATX1, YOR088W and YPK9), weights at the adverse corner of their box, null bracket at its lower end. A separate code path gives the same score to 14 digits.
- {int(v.J_box_n_below)} of 2,028,355 deletion sets cross (0.013%).
- The crossing needs both ingredients. Neither the weights box alone nor any deletion at deposited weights reaches 0.01.

### All 21 wells
Lower HMP ends; † marks plates whose deposited medians are not reproducible, where the result is approximate.

{tabA}

- Classes follow the frozen rule: robust if the rectangular lower end is at least 0.01; borderline if a deletion set with the weights box goes below 0.01.
- The joint-deletion minimum is within 2.4% of the rectangular bound in every well, so the rectangular bound is close to attainable.
- GCN2 is the thinnest robust case at 0.0105, on a plate whose medians are not reproducible. The next is ACS1 at 0.0180.
- PRP43 and ALG1 cross even at deposited weights. CSL4 and VPS21 cross only with the weights box.

## Part B — downstream partition

| Item | Expected (v0.9 and records) | Obtained |
|---|---|---|
| Eligible hits; flagged at the steepness bound | 1,644; 127 | 1,644; 127 |
| Crossings when five descriptors are omitted | 62 | 62 |
| Named wells among the crossings; cohort | 10; 52 | 10; 52 |
| 97.5th percentile of WT steepness, 185 wells | 70.77 | 70.7734 |
| Percentile-bootstrap interval | 66.49–82.11 | 66.49–82.11 |
| Asymptotic rejections at 70.77: p < 0.05, < 0.01, < 0.001 | 31, 20, 6 | 31, 20, 6 |
| Asymptotic rejections at 82.1: p < 0.05, < 0.01; median p | 15, 3; 0.028 | 15, 3; 0.028 |
| Asymptotic p of the 42 wells listed in the record | — | equal to four decimals in 42 of 42 |
| Bootstrap at 70.77: p < 0.05; non-rejected | 29; 23 | 29; 23 |
| Bootstrap at 70.77: p < 0.01; at the floor; BH q < 0.05 | 10; 2; 20 | {int((B.p_boot < 0.01).sum())}; {int((B.p_boot <= 0.001).sum())}; {int((B.q_bh < 0.05).sum())} |
| Median bootstrap/asymptotic p; median simulated 95th percentile | 1.72; 3.38 | {np.median(B.p_boot / B.p_asym):.2f}; {B.sim_q95.median():.2f} |
| Non-rejected wells rescored from constrained fits | 23 of 23 non-hits, smallest lower end 0.0123 | 23 of 23 non-hits, smallest lower end {B[B.p_boot >= 0.05].p3_lo.min():.4f} |

- The 97.5th percentile is 70.77 under linear interpolation. Other percentile conventions give 70.16 to 71.73.
- In all 52 cohort wells my best fit in the original box ties the recorded likelihood, so none of them is an optimisation case.
- The counts at p < 0.01 and after Benjamini–Hochberg adjustment differ from the record (12 against 10; 23 against 20). Several wells sit near those cut-offs.
- Per-well bootstrap p-values agree with the record within the frozen tolerance in 42 of 42 listed wells. The standardised differences have mean −0.09 and standard deviation 0.98, which is what two independent Monte Carlo runs of one procedure should give.

### The partition at 70.77
{tabB}

- By the frozen rule the partition is REPRODUCED: 23 wells, with SHH4, AYR1 and YGL007C-A in and ERG6 out.
- The frozen rule was written without the membership list. The record's per-well table allows a stricter comparison: 22 of my 23 wells are in the recorded set, and AIM32 and YPL034W exchange sides. Both are within Monte Carlo error of 0.05 in my run. The accurate label is REPRODUCED WITHIN MONTE CARLO ERROR.
- ERG6 is rejected in both runs, clearly in mine (0.032, interval 0.023–0.045).
- SHH4 is not rejected in either run, and is within Monte Carlo error in both.
- {s82}
- Not recomputed: the enrichment and PCA results that were run on the recorded 23-well set.

## Departures from the frozen protocol
- The record's per-well bootstrap table was read while my bootstrap was running. Seeds, procedure and agreement rule were already fixed.
- The partition is reported under the stricter label, as explained.
- The Methods do not state the two fixed starts or the distribution of random starts. I used the sicegar default start and one steep start, and log-uniform draws for the two steepness parameters.
- The "weights box only" line for VPS21 and the pooled p-values are additions.

## Manuscript wording these results support
**Methods, expanded analysis.** "Each plate median was varied between the second plate values strictly below and strictly above the deposited median. A plate value within 10⁻⁹ (relative) of the median was treated as tied and excluded on both sides. The three perturbation-mean descriptors are averages of the fitted curve minus the plate-median fitted curve over the starvation, replenishment or full time grid, so they change with the fit. In a second analysis we recomputed them from the improved curve and applied the same rule to the plate-median curve at each grid time. As an attainable subset of that range, we also recomputed all reference medians after deleting every set of up to four other wells from the plate (three for plates with an even number of wells)."

**Methods, support for the range.** "On 11 of 81 plates the deposited medians differ from the medians of the deposited wells. In all 155 affected plate-by-descriptor cells the deposited median lies between the second values on either side."

**Results.** "With the 15 medians and the weights varied and the three perturbation means held at their deposited p-values, 18 losses were robust and three were borderline (CSL4, ALG1 and PRP43). When the three perturbation means were recomputed and their reference curve varied under the same rule, VPS21 also became borderline (lower end {f(v.R18_lo)}; {f(v.J_box_min_lo)} for the worst deletion set), leaving 17 robust losses. For VPS21 and CSL4 the crossing required the assumed weight range; at the deposited weights no deletion set gave VPS21 a lower end below {f(v.J_fixedw_min_lo)}."

**Limitations.** "Robustness is conditional on these ranges. The 21 fixed-input losses do not depend on them."

**Conditional cohort.** "An independent implementation with different seeds gave 29 rejections and 23 non-rejected wells at 70.77. Twenty-two wells were common to both non-rejected sets; AIM32 and YPL034W exchanged sides, each within Monte Carlo error of 0.05."

## Verification report
- **Claim A.** For VPS21 there is an admissible configuration of the scoring inputs, inside the manuscript's own ranges extended to the three perturbation means, with HMP lower end below 0.01. **Verdict: verified numerically**, by exhaustive enumeration and a second code path.
- **Claim B.** Under that extended domain 17 losses are robust. **Verdict: CONDITIONALLY VALID.** It holds for the rectangular bound, which contains every configuration considered; six wells rest on an approximation; the weights box is the manuscript's assumption and was not examined.
- **Claim C.** The 52-well cohort, the threshold, the asymptotic test and the 23-well partition are as reported. **Verdict: verified** for the first three; the partition is verified in count and in the four named wells, and is not unique at the boundary.
- **Not established.** Robustness to anything outside these ranges; the enrichment and PCA consequences of the partition; any biological conclusion; novelty (not assessed).

## Files
`final_qualification_code_logs_2026-12-07.zip`: frozen protocol, scripts (`a17`–`a19`, `fastmodel`, `b00`–`b06`, `c01`), logs, per-well tables for both parts, and `MANIFEST.txt` with SHA-256 hashes.
""")
print("report written;", "82.1 included" if have82 else "82.1 pending")
