"""Global validations G1, G2 and export of the 23 named wells. python3 -I a01_... <s2csv> <wells_dir>"""
import sys, re, numpy as np, pandas as pd
d, wd = sys.argv[1], sys.argv[2]
norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm)
# ---- G1
g = ps.groupby(["plate", "Position"])
def hmp(x):
    ok = x.p_value_2t.notna() & x.w.notna()
    return x.w[ok].sum() / (x.w[ok] / x.p_value_2t[ok]).sum()
rec = g.apply(hmp); dep = g.HMP.first(); n18 = g.p_value_2t.apply(lambda s: s.notna().sum())
rel = (rec / dep - 1).abs()
print(f"G1 wells {len(rec)}; with 18 p-values {int((n18 == 18).sum())}; max rel error of HMP = sum(w)/sum(w/p): all {rel.max():.3e}, 18-descriptor wells {rel[n18 == 18].max():.3e}")
print(f"   deposited hits (HMP < 0.01): all {int((dep < 0.01).sum())}; with 18 descriptors {int(((dep < 0.01) & (n18 == 18)).sum())}; non-hits with 18 {int(((dep >= 0.01) & (n18 == 18)).sum())}")
# ---- G2
e2 = (ps.p_value_2t - 2 * np.minimum(ps.p_value, 1 - ps.p_value)).abs().max()
viol = 0
for par, x in ps.dropna(subset=["Perturbation", "p_value"]).groupby("Parameter"):
    x = x.sort_values("Perturbation"); viol += int((np.diff(x.p_value.values) > 1e-12).sum())
k = ps.p_value * 10002 - 1
print(f"G2 max |p2t - 2min(p,1-p)| = {e2:.2e}; monotonicity violations = {viol}; max |p*10002-1 - integer| = {np.nanmax(np.abs(k - np.round(k))):.2e}")
# ---- export
W = [("KO 70","C12","GCN2"),("DAmP 1","E03","PRP43"),("KO Mix 1","H02","VPS21"),("KO 37","F02","ACS1"),("KO 16","F02","CIT2"),("DAmP 8","E07","TRZ1"),
     ("DAmP 9","B05","HSP60"),("DAmP 3","F02","PGK1"),("DAmP 2","B09","PRE8"),("DAmP 1","B12","POL5"),("KO 36","B09","RRT13"),("KO 72","H06","YJR151W-A"),
     ("DAmP 1","D09","HSF1"),("KO 25","B09","ISM1"),("KO 36","E01","ENB1"),("KO 20","B01","YRR1"),("KO 26","C09","YCR101C"),("KO 36","G02","MET5"),
     ("KO 50","D04","RPL31A"),("DAmP 3","C01","ALG1"),("DAmP 10","D03","CSL4"),("DAmP 12","B06","nonhit1"),("DAmP 10","B01","nonhit2")]
pr = pd.read_csv(f"{d}/Autophagy_DNN_predictions.csv"); pr["plate"] = pr.Plate.map(norm)
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm)
gof = pd.read_csv(f"{d}/Goodness_of_fit_measures.csv"); gof["plate"] = gof.Plate.map(norm)
rows = []
for i, (pl, pos, name) in enumerate(W):
    o = pr[(pr.plate == pl) & (pr.Position == pos)].copy()
    o["time"] = o.TimeR.fillna(o.Time) + np.where(o.Phase == "Replenishment", 12.0, 0.0)
    o = o.sort_values("time")
    c = cf[(cf.plate == pl) & (cf.Position == pos)].sort_values("Time")
    gg = gof[(gof.plate == pl) & (gof.Position == pos)]
    s = ps[(ps.plate == pl) & (ps.Position == pos)]
    assert len(o) > 10 and len(c) in (25, 41) and len(gg) == 1 and len(s) == 18, (pl, pos, len(o), len(c), len(gg), len(s))
    wid = f"w{i:02d}"
    o[["time", "P1_30"]].rename(columns={"P1_30": "intensity"}).to_csv(f"{wd}/{wid}_obs.csv", index=False)
    c[["Time", "P1_30_fit"]].to_csv(f"{wd}/{wid}_curve.csv", index=False)
    s[["Parameter", "Value", "Perturbation", "p_value", "p_value_2t", "w", "HMP"]].to_csv(f"{wd}/{wid}_dep.csv", index=False)
    rows.append(dict(wid=wid, plate=pl, pos=pos, name=name, orf=o.ORF.iloc[0], gene=o.Gene.iloc[0], n=len(o), tmax=o.time.max(),
                     ll_recorded=gg.log_likelihood.iloc[0], rmse_recorded=gg.RMSE.iloc[0], hmp_dep=s.HMP.iloc[0], phases=o.Phase.value_counts().to_dict()))
idx = pd.DataFrame(rows); idx.to_csv(f"{wd}/index.csv", index=False)
print(idx[["wid", "plate", "pos", "name", "orf", "gene", "n", "tmax", "ll_recorded", "hmp_dep"]].to_string(index=False))
