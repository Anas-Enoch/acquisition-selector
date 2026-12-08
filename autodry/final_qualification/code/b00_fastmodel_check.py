"""Check the compiled model against model_py.py and time one fit. python3 -I b00_... <wells>"""
import sys, time, importlib.util, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/p3/code"); import fastmodel as fm
spec = importlib.util.spec_from_file_location("m", "/home/claude/p3/code/model_py.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rng = np.random.default_rng(1); t = np.linspace(0, 1, 20); worst = 0
for _ in range(3000):
    v = fm.rstart(rng, fm.UB5000 if rng.random() < .5 else fm.UB180); worst = max(worst, float(np.max(np.abs(fm.model(t, v) - m.model(t, v)))))
print("max |compiled - reference| over 3000 random vectors:", worst)
o = pd.read_csv(f"{sys.argv[1]}/w00_obs.csv"); tt = o.time.values / o.time.max(); y = (o.intensity.values - o.intensity.min()) / (o.intensity.max() - o.intensity.min())
fm.fit(tt, y, fm.FIXED[0], fm.LB, fm.UB180); t0 = time.time(); res = []
for i in range(200): x, rss = fm.fit(tt, y, fm.rstart(rng, fm.UB5000), fm.LB, fm.UB5000); res.append(rss)
dt = (time.time() - t0) / 200; n = len(y); ll = lambda r: -(n / 2) * (np.log(2 * np.pi) + 1 + np.log(r / n))
print(f"time per fit {dt * 1000:.1f} ms; best ll over 200 starts with B2 <= 5000: {ll(min(res)):.4f}; with B2 <= 180:", f"{ll(min(fm.fit(tt, y, fm.rstart(rng, fm.UB180), fm.LB, fm.UB180)[1] for _ in range(60))):.4f}", "(first protocol: 51.3891)")
print("share of the 200 relaxed starts within 0.01 l-units of the best:", np.mean([ll(r) > ll(min(res)) - 0.01 for r in res]))
