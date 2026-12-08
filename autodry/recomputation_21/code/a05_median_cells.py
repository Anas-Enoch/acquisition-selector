"""Per plate x descriptor: is the deposited median reproduced by the median over all deposited wells of the plate?
python3 -I a05_median_cells.py <s2csv> <wells_dir> <out.csv>"""
import sys, re, numpy as np, pandas as pd
d, wd, outp = sys.argv[1:4]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); pc = pd.read_csv(f"{d}/Parameter_controls.csv")
a = pd.concat([ps[["Plate", "Position", "Parameter", "Value", "Perturbation"]], pc[["Plate", "Position", "Parameter", "Value", "Perturbation"]]])
a["plate"] = a.Plate.map(norm); a = a.drop_duplicates(["plate", "Position", "Parameter"])
idx = pd.read_csv(f"{wd}/index.csv"); plates = sorted(idx.plate.unique())
fit15 = [p for p in a.Parameter.unique() if not p.startswith("Perturbation_")]
x = a[a.Parameter.isin(fit15) & a.plate.isin(plates)]
rows = []
for (pl, par), g in x.groupby(["plate", "Parameter"]):
    gg = g.dropna(subset=["Value"]); impl = (gg.Value - gg.Perturbation).dropna()
    rows.append(dict(plate=pl, Parameter=par, n_wells=len(gg), n_na=int(g.Value.isna().sum()), dep_median=impl.median() if len(impl) else np.nan, my_median=gg.Value.median(),
                     diff=abs(impl.median() - gg.Value.median()) if len(impl) else np.nan))
r = pd.DataFrame(rows); r["reproduced"] = r["diff"] < 1e-9; r.to_csv(outp, index=False)
print(r.groupby("plate").agg(cells=("reproduced", "size"), reproduced=("reproduced", "sum"), n_wells=("n_wells", "max"), n_wells_min=("n_wells", "min"), maxdiff=("diff", "max")).to_string())
print(r[~r.reproduced].to_string())
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm); cf = cf[cf.plate.isin(plates)]
med = cf.groupby(["plate", "Time"]).P1_30_fit.median().rename("med"); z = cf.join(med, on=["plate", "Time"]); z["dd"] = z.P1_30_fit - z.med
dep = a[a.Parameter.str.startswith("Perturbation_")].set_index(["plate", "Position", "Parameter"]).Value
print("\nthree perturbation means, per plate (all deposited wells with a curve):")
for pl in plates:
    zz = z[z.plate == pl]; o = []
    for nm, sel in [("Perturbation_starvation", zz.Time < 12), ("Perturbation_replenishment", zz.Time >= 12), ("Perturbation_overall", zz.Time > -1)]:
        m = zz[sel].groupby("Position").dd.mean()
        e = pd.Series({pos: abs(dep.get((pl, pos, nm), np.nan) - v) for pos, v in m.items()}).dropna(); o.append(f"{nm.split('_')[1][:5]} max {e.max():.2e} (n {len(e)})")
    print(f"  {pl:9s} wells {zz.Position.nunique():3d}, 25-point wells {int((zz.groupby('Position').size() == 25).sum()):2d} | " + " | ".join(o))
