"""POST HOC. Hypothesis: Table 2's expanded intervals compare plate values with the implied median (Value - Perturbation) without a
tolerance, so on plates where the median is itself an observed value the 'second value on either side' depends on rounding error.
python3 -I a11_... <s2csv> <wells> <fits.csv> <curves.csv>"""
import sys, importlib.util, io, contextlib, numpy as np, pandas as pd
spec = importlib.util.spec_from_file_location("e", "/home/claude/p3/code/a09_posthoc_expanded.py"); e = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch/x.csv"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(e)
s, T2, idx, F15, P3, wd = e.s, e.T2, e.idx, e.F15, e.P3, sys.argv[2]
def run(mode, three="deposited_p"):
    out = {}; info = {}
    for w in idx.itertuples():
        st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); bd, bc, bf = s.get(w.wid, s.best[w.wid]); qlo, qhi = {}, {}; nside = []
        for k in F15:
            med = dep.Value[k] - dep.Perturbation[k]; col = st["v"][k].dropna()
            if mode == "raw": below = np.sort(col[col < med].values)[::-1]; above = np.sort(col[col > med].values)
            elif mode == "strict": below = np.sort(col[col < med - 1e-9].values)[::-1]; above = np.sort(col[col > med + 1e-9].values)
            near = (np.abs(col - med) < 1e-9).sum(); nside.append((k, int(near), int((col < med).sum()), int((col > med).sum())))
            pick = lambda a: a[1] if len(a) > 1 else (a[0] if len(a) else med)
            mlo, mhi = pick(below), pick(above)
            plo = s.bracket(k, bd[k] - mlo)[0]; phi = s.bracket(k, bd[k] - mhi)[1]; qlo[k], qhi[k] = s.q_int(plo, phi)
        base = s.score(w, bd, bc, three=three)
        for k in P3: qlo[k], qhi[k] = base["q"][k]
        out[w.name] = (e.wfrac(qlo, "lo"), e.wfrac(qhi, "hi")); info[w.name] = nside
    return out, info
for mode in ("strict", "raw"):
    o, info = run(mode); ok = [n for n in T2 if abs(round(o[n][0], 5) - T2[n][0]) < 1.5e-5 and abs(round(o[n][1], 5) - T2[n][1]) < 1.5e-5]
    print(f"mode {mode}: both ends match Table 2 to printed precision in {len(ok)}/21; unmatched:", {n: (round(o[n][0], 5), round(o[n][1], 5), T2[n]) for n in T2 if n not in ok})
print("\nper well: plate size, descriptors whose implied median coincides with an observed value (|diff| < 1e-9), and for those, on which side the raw comparison puts it")
for w in idx.itertuples():
    st = s.PST[w.plate]; n = len(st["v"]); c = [(k, "below" if b + a == n and b > a else ("above" if b + a == n and a > b else ("neither" if b + a == n - near else "?"))) for k, near, b, a in info[w.name] if near]
    print(f"  {w.name:10s} {w.plate:9s} n={n:3d} coincide {len(c):2d}: " + ", ".join(f"{k}:{sd}" for k, sd in c)[:230])
# under the raw rule and under the tolerance rule: three perturbation means recomputed
for mode in ("strict", "raw"):
    o, _ = run(mode, three="recomputed"); print(f"\nexpanded, three means recomputed, mode {mode}: lower end < 0.01 in", [n for n in T2 if o[n][0] < 0.01], "| lowest five", sorted([(round(o[n][0], 5), n) for n in T2])[:5])
o1, _ = run("strict"); o2, _ = run("raw"); print("\nexpanded, Paper III rule (three held): lower end < 0.01 under tolerance rule:", [n for n in T2 if o1[n][0] < 0.01], "| under raw rule:", [n for n in T2 if o2[n][0] < 0.01])
