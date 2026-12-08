"""How wide is the gap between rounding-level ties and genuine differences from the plate median? python3 -I a16_... <s2csv> <wells>"""
import sys, re, numpy as np, pandas as pd
d, wd = sys.argv[1:3]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); pc = pd.read_csv(f"{d}/Parameter_controls.csv")
a = pd.concat([ps[["Plate", "Position", "Parameter", "Value", "Perturbation"]], pc[["Plate", "Position", "Parameter", "Value", "Perturbation"]]]); a["plate"] = a.Plate.map(norm)
a = a.drop_duplicates(["plate", "Position", "Parameter"]); a = a[~a.Parameter.str.startswith("Perturbation_")].dropna(subset=["Value", "Perturbation"])
a["rel"] = a.Perturbation.abs() / np.maximum(1.0, (a.Value - a.Perturbation).abs())      # |value - median| relative to max(1, |median|)
named = set(pd.read_csv(f"{wd}/index.csv").plate)
for lab, x in [("all 81 plates", a), ("the 17 plates of the 23 wells", a[a.plate.isin(named)])]:
    tie = x[x.rel < 1e-9]; non = x[x.rel >= 1e-9]
    print(f"{lab}: plate x descriptor cells {x.groupby(['plate', 'Parameter']).ngroups}; cells with a rounding-level tie {tie.groupby(['plate', 'Parameter']).ngroups}; "
          f"largest tie {tie.rel.max():.2e} (abs {tie.Perturbation.abs().max():.2e}); smallest genuine difference {non.rel.min():.2e} (abs {non.Perturbation.abs().min():.2e}); exact zeros {int((x.Perturbation == 0).sum())}")
