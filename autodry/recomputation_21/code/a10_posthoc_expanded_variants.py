"""POST HOC. Which reading of the Methods sentence on the expanded interval reproduces Table 2? Variants of the plate column used for
'observed values' and of the tie rule. Three perturbation means held at deposited p (Paper III rule) throughout.
python3 -I a10_... <s2csv> <wells> <fits.csv> <curves.csv>"""
import sys, importlib.util, io, contextlib, itertools, re, numpy as np, pandas as pd
spec = importlib.util.spec_from_file_location("e", "/home/claude/p3/code/a09_posthoc_expanded.py"); e = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch/x.csv"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(e)
s, T2, idx, F15, P3, wd = e.s, e.T2, e.idx, e.F15, e.P3, sys.argv[2]
norm = lambda x: re.sub(r"\s+", " ", str(x)).strip()
ps = pd.read_csv(f"{sys.argv[1]}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm)
LIB = {pl: g.pivot(index="Position", columns="Parameter", values="Value") for pl, g in ps[ps.Parameter.isin(F15)].groupby("plate")}
def run(col_src, tie, nth, own):
    out = {}
    for w in idx.itertuples():
        if w.name not in T2: continue
        st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); bd, bc, bf = s.get(w.wid, s.best[w.wid]); qlo, qhi = {}, {}
        for k in F15:
            med = dep.Value[k] - dep.Perturbation[k]; col = (st["v"][k] if col_src == "lib+ctrl" else LIB[w.plate][k]).dropna().copy()
            if own == "refit": col.loc[w.pos] = bd[k]
            if own == "exclude": col = col.drop(w.pos)
            if tie == "strict": below = np.sort(col[col < med - 1e-12].values)[::-1]; above = np.sort(col[col > med + 1e-12].values)
            else: below = np.sort(col[col <= med + 1e-12].values)[::-1]; above = np.sort(col[col >= med - 1e-12].values)
            pick = lambda a: a[nth] if len(a) > nth else (a[len(a) - 1] if len(a) else med)
            mlo, mhi = pick(below), pick(above)
            plo = s.bracket(k, bd[k] - mlo)[0]; phi = s.bracket(k, bd[k] - mhi)[1]; qlo[k], qhi[k] = s.q_int(plo, phi)
        for k in P3: qlo[k] = qhi[k] = dep.p_value_2t[k]
        out[w.name] = (e.wfrac(qlo, "lo"), e.wfrac(qhi, "hi"))
    return out
best = None
for col_src, tie, nth, own in itertools.product(["lib+ctrl", "lib"], ["strict", "nonstrict"], [0, 1, 2], ["deposited", "refit", "exclude"]):
    o = run(col_src, tie, nth, own); ok = [n for n in T2 if abs(round(o[n][0], 5) - T2[n][0]) < 1.5e-5 and abs(round(o[n][1], 5) - T2[n][1]) < 1.5e-5]
    oklo = sum(abs(round(o[n][0], 5) - T2[n][0]) < 1.5e-5 for n in T2)
    print(f"column {col_src:8s} tie {tie:9s} nth {nth + 1} own {own:9s}: both ends match in {len(ok):2d}/21, lower end in {oklo:2d}/21 | PRP43 {o['PRP43'][0]:.5f}-{o['PRP43'][1]:.5f} VPS21 {o['VPS21'][0]:.5f}-{o['VPS21'][1]:.5f}")
    if best is None or len(ok) > best[0]: best = (len(ok), (col_src, tie, nth, own), o, ok)
print("\nbest variant:", best[1], "matches", best[0], "| unmatched:", {n: (round(best[2][n][0], 5), round(best[2][n][1], 5), T2[n]) for n in T2 if n not in best[3]})
