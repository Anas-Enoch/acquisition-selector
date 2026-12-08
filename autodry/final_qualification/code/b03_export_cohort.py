"""Export the 52 cohort wells (observations, deposited curve, deposited descriptor rows). python3 -I b03_... <s2csv> <outB> <wellsB>"""
import sys, re, numpy as np, pandas as pd
d, od, wd = sys.argv[1:4]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip(); L = pd.read_csv(f"{od}/lr_asymptotic.csv")
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm); cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm)
pr = pd.read_csv(f"{d}/Autophagy_DNN_predictions.csv", usecols=["Plate", "Position", "Phase", "Time", "TimeR", "P1_30"]); pr["plate"] = pr.Plate.map(norm); pr["time"] = pr.TimeR.fillna(pr.Time) + np.where(pr.Phase == "Replenishment", 12.0, 0.0)
rows = []
for i, r in enumerate(L.itertuples()):
    wid = f"c{i:02d}"; o = pr[(pr.plate == r.plate) & (pr.Position == r.pos)].sort_values("time"); o[["time", "P1_30"]].rename(columns={"P1_30": "intensity"}).to_csv(f"{wd}/{wid}_obs.csv", index=False)
    cf[(cf.plate == r.plate) & (cf.Position == r.pos)].sort_values("Time")[["Time", "P1_30_fit"]].to_csv(f"{wd}/{wid}_curve.csv", index=False)
    ps[(ps.plate == r.plate) & (ps.Position == r.pos)][["Parameter", "Value", "Perturbation", "p_value", "p_value_2t", "w", "HMP"]].to_csv(f"{wd}/{wid}_dep.csv", index=False)
    rows.append(dict(wid=wid, plate=r.plate, pos=r.pos, name=r.name, n=r.n, hmp_dep=r.hmp_dep, **{f"th0_70.77_{j}": getattr(r, f"_{list(L.columns).index(f'th0_70.77_{j}') + 1}") for j in range(6)},
                     **{f"th0_82.1_{j}": getattr(r, f"_{list(L.columns).index(f'th0_82.1_{j}') + 1}") for j in range(6)}))
pd.DataFrame(rows).to_csv(f"{wd}/index.csv", index=False); print(len(rows), "wells exported")
