"""S2c of the frozen protocol: my own implementation of the double-sigmoid model, bounded least squares from
60 random starts (seed 20261207) plus the recovered deposited vector. Shares no code with sicegar or Paper III.
Usage: python3 -I a03_python_fits.py <wells_dir> <fits_R.csv> <out candidates.csv>"""
import sys, numpy as np, pandas as pd
from scipy.optimize import least_squares, minimize_scalar
wd, fitsR, outp = sys.argv[1:4]
PN = ["finalAsymptoteIntensityRatio", "maximum", "slope1Param", "midPoint1Param", "slope2Param", "midPointDistanceParam"]
LB = np.array([0, .3, .01, -.52, .01, .04]); UB = np.array([1, 1.5, 180, 1.15, 180, .63])
def sig(z):                                   # 1/(1+exp(-z)), overflow-safe
    return np.where(z >= 0, 1 / (1 + np.exp(-np.abs(z))), np.exp(-np.abs(z)) / (1 + np.exp(-np.abs(z))))
def f0(x, B1, M1, B2, L): return sig(B1 * (x - M1)) * sig(-B2 * (x - (M1 + L)))
def logf0(x, B1, M1, B2, L): return -np.logaddexp(0, -B1 * (x - M1)) - np.logaddexp(0, B2 * (x - (M1 + L)))
def model(x, v):
    A2, Ka, B1, M1, B2, L = v
    r = minimize_scalar(lambda t: -logf0(t, B1, M1, B2, L), bounds=(M1 - 2 * L, M1 + 3 * L), method="bounded", options={"xatol": 1e-10})
    arg = r.x; const = f0(arg, B1, M1, B2, L)
    H = np.where(x > arg, 1.0, np.where(x == arg, 0.5, 0.0))
    g = f0(x, B1, M1, B2, L) * Ka / const
    return H * (g * (1 - A2) + A2 * Ka) + (1 - H) * g
def ll(v, t, y):
    r = y - model(t, v); n = len(r); return -(n / 2) * (np.log(2 * np.pi) + 1 + np.log(np.sum(r ** 2) / n))
idx = pd.read_csv(f"{wd}/index.csv"); fr = pd.read_csv(fitsR); rng = np.random.default_rng(20261207); rows = []
for _, w in idx.iterrows():
    o = pd.read_csv(f"{wd}/{w.wid}_obs.csv"); t = o.time.values / o.time.max(); y = (o.intensity.values - o.intensity.min()) / (o.intensity.max() - o.intensity.min())
    dep = fr[(fr.wid == w.wid) & (fr.tag == "deposited_recovered")].iloc[0][[p + "_N" for p in PN]].values.astype(float)
    starts = [np.clip(dep, LB, UB)] + [LB + (UB - LB) * rng.random(6) for _ in range(60)]
    ends = []
    for s in starts:
        try:
            r = least_squares(lambda v: y - model(t, v), s, bounds=(LB, UB), xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=4000)
            ends.append((ll(r.x, t, y), r.x))
        except Exception as e:
            pass
    ends.sort(key=lambda e: -e[0]); lls = np.array([e[0] for e in ends])
    keep = [ends[0]]
    for e in ends[1:]:                         # up to three distinct end points (distinct = likelihood differs by > 1e-3)
        if len(keep) < 3 and all(abs(e[0] - k[0]) > 1e-3 for k in keep): keep.append(e)
    for rk, (l, v) in enumerate(keep, 1): rows.append(dict(wid=w.wid, rank=rk, ll=l, **{p + "_N": v[i] for i, p in enumerate(PN)}))
    print(f"{w.wid} {w['name']:10s} recorded {w.ll_recorded:8.4f} | deposited-start end {ends and ll(least_squares(lambda v: y - model(t, v), starts[0], bounds=(LB, UB)).x, t, y):8.4f} | best {lls[0]:8.4f} | "
          f"starts within 0.01 of best: {int((lls > lls[0] - 0.01).sum())}/{len(lls)} | starts not above recorded+0.01: {int((lls <= w.ll_recorded + 0.01).sum())}/{len(lls)} | distinct end points kept {len(keep)}", flush=True)
pd.DataFrame(rows).to_csv(outp, index=False)
