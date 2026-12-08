"""Protocol 2, B1-B3: cohort rule, WT threshold, asymptotic likelihood-ratio test. python3 -I b01_... <s2csv> <outB>"""
import sys, re, numpy as np, pandas as pd
from scipy.stats import chi2
sys.path.insert(0, "/home/claude/p3/code"); import fastmodel as fm
d, od = sys.argv[1:3]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm)
pr = pd.read_csv(f"{d}/Autophagy_DNN_predictions.csv", usecols=["Plate", "Position", "ORF", "Gene", "Phase", "Time", "TimeR", "P1_30"]); pr["plate"] = pr.Plate.map(norm)
pr["time"] = pr.TimeR.fillna(pr.Time) + np.where(pr.Phase == "Replenishment", 12.0, 0.0)
tmax = pr.groupby(["plate", "Position"]).time.max()
# ---- B1
g = ps.groupby(["plate", "Position"]); n18 = g.p_value_2t.apply(lambda s: s.notna().sum()); hmp = g.HMP.first(); gene = g.Gene.first(); orf = g.ORF.first()
s2 = ps[ps.Parameter == "slope2Param"].set_index(["plate", "Position"]).Value; B2n = (s2 * tmax.reindex(s2.index)).rename("B2n")
elig = (n18 == 18) & (hmp < 0.01); flag = elig & (B2n.reindex(elig.index) >= 180 * (1 - 0.001))
OM = ["slope2Param", "slope2", "Dynamic_range_2", "T_lag_2", "T_final_2"]
def hmp_omit(x): x = x[~x.Parameter.isin(OM)]; return x.w.sum() / (x.w / x.p_value_2t).sum()
ho = ps[ps.set_index(["plate", "Position"]).index.isin(flag[flag].index)].groupby(["plate", "Position"]).apply(hmp_omit)
cross = ho[ho >= 0.01]; TEN = ["POL5", "PRE8", "HSP60", "RRT13", "ENB1", "MET5", "ACS1", "YJR151W-A", "ISM1", "YCR101C"]
lab = gene.fillna(orf); ten_in = [x for x in TEN if x in set(lab.reindex(cross.index))]; cohort = [k for k in cross.index if lab[k] not in TEN]
print(f"B1. eligible hits {int(elig.sum())}; flagged (B2n >= 179.82) {int(flag.sum())}; all flagged are hits: True by construction; flagged among ALL 18-descriptor wells {int(((n18 == 18) & (B2n.reindex(n18.index) >= 179.82)).sum())}")
print(f"    crossings after omitting five descriptors {len(cross)}; of the ten named wells present among crossings {len(ten_in)}; cohort {len(cohort)}")
# ---- B2
pc = pd.read_csv(f"{d}/Parameter_controls.csv"); pc["plate"] = pc.Plate.map(norm); wt = pc[(pc.Gene == "WT") & (pc.Parameter == "slope2Param")].set_index(["plate", "Position"]).Value
wtB = (wt * tmax.reindex(wt.index)).dropna().values; rng = np.random.default_rng(20261207)
bs = np.array([np.percentile(rng.choice(wtB, len(wtB)), 97.5) for _ in range(10000)])
print(f"B2. WT wells {len(wtB)}; 97.5th percentile of normalised B2: {np.percentile(wtB, 97.5):.4f} (linear interpolation); other conventions:", {m: round(float(np.percentile(wtB, 97.5, method=m)), 3) for m in ("lower", "higher", "nearest", "median_unbiased")},
      f"| percentile bootstrap 95% interval [{np.percentile(bs, 2.5):.2f}, {np.percentile(bs, 97.5):.2f}] | WT max {wtB.max():.2f}; WT at the bound (>=179.82): {int((wtB >= 179.82).sum())}")
# ---- B3
gof = pd.read_csv(f"{d}/Goodness_of_fit_measures.csv"); gof["plate"] = gof.Plate.map(norm); gof = gof.set_index(["plate", "Position"]).log_likelihood
rows = []; rng = np.random.default_rng(20261208)
for (pl, pos) in cohort:
    o = pr[(pr.plate == pl) & (pr.Position == pos)].sort_values("time"); t = (o.time.values / o.time.max()).astype(float); y = ((o.P1_30.values - o.P1_30.min()) / (o.P1_30.max() - o.P1_30.min())).astype(float); n = len(y)
    def search(ub, extra=()):
        sols = [fm.fit(t, y, s0, fm.LB, ub) for s0 in [fm.rstart(rng, ub) for _ in range(40)] + fm.FIXED + list(extra)]; sols.sort(key=lambda z: z[1]); return sols
    a5 = search(fm.UB5000); a180 = search(fm.UB180); alt = sorted(a5[:3] + a180[:3], key=lambda z: z[1])
    r = dict(plate=pl, pos=pos, name=lab[(pl, pos)], n=n, ll_recorded=gof[(pl, pos)], hmp_dep=hmp[(pl, pos)], B2n_dep=B2n[(pl, pos)])
    ll = lambda rss: -(n / 2) * (np.log(2 * np.pi) + 1 + np.log(rss / n)); r["ll_box180"] = ll(a180[0][1]); r["ll_alt"] = ll(alt[0][1]); r["B2_alt"] = alt[0][0][4]
    for b0 in (70.77, 82.1):
        ub0 = fm.UB180.copy(); ub0[4] = b0; nul = search(ub0, extra=[np.minimum(z[0], ub0) for z in alt[:3]])
        ref = fm.fit(t, y, nul[0][0], fm.LB, fm.UB5000); rss1 = min(alt[0][1], ref[1]); rss0 = nul[0][1]; stat = max(n * np.log(rss0 / rss1), 0.0)
        p = 1.0 if stat <= 0 else 0.5 * chi2.sf(stat, 1); tag = str(b0)
        r.update({f"rss0_{tag}": rss0, f"rss1_{tag}": rss1, f"stat_{tag}": stat, f"p_asym_{tag}": p, f"B2_null_{tag}": nul[0][0][4]}); r.update({f"th0_{tag}_{j}": nul[0][0][j] for j in range(6)})
    r.update({f"th1_{j}": alt[0][0][j] for j in range(6)}); rows.append(r)
R = pd.DataFrame(rows); R.to_csv(f"{od}/lr_asymptotic.csv", index=False)
print(f"B3. wells {len(R)}; my original-box best vs recorded likelihood: max gain {(R.ll_box180 - R.ll_recorded).max():.4f}, min {(R.ll_box180 - R.ll_recorded).min():.4f}; wells with |diff| <= 0.01: {int(((R.ll_box180 - R.ll_recorded).abs() <= 0.01).sum())}")
for tag in ("70.77", "82.1"):
    p = R[f"p_asym_{tag}"]; print(f"    b0 = {tag}: rejections p<0.05: {int((p < 0.05).sum())}; p<0.01: {int((p < 0.01).sum())}; p<0.001: {int((p < 0.001).sum())}; in [0.01, 0.05): {int(((p >= 0.01) & (p < 0.05)).sum())}; non-rejected {int((p >= 0.05).sum())}; median p among rejections {p[p < 0.05].median():.3f}; zero statistics {int((R[f'stat_{tag}'] == 0).sum())}")
print(R[R.name.isin(["SHH4", "AYR1", "YGL007C-A", "ERG6", "EIS1", "SET5", "YLR152C", "STB6", "YGR035C", "PRM5", "LSP1"])][["plate", "pos", "name", "n", "stat_70.77", "p_asym_70.77", "stat_82.1", "p_asym_82.1"]].round(4).to_string(index=False))
