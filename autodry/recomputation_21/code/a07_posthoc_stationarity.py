"""POST HOC, not in the frozen protocol. Are the deposited vectors stationary points of the published bound-constrained objective?
(1) scaled projected gradient at the recovered deposited vector; (2) best likelihood reachable with every bound-active parameter held
on its bound (optimum on the face), started from the deposited vector; (3) tabulation of sicegar's behaviour from exact and nudged starts
and of the five reruns of the authors' call, with the call each yields.
python3 -I a07_posthoc_stationarity.py <wells> <fits_with_python.csv> <all_candidates_scored.csv> <out.csv>"""
import sys, importlib.util, numpy as np, pandas as pd
from scipy.optimize import least_squares
wd, fp, cp, outp = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("m", "/home/claude/p3/code/model_py.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LB, UB, PN = m.LB, m.UB, m.PN; idx = pd.read_csv(f"{wd}/index.csv"); f = pd.read_csv(fp); c = pd.read_csv(cp); rows = []
for w in idx.itertuples():
    o = pd.read_csv(f"{wd}/{w.wid}_obs.csv"); t = o.time.values / o.time.max(); y = (o.intensity.values - o.intensity.min()) / (o.intensity.max() - o.intensity.min())
    v = f[(f.wid == w.wid) & (f.tag == "deposited_recovered")].iloc[0][[p + "_N" for p in PN]].values.astype(float); v = np.clip(v, LB, UB)
    rss = lambda u: float(np.sum((y - m.model(t, u)) ** 2)); R0 = rss(v); s = UB - LB
    act_hi = np.abs(v - UB) < 1e-6 * s; act_lo = np.abs(v - LB) < 1e-6 * s; g = np.zeros(6)
    for i in range(6):                                   # one-sided inward differences on active bounds, central elsewhere; scaled by the box width
        h = 1e-6 * s[i]; e = np.zeros(6); e[i] = h
        if act_hi[i]: g[i] = (R0 - rss(v - e)) / h * s[i]
        elif act_lo[i]: g[i] = (rss(v + e) - R0) / h * s[i]
        else: g[i] = (rss(v + e) - rss(v - e)) / (2 * h) * s[i]
    pg = g.copy(); pg[act_hi & (g < 0)] = 0; pg[act_lo & (g > 0)] = 0          # descent blocked by the bound -> not a violation
    free = ~(act_hi | act_lo)
    def res(u): z = v.copy(); z[free] = u; return y - m.model(t, z)
    r = least_squares(res, v[free], bounds=(LB[free], UB[free]), xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=4000); z = v.copy(); z[free] = r.x
    g_ = f[f.wid == w.wid]; cc = c[c.wid == w.wid].set_index("tag")
    ll = lambda tag_prefix: g_[g_.tag.str.startswith(tag_prefix)].ll
    au = cc[cc.index.str.startswith("authors_call")]
    rows.append(dict(wid=w.wid, name=w.name, active=",".join([PN[i] + "=hi" for i in range(6) if act_hi[i]] + [PN[i] + "=lo" for i in range(6) if act_lo[i]]) or "-",
                     rel_proj_grad=float(np.linalg.norm(pg) / R0), dll_on_face=m.ll(z, t, y) - m.ll(v, t, y), dll_best=g_[~g_.tag.str.startswith("posthoc")].ll.max() - w.ll_recorded,
                     sicegar_exact=ll("sicegar_from_deposited").max() - w.ll_recorded,
                     nudged_1e6=" ".join(f"{x - w.ll_recorded:+.2f}" for x in ll("posthoc_perturbed_1e-06")), nudged_1e4=" ".join(f"{x - w.ll_recorded:+.2f}" for x in ll("posthoc_perturbed_0.0001")),
                     nudged_1e2=" ".join(f"{x - w.ll_recorded:+.2f}" for x in ll("posthoc_perturbed_0.01")),
                     authors_dll=" ".join(f"{x:+.2f}" for x in au.d_ll), authors_calls=" ".join({"LOSS": "N", "STILL HIT": "H", "UNRESOLVED": "?"}[x] for x in au.call),
                     authors_improved=int((au.d_ll > 0.01).sum()), authors_nonhit=int((au.call == "LOSS").sum())))
T = pd.DataFrame(rows); T.to_csv(outp, index=False); pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 60)
print(T[["wid", "name", "active", "rel_proj_grad", "dll_on_face", "dll_best", "sicegar_exact"]].to_string(index=False, float_format=lambda x: f"{x:.4g}"))
print(T[["wid", "name", "nudged_1e6", "nudged_1e4", "nudged_1e2"]].to_string(index=False))
print(T[["wid", "name", "authors_dll", "authors_calls", "authors_improved", "authors_nonhit"]].to_string(index=False))
h = T.iloc[:21]
print("\nhits (21): sicegar from the exact recovered vector stays within 0.01 of the recorded likelihood in", int((h.sicegar_exact.abs() <= 0.01).sum()), "wells")
print("hits (21): deposited vector improvable with active bounds held (gain on the face > 0.01) in", int((h.dll_on_face > 0.01).sum()), "wells")
print("hits (21): authors' call improved in 5/5 reruns:", int((h.authors_improved == 5).sum()), "| in 1-4:", int(h.authors_improved.between(1, 4).sum()), "| in 0:", int((h.authors_improved == 0).sum()))
print("hits (21): reruns of the authors' call scored non-hit:", int(h.authors_nonhit.sum()), "of", 5 * len(h))
