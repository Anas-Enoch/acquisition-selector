"""Post hoc readings of saved aggregates (no participant data, no new model fits).
usage: python3 -I enhance_e1_e2.py S5_Table.csv
E-A  Simultaneous upper bound on the regret of the five fixed choices in NHANES 2013-14,
     from the 40 saved winner-versus-alternative contrasts (Shapiro et al. 2009, sec. 5.6.1 logic;
     Bonferroni, design df = 15). Contrast = loss(alternative) - loss(fixed choice), as a fraction
     of block base loss; positive favours the fixed choice.
E-B  Dependence of the 'exceeded' class on the benchmark fraction f, with and without the
     2011-12 estimate's own standard error (the two cycles are disjoint samples)."""
import csv, sys, math, collections
from scipy.stats import t as T
from scipy.optimize import brentq
DF = 15
rows = [r for r in csv.DictReader(open(sys.argv[1], newline="")) if r["pair_family"] == "winner_vs_others"]
by = collections.defaultdict(list)
for r in rows: by[r["block"]].append((float(r["estimate_fraction_base_loss"]), float(r["design_se"]), r["lower_development_rank_candidate"], r["higher_development_rank_candidate"]))
print("E-A  regret of the fixed choice, as a fraction of block base loss (0 = no alternative could be better)")
for m, label in ((8, "per block, 8 alternatives"), (40, "all five blocks jointly, 40 alternatives")):
    q = T.ppf(1 - 0.05 / m, DF); print(f"  one-sided 95% simultaneous, {label}: t = {q:.3f}")
    for b in sorted(by):
        ub = max(max(0.0, q * se - est) for est, se, *_ in by[b]); worst = max(by[b], key=lambda x: q * x[1] - x[0])
        print(f"    block {b} ({by[b][0][3]}): regret <= {100*ub:5.2f} pp   [binding alternative {worst[2]}: {100*worst[0]:.2f} +/- se {100*worst[1]:.2f}]")
g1, s1, g0, s0 = 0.18640343155997008, 0.009981519431004322, 0.15770794508230182, 0.012535474690176884
tq = T.ppf(0.975, DF)
print("\nE-B  benchmark fraction f (frozen value 0.75)")
print(f"  development estimate treated as fixed (the frozen rule): exceeded for every f <= {(g1 - tq*s1)/g0:.4f}")
fmax = brentq(lambda f: g1 - f*g0 - tq*math.sqrt(s1**2 + (f*s0)**2), 0.1, 2.0)
print(f"  both standard errors propagated (df 15, conservative):   exceeded for every f <= {fmax:.4f}")
R = g1/g0; seR = math.sqrt((s1/g0)**2 + (g1*s0/g0**2)**2)
print(f"  retention ratio 2013-14 / 2011-12 = {R:.3f}, delta-method se {seR:.3f}, 95% interval {R - tq*seR:.3f} to {R + tq*seR:.3f}")
