"""POST HOC. Median-tie handling in the expanded interval (three perturbation means held at deposited p, Paper III rule).
(1) deterministic conventions: ties excluded on both sides (relative band) / tied value counted as the first value on each side;
(2) absolute bands 0, 1e-14, 1e-12, 1e-10 with the median reconstructed from the scored well's own row;
(3) exact-float comparison with the median reconstructed from each other well's row on the same plate.
python3 -I a14_... <s2csv> <wells> <fits.csv> <curves.csv> <out.csv>"""
import sys, importlib.util, io, contextlib, re, numpy as np, pandas as pd
outp = sys.argv[5]
spec = importlib.util.spec_from_file_location("e", "/home/claude/p3/code/a09_posthoc_expanded.py"); e = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch/x.csv"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(e)
s, T2, idx, F15, P3, wd, d = e.s, e.T2, e.idx, e.F15, e.P3, sys.argv[2], sys.argv[1]
norm = lambda x: re.sub(r"\s+", " ", str(x)).strip()
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); pc = pd.read_csv(f"{d}/Parameter_controls.csv")
a = pd.concat([ps[["Plate", "Position", "Parameter", "Value", "Perturbation"]], pc[["Plate", "Position", "Parameter", "Value", "Perturbation"]]]); a["plate"] = a.Plate.map(norm)
a = a.drop_duplicates(["plate", "Position", "Parameter"]); a["impl"] = a.Value - a.Perturbation
def interval(w, rule, band=0.0, medrow=None):
    st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); bd, bc, bf = s.get(w.wid, s.best[w.wid]); qlo, qhi = {}, {}
    for k in F15:
        med = (dep.Value[k] - dep.Perturbation[k]) if medrow is None else medrow[k]; col = st["v"][k].dropna().values
        if rule == "exclude_rel": tol = 1e-9 * max(1.0, abs(med)); below = col[col < med - tol]; above = col[col > med + tol]
        elif rule == "include": tol = 1e-9 * max(1.0, abs(med)); below = col[col <= med + tol]; above = col[col >= med - tol]
        elif rule == "abs": below = col[col < med - band]; above = col[col > med + band]
        below = np.sort(below)[::-1]; above = np.sort(above); pick = lambda z: z[1] if len(z) > 1 else (z[0] if len(z) else med)
        plo = s.bracket(k, bd[k] - pick(below))[0]; phi = s.bracket(k, bd[k] - pick(above))[1]; qlo[k], qhi[k] = s.q_int(plo, phi)
    for k in P3: qlo[k] = qhi[k] = dep.p_value_2t[k]
    return e.wfrac(qlo, "lo"), e.wfrac(qhi, "hi")
cls = lambda lo, hi: "robust" if lo >= 0.01 else ("borderline" if hi >= 0.01 else "hit")
rows = []
for w in idx.itertuples():
    if w.name not in T2: continue
    r = dict(well=f"{w.plate} / {w.pos}", name=w.name, T2_lo=T2[w.name][0], T2_hi=T2[w.name][1])
    for lab, kw in [("ties_excluded", dict(rule="exclude_rel")), ("ties_included", dict(rule="include")), ("abs0", dict(rule="abs", band=0.0)), ("abs1e-14", dict(rule="abs", band=1e-14)),
                    ("abs1e-12", dict(rule="abs", band=1e-12)), ("abs1e-10", dict(rule="abs", band=1e-10))]:
        lo, hi = interval(w, **kw); r[lab + "_lo"], r[lab + "_hi"], r[lab + "_class"] = lo, hi, cls(lo, hi)
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv(outp, index=False); pd.set_option("display.width", 260)
for lab in ("ties_excluded", "ties_included", "abs0", "abs1e-14", "abs1e-12", "abs1e-10"):
    print(f"{lab:14s}: {R[lab + '_class'].value_counts().to_dict()} | borderline: {list(R[R[lab + '_class'] == 'borderline'].name)} | PRP43 {R[R.name == 'PRP43'][lab + '_lo'].iloc[0]:.10f}-{R[R.name == 'PRP43'][lab + '_hi'].iloc[0]:.10f}")
ch = R[((R.ties_excluded_lo.round(5) != R.ties_included_lo.round(5)) | (R.ties_excluded_hi.round(5) != R.ties_included_hi.round(5)))]
print("\nwells whose printed expanded endpoints differ between the two deterministic conventions:", len(ch))
print(R[["name", "T2_lo", "T2_hi", "ties_excluded_lo", "ties_excluded_hi", "ties_included_lo", "ties_included_hi"]].round(5).to_string(index=False))
m1 = ((R.ties_excluded_lo.round(5) - R.T2_lo).abs() < 1.5e-5) & ((R.ties_excluded_hi.round(5) - R.T2_hi).abs() < 1.5e-5); m2 = ((R.ties_included_lo.round(5) - R.T2_lo).abs() < 1.5e-5) & ((R.ties_included_hi.round(5) - R.T2_hi).abs() < 1.5e-5)
print("Table 2 expanded endpoints reproduced by: ties excluded", int(m1.sum()), "| ties included", int(m2.sum()), "| by neither", list(R[~m1 & ~m2].name))
# PRP43: near ties and row dependence
w = idx[idx.name == "PRP43"].iloc[0]; st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter")
print("\nPRP43, plate values nearest the median reconstructed from PRP43's own row (signed difference, in units of the spacing of doubles at the median):")
for k in F15:
    med = dep.Value[k] - dep.Perturbation[k]; col = st["v"][k].dropna().values; j = np.argmin(np.abs(col - med)); print(f"  {k:16s} median {med:12.6f}  nearest diff {col[j] - med:+.3e}  = {(col[j] - med) / np.spacing(abs(med)):+.1f} ulp")
pl = a[(a.plate == w.plate) & a.Parameter.isin(F15)]; piv = pl.pivot(index="Position", columns="Parameter", values="impl").dropna()
print(f"\nmedian reconstructed from each of the {len(piv)} wells of {w.plate}: distinct float values per descriptor:", {k: int(piv[k].nunique()) for k in F15})
res = [interval(w, "abs", 0.0, medrow=piv.loc[pos]) for pos in piv.index]; lo = np.array([x[0] for x in res]); hi = np.array([x[1] for x in res])
print(f"PRP43 exact-float expanded interval by reconstruction row: distinct intervals {len(set((round(x, 10), round(y, 10)) for x, y in res))}; lower end min {lo.min():.6f} max {lo.max():.6f}; rows giving lower end < 0.01: {int((lo < 0.01).sum())} of {len(lo)}")
vals, cnt = np.unique(np.round(lo, 6), return_counts=True); print("  lower ends (count):", dict(zip(vals.tolist(), cnt.tolist())))
