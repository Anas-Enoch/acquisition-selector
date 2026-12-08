import pandas as pd, sys, re
d = sys.argv[1]
ps = pd.read_csv(f"{d}/Parameter_statistics.csv", dtype=str)
print("Parameter names:", list(ps.Parameter.unique()))
print("plates (stats):", sorted(ps.Plate.unique(), key=lambda s: (re.sub(r"\d+", "", s), int(re.findall(r"\d+", s)[-1])))[:12], "... n =", ps.Plate.nunique())
w = ps.groupby("Parameter").w.nunique(); print("distinct w per parameter:", dict(w))
print("w values:", ps.groupby("Parameter").w.first().astype(float).round(5).to_dict(), "sum", ps.groupby("Parameter").w.first().astype(float).sum())
pc = pd.read_csv(f"{d}/Parameter_controls.csv", dtype=str); print("controls: rows", len(pc), "genes", pc.Gene.value_counts().to_dict() if 'Gene' in pc else None, "plates", pc.Plate.nunique())
print(pc.head(3).to_string())
pr = pd.read_csv(f"{d}/Autophagy_DNN_predictions.csv", dtype=str)
print("pred columns:", list(pr.columns)); print("Phase:", pr.Phase.value_counts().to_dict(), "| Plate_controls:", pr.Plate_controls.value_counts(dropna=False).to_dict(), "| Type:", pr.Type.value_counts().to_dict())
print("TimeR missing:", pr.TimeR.isna().sum(), "of", len(pr))
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv", dtype=str); print("curvefit wells:", cf.groupby(['Plate','Position']).ngroups, "times per well:", cf.groupby(['Plate','Position']).size().value_counts().to_dict(), "Type:", cf.Type.value_counts().to_dict())
g = pd.read_csv(f"{d}/Goodness_of_fit_measures.csv", dtype=str); print("GOF wells:", len(g), g.Type.value_counts().to_dict())
