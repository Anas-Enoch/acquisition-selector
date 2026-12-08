"""Can the deposited plate medians be reproduced from the deposit? python3 -I a04_median_probe.py <s2csv>"""
import sys, re, numpy as np, pandas as pd
d = sys.argv[1]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm); ps["src"] = "lib"
pc = pd.read_csv(f"{d}/Parameter_controls.csv"); pc["plate"] = pc.Plate.map(norm); pc["src"] = "ctrl"
print("controls sheet: wells", pc.groupby(["plate", "Position"]).ngroups, "| ORFs", pc.ORF.value_counts().head(5).to_dict(), "| plates", pc.plate.nunique(), "| library plates", ps.plate.nunique())
print("wells in both sheets:", len(set(zip(ps.plate, ps.Position)) & set(zip(pc.plate, pc.Position))))
fit15 = [p for p in ps.Parameter.unique() if not p.startswith("Perturbation_")]
a = pd.concat([ps[["plate", "Position", "Parameter", "Value", "Perturbation", "src"]], pc[["plate", "Position", "Parameter", "Value", "Perturbation", "src"]]])
dd = a.groupby(["plate", "Position", "Parameter"]).Value.agg(lambda s: s.max() - s.min()); print(f"wells present in both sheets: max disagreement of Value {dd.max():.2e}")
a = a.drop_duplicates(["plate", "Position", "Parameter"])
a["impl"] = a.Value - a.Perturbation
x = a[a.Parameter.isin(fit15)].dropna(subset=["Value", "Perturbation"])
sp = x.groupby(["plate", "Parameter"]).impl.agg(lambda s: s.max() - s.min())
print(f"implied median (Value - Perturbation) constant within plate x descriptor: max spread {sp.max():.2e} over {len(sp)} cells")
impl = x.groupby(["plate", "Parameter"]).impl.median()
for lab, sub in [("library wells only", x[x.src == "lib"]), ("library + control wells", x), ("control wells only", x[x.src == "ctrl"])]:
    m = sub.groupby(["plate", "Parameter"]).Value.median(); j = pd.concat([impl, m], axis=1, keys=["impl", "m"]).dropna()
    e = (j.impl - j.m).abs(); print(f"  median of Value over {lab:24s}: cells {len(j)}, exact (<1e-9) {int((e < 1e-9).sum())}, max abs diff {e.max():.3g}")
# curve route: the three perturbation means
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm)
print("curve sheet: wells", cf.groupby(["plate", "Position"]).ngroups, "| Types", cf.Type.value_counts().to_dict() if "Type" in cf else "-", "| Plate_controls", cf.Plate_controls.value_counts(dropna=False).to_dict())
key = set(zip(ps.plate, ps.Position)); keyc = set(zip(pc.plate, pc.Position)); cf["inlib"] = [k in key for k in zip(cf.plate, cf.Position)]; cf["inctrl"] = [k in keyc for k in zip(cf.plate, cf.Position)]
wl = cf.groupby(["plate", "Position"]).agg(n=("Time", "size"), inlib=("inlib", "first"), inctrl=("inctrl", "first"), typ=("Type", "first"))
print(pd.crosstab([wl.inlib, wl.inctrl], wl.typ).to_string()); print("grid lengths:", wl.n.value_counts().to_dict())
dep = a[a.Parameter.str.startswith("Perturbation_")].set_index(["plate", "Position", "Parameter"]).Value
def pert(sub, lab):
    med = sub.groupby(["plate", "Time"]).P1_30_fit.median().rename("med"); z = cf.join(med, on=["plate", "Time"]); z["d"] = z.P1_30_fit - z.med
    out = {}
    for nm, sel in [("Perturbation_starvation", z.Time < 12), ("Perturbation_replenishment", z.Time >= 12), ("Perturbation_overall", z.Time >= -1)]:
        out[nm] = z[sel].groupby(["plate", "Position"]).d.mean()
    r = pd.concat(out, names=["Parameter"]).reorder_levels([1, 2, 0]); j = pd.concat([dep, r], axis=1, keys=["dep", "r"]).dropna(); e = (j.dep - j.r).abs()
    print(f"  plate-median curve over {lab:28s}: rows {len(j)}, exact (<1e-8) {int((e < 1e-8).sum())}, <=0.02 {int((e <= 0.02).sum())}, max abs diff {e.max():.3g}, median {e.median():.3g}")
    return e
for lab, sub in [("all wells with a curve", cf), ("library wells", cf[cf.inlib]), ("library + control wells", cf[cf.inlib | cf.inctrl]), ("control wells", cf[cf.inctrl]), ("Plate_controls == '+'", cf[cf.Plate_controls == "+"])]:
    if len(sub): e = pert(sub, lab)
