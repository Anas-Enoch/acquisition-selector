"""POST HOC. Sign of the objective's slope along each bound-active parameter at the recovered deposited vector.
python3 -I a08_... <wells> <fits_with_python.csv>"""
import sys, importlib.util, numpy as np, pandas as pd
wd, fp = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("m", "/home/claude/p3/code/model_py.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LB, UB, PN = m.LB, m.UB, m.PN; idx = pd.read_csv(f"{wd}/index.csv"); f = pd.read_csv(fp)
print("ll change when a bound-active parameter is moved INWARD by a fraction of its box (others fixed); negative = moving inward is worse = bound genuinely active")
for w in idx.itertuples():
    o = pd.read_csv(f"{wd}/{w.wid}_obs.csv"); t = o.time.values / o.time.max(); y = (o.intensity.values - o.intensity.min()) / (o.intensity.max() - o.intensity.min())
    v = np.clip(f[(f.wid == w.wid) & (f.tag == "deposited_recovered")].iloc[0][[p + "_N" for p in PN]].values.astype(float), LB, UB); s = UB - LB; l0 = m.ll(v, t, y); out = []
    for i in range(6):
        hi = abs(v[i] - UB[i]) < 1e-6 * s[i]; lo = abs(v[i] - LB[i]) < 1e-6 * s[i]
        if hi or lo:
            d = []
            for fr in (1e-6, 1e-4, 1e-2):
                u = v.copy(); u[i] += (-1 if hi else 1) * fr * s[i]; d.append(m.ll(u, t, y) - l0)
            out.append(f"{PN[i]}[{'hi' if hi else 'lo'}]: " + " ".join(f"{x:+.2e}" for x in d))
    print(f"{w.wid} {w.name:10s} " + " | ".join(out))
