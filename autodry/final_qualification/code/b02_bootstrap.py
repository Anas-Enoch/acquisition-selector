"""Protocol 2, B4: per-well parametric bootstrap of the likelihood-ratio statistic, following the Methods paragraph of v0.9.
python3 -I b02_bootstrap.py <s2csv> <outB> <b0> <shard> <nshards>"""
import sys, re, os, time, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/p3/code"); import fastmodel as fm
d, od, b0, shard, nsh = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); norm = lambda s: re.sub(r"\s+", " ", str(s)).strip(); B = 999
L = pd.read_csv(f"{od}/lr_asymptotic.csv"); pr = pd.read_csv(f"{d}/Autophagy_DNN_predictions.csv", usecols=["Plate", "Position", "Phase", "Time", "TimeR", "P1_30"]); pr["plate"] = pr.Plate.map(norm)
pr["time"] = pr.TimeR.fillna(pr.Time) + np.where(pr.Phase == "Replenishment", 12.0, 0.0)
ub0 = fm.UB180.copy(); ub0[4] = b0; outp = f"{od}/bootstrap_{b0}_shard{shard}.csv"; done = set(pd.read_csv(outp).key) if os.path.exists(outp) else set()
def proc(t, y, rng):
    n = len(y); alt = [fm.fit(t, y, s0, fm.LB, fm.UB5000) for s0 in [fm.rstart(rng, fm.UB5000) for _ in range(6)] + fm.FIXED]; alt.sort(key=lambda z: z[1])
    nul = [fm.fit(t, y, s0, fm.LB, ub0) for s0 in [fm.rstart(rng, ub0) for _ in range(4)] + fm.FIXED + [np.minimum(z[0], ub0) for z in alt[:3]]]; nul.sort(key=lambda z: z[1])
    ref = fm.fit(t, y, nul[0][0], fm.LB, fm.UB5000); rss1 = min(alt[0][1], ref[1]); rss0 = nul[0][1]
    return max(n * np.log(rss0 / rss1), 0.0), nul[0][0], rss0
for i, r in enumerate(L.itertuples()):
    key = f"{r.plate}|{r.pos}"
    if i % nsh != shard or key in done: continue
    t0 = time.time(); o = pr[(pr.plate == r.plate) & (pr.Position == r.pos)].sort_values("time"); t = (o.time.values / o.time.max()).astype(float)
    y = ((o.P1_30.values - o.P1_30.min()) / (o.P1_30.max() - o.P1_30.min())).astype(float); n = len(y)
    stat, th0, rss0 = proc(t, y, np.random.default_rng([20261207, i, int(round(b0 * 100)), 0])); mu = fm.model(t, th0); sd = np.sqrt(rss0 / (n - 6)); sims = np.empty(B)
    for b in range(B):
        rng = np.random.default_rng([20261207, i, int(round(b0 * 100)), b + 1]); ys = mu + sd * rng.standard_normal(n); ys = (ys - ys.min()) / (ys.max() - ys.min()); sims[b] = proc(t, ys, rng)[0]
    k = int((sims >= stat).sum()); p = (1 + k) / (B + 1)
    row = dict(key=key, plate=r.plate, pos=r.pos, name=r.name, n=n, b0=b0, stat_proc=stat, stat_deep=getattr(r, f"_{list(L.columns).index(f'stat_{sys.argv[3]}') + 1}") if False else L.loc[i, f"stat_{sys.argv[3]}"],
               p_asym=L.loc[i, f"p_asym_{sys.argv[3]}"], k_ge=k, p_boot=p, sim_zero=int((sims == 0).sum()), sim_q95=float(np.quantile(sims, .95)), secs=round(time.time() - t0, 1))
    pd.DataFrame([row]).to_csv(outp, mode="a", header=not os.path.exists(outp), index=False); print(row, flush=True)
