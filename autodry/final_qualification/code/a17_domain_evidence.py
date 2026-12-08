"""Protocol 2, A1 (E1, E2): does the deposit support the size of the Methods' median range?
python3 -I a17_domain_evidence.py <s2csv> <out.csv>"""
import sys, re, numpy as np, pandas as pd
d, outp = sys.argv[1:3]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); pc = pd.read_csv(f"{d}/Parameter_controls.csv")
a = pd.concat([ps[["Plate", "Position", "Parameter", "Value", "Perturbation"]], pc[["Plate", "Position", "Parameter", "Value", "Perturbation"]]]); a["plate"] = a.Plate.map(norm)
a = a.drop_duplicates(["plate", "Position", "Parameter"]); f15 = a[~a.Parameter.str.startswith("Perturbation_")].dropna(subset=["Value", "Perturbation"])
rows = []
for (pl, par), g in f15.groupby(["plate", "Parameter"]):
    v = np.sort(g.Value.values); dep = float(np.median((g.Value - g.Perturbation).values)); mine = float(np.median(v)); tol = 1e-9 * max(1.0, abs(mine))
    below = v[v < mine - tol][::-1]; above = v[v > mine + tol]; pick = lambda z, j: z[j] if len(z) > j else (z[-1] if len(z) else mine)
    r = dict(plate=pl, Parameter=par, n=len(v), dep_median=dep, my_median=mine, reproduced=abs(dep - mine) <= tol)
    for j in (0, 1, 2, 3, 5, 9): r[f"in_{j + 1}"] = pick(below, j) - tol <= dep <= pick(above, j) + tol
    r["rank_disp"] = (np.sum(v < dep - tol) - np.sum(v > dep + tol)) / 2.0          # displacement of the deposited median, in order statistics
    r["half_width_2nd"] = (pick(above, 1) - pick(below, 1)) / 2; r["abs_disp"] = abs(dep - mine); rows.append(r)
R = pd.DataFrame(rows); R.to_csv(outp, index=False); nr = R[~R.reproduced]
print(f"E1. cells {len(R)}; reproduced {int(R.reproduced.sum())}; not reproduced {len(nr)} on {nr.plate.nunique()} plates (of {R.plate.nunique()})")
for j in (1, 2, 3, 4, 6, 10): print(f"    deposited median inside [{j}th below, {j}th above] of the deposited-well median: {int(nr[f'in_{j}'].sum())} of {len(nr)} = {nr[f'in_{j}'].mean():.1%}")
print("    |rank displacement| of the deposited median among deposited wells (order statistics): quantiles", nr.rank_disp.abs().quantile([.5, .75, .9, .95, 1]).round(1).to_dict())
print("    displacement / half-width of the second-value interval: quantiles", (nr.abs_disp / nr.half_width_2nd).quantile([.5, .75, .9, .95, 1]).round(2).to_dict())
pp = nr.groupby("plate").agg(cells=("in_2", "size"), inside2=("in_2", "sum"), n=("n", "first"), max_rank=("rank_disp", lambda s: s.abs().max()))
print(pp.to_string())
# E2: the three perturbation means
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm)
dep3 = a[a.Parameter.str.startswith("Perturbation_")].set_index(["plate", "Position", "Parameter"]).Value; out = []
for pl, g in cf.groupby("plate"):
    c = g.pivot(index="Position", columns="Time", values="P1_30_fit"); c = c.dropna(axis=0, how="any") if c.isna().any().any() and (c.notna().sum(axis=1) == c.shape[1]).any() else c
    t = c.columns.values.astype(float); X = c.values; med = np.nanmedian(X, axis=0); srt = np.sort(X, axis=0); n = X.shape[0]
    lo2 = np.array([(lambda z: z[1] if len(z) > 1 else (z[0] if len(z) else med[j]))(srt[:, j][srt[:, j] < med[j] - 1e-9][::-1]) for j in range(len(t))])
    hi2 = np.array([(lambda z: z[1] if len(z) > 1 else (z[0] if len(z) else med[j]))(srt[:, j][srt[:, j] > med[j] + 1e-9]) for j in range(len(t))])
    for nm, sel in [("Perturbation_starvation", t < 12), ("Perturbation_replenishment", t >= 12), ("Perturbation_overall", t > -1)]:
        if sel.sum() == 0: continue
        mine = np.nanmean(X[:, sel] - med[sel], axis=1); dv = np.array([dep3.get((pl, pos, nm), np.nan) for pos in c.index]); e = dv - mine; ok = ~np.isnan(e)
        if ok.sum(): out.append(dict(plate=pl, Parameter=nm, n=n, shift=float(np.nanmedian(e)), max_abs=float(np.nanmax(np.abs(e))), hw_up=float(np.mean(hi2[sel] - med[sel])), hw_dn=float(np.mean(med[sel] - lo2[sel]))))
O = pd.DataFrame(out); O["reproduced"] = O.max_abs < 1e-8; O["inside"] = (O["shift"] <= O.hw_dn + 1e-9) & (-O["shift"] <= O.hw_up + 1e-9)   # deposited = C - m_dep, so m_dep - m_mine = -shift
nr3 = O[~O.reproduced]
print(f"\nE2. plate x perturbation-mean cells {len(O)}; reproduced {int(O.reproduced.sum())}; not reproduced {len(nr3)} on {nr3.plate.nunique()} plates")
print(f"    implied shift of the plate-median curve mean inside the mean second-value band: {int(nr3.inside.sum())} of {len(nr3)} = {nr3.inside.mean():.1%}")
print("    |shift| (pp) quantiles", nr3["shift"].abs().quantile([.5, .9, 1]).round(3).to_dict(), "| band half-widths (pp) median up", round(nr3.hw_up.median(), 3), "down", round(nr3.hw_dn.median(), 3))
print("    ratio |shift| / relevant half-width quantiles", (nr3["shift"].abs() / np.where(nr3["shift"] > 0, nr3.hw_dn, nr3.hw_up)).quantile([.5, .9, .95, 1]).round(2).to_dict())
O.to_csv(outp.replace(".csv", "_three_means.csv"), index=False)
