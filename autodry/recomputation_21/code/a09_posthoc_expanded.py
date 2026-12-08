"""POST HOC, not in the frozen protocol. The manuscript's 'expanded' sensitivity interval, implemented from its Methods text only
(each plate median varied between the second observed plate values on either side of the deposited median; each weight within
+-25/5759, non-negative; null bracket, medians and weights propagated jointly), then applied with the three perturbation means
(a) held at deposited p, as in Paper III, to validate my reading against Table 2, and (b) recomputed from the improved curve.
python3 -I a09_posthoc_expanded.py <s2csv> <wells> <fits.csv> <curves.csv> <out.csv>"""
import sys, importlib.util, numpy as np, pandas as pd
d, wd, fp, cp, outp = sys.argv[1:6]
sys.argv = [sys.argv[0], d, wd, fp, cp, "/tmp/_a09_scratch"]; import os; os.makedirs("/tmp/_a09_scratch", exist_ok=True)
import io, contextlib
spec = importlib.util.spec_from_file_location("s", "/home/claude/p3/code/a06_score.py"); s = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(s)          # reuse loaders, null bracket and score(); its printout is suppressed
F15, P3, ALL, W, idx = s.F15, s.P3, s.ALL, s.W, s.idx; DEL = 25 / 5759
T2 = dict(GCN2=(.01077, .02293), PRP43=(.01131, .02276), VPS21=(.01292, .01900), ACS1=(.01795, .02366), CIT2=(.02130, .02975), TRZ1=(.02158, .04593), HSP60=(.02645, .06652),
          PGK1=(.02852, .06687), PRE8=(.03205, .06255), POL5=(.03857, .07361), RRT13=(.04722, .07529), **{"YJR151W-A": (.05639, .08650)}, HSF1=(.06671, .12658), ISM1=(.06928, .13905),
          ENB1=(.17463, .24992), YRR1=(.17951, .21810), YCR101C=(.25031, .29275), MET5=(.31781, .44687), RPL31A=(.50864, .60554), ALG1=(.00675, .02052), CSL4=(.00965, .02850))
def wfrac(q, lohi):                                   # extremise sum(w)/sum(w/q) over the weight box (Dinkelbach-type bisection)
    ks = list(q); wl = np.array([max(0.0, W[k] - DEL) for k in ks]); wh = np.array([W[k] + DEL for k in ks]); qq = np.array([q[k] for k in ks])
    a, b = qq.min(), qq.max()
    for _ in range(200):
        lam = (a + b) / 2; c = 1 - lam / qq
        val = np.sum(np.where(c > 0, wh, wl) * c) if lohi == "hi" else np.sum(np.where(c > 0, wl, wh) * c)
        if val >= 0: a = lam
        else: b = lam
    return (a + b) / 2
def expanded(w, desc, curve, three, own):
    st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); qlo, qhi = {}, {}
    for k in F15:
        med = dep.Value[k] - dep.Perturbation[k]; col = st["v"][k].dropna().copy()
        if own == "refit": col.loc[w.pos] = desc[k]
        below = np.sort(col[col < med - 1e-12].values)[::-1]; above = np.sort(col[col > med + 1e-12].values)
        mlo = below[1] if len(below) > 1 else (below[0] if len(below) else med); mhi = above[1] if len(above) > 1 else (above[0] if len(above) else med)
        xlo, xhi = desc[k] - mhi, desc[k] - mlo                                     # perturbation range
        plo = s.bracket(k, xhi)[0]; phi = s.bracket(k, xlo)[1]; qlo[k], qhi[k] = s.q_int(plo, phi)
    base = s.score(w, desc, curve, three=three)                                     # the three means: deposited p, or recomputed point bracket
    for k in P3: qlo[k], qhi[k] = base["q"][k]
    return wfrac(qlo, "lo"), wfrac(qhi, "hi")
rows = []
for w in idx.itertuples():
    bd, bc, bf = s.get(w.wid, s.best[w.wid])
    r = dict(wid=w.wid, name=w.name)
    for own in ("deposited", "refit"):
        lo, hi = expanded(w, bd, bc, "deposited_p", own); r[f"held_{own}_lo"], r[f"held_{own}_hi"] = lo, hi
    lo, hi = expanded(w, bd, bc, "recomputed", "deposited"); r["recomp_lo"], r["recomp_hi"] = lo, hi
    if w.name in T2: r["T2_lo"], r["T2_hi"] = T2[w.name]
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv(outp, index=False); pd.set_option("display.width", 250)
print(R.to_string(index=False, float_format=lambda x: f"{x:.5f}"))
h = R.dropna(subset=["T2_lo"])
for own in ("deposited", "refit"):
    ok = ((h[f"held_{own}_lo"].round(5) - h.T2_lo).abs() < 1.5e-5) & ((h[f"held_{own}_hi"].round(5) - h.T2_hi).abs() < 1.5e-5)
    print(f"my reading (own value in plate column = {own}) reproduces Table 2's expanded interval to printed precision in {int(ok.sum())} of {len(h)} wells; "
          f"max relative deviation lo {((h[f'held_{own}_lo'] / h.T2_lo) - 1).abs().max():.3%}, hi {((h[f'held_{own}_hi'] / h.T2_hi) - 1).abs().max():.3%}")
print("expanded with the three perturbation means recomputed: lower end < 0.01 in:", list(h[h.recomp_lo < 0.01].name), "| lowest five:", h.sort_values("recomp_lo")[["name", "recomp_lo"]].head(5).round(5).values.tolist())
