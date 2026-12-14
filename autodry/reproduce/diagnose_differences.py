"""Explain the outputs of run_pipeline.py that are not byte-identical to the archived files.

Usage: python3 -I autodry/reproduce/diagnose_differences.py WORKDIR      (needs pandas and numpy; reads only WORKDIR and the package)

Reports, for the fitting and scoring steps: which fit rows differ and by how much, which improved fit each well uses, and
whether every decision (class, call, rejection) is unchanged.
"""
import os, sys
import numpy as np, pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1]
R21, FQ = f"{PKG}/recomputation_21/out", f"{PKG}/final_qualification"


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = np.abs(a - b); m = np.maximum(np.abs(a), np.abs(b))
    return float(np.nanmax(np.where(m > 0, d / np.where(m > 0, m, 1), 0.0))) if d.size else 0.0


print("1. Python multistart candidates (a03, candidates.csv)")
a, b = pd.read_csv(f"{W}/p3/out/candidates.csv"), pd.read_csv(f"{R21}/candidates.csv")
P = [c for c in a.columns if c.endswith("_N")]
for r in (1, 2, 3):
    s, t = a[a["rank"] == r], b[b["rank"] == r]
    print(f"   rank {r}: {len(s)} rows; largest |difference in log-likelihood| {np.abs(s.ll.values - t.ll.values).max():.3g}; "
          f"largest relative difference in a parameter {rel(s[P].values, t[P].values):.3g}")

print("2. sicegar fits and polished candidates (a02 with candidates, fits_R_with_python.csv)")
f, g = pd.read_csv(f"{W}/p3/out/fits_R_with_python.csv"), pd.read_csv(f"{R21}/fits_R_with_python.csv")
k = lambda x: set(zip(x.wid, x.tag))
print(f"   rows: replay {len(f)}, archived {len(g)}; only archived {sorted(k(g) - k(f))}; only replay {sorted(k(f) - k(g))}")
m = f.merge(g, on=["wid", "tag"], suffixes=("", "_a")); num = [c for c in f.columns if f[c].dtype.kind == "f"]
for lab, sel in [("rows not from the Python candidates", ~m.tag.str.startswith("python")), ("rows from rank-1 candidates", m.tag.str.startswith("python") & m.tag.str.endswith("_1")),
                 ("rows from rank-2 and rank-3 candidates", m.tag.str.startswith("python") & ~m.tag.str.endswith("_1"))]:
    s = m[sel]
    print(f"   {lab}: {len(s)}; largest relative difference {max(rel(s[c], s[c + '_a']) for c in num):.3g}; largest |difference in log-likelihood| {np.abs(s.ll - s.ll_a).max():.3g}")

print("3. Improved fit used for each well (a06, evidence_table.csv)")
e, ea = pd.read_csv(f"{W}/p3/out/evidence_table.csv"), pd.read_csv(f"{R21}/evidence_table.csv")
worst = 0.0
for w, t1, t2, nm in zip(e.wid, e.improved_from, ea.improved_from, e.name):
    r1, r2 = f[(f.wid == w) & (f.tag == t1)].iloc[0], g[(g.wid == w) & (g.tag == t2)].iloc[0]; d = rel(r1[P].values, r2[P].values); worst = max(worst, d)
    if t1 != t2:
        print(f"   {nm}: replay uses {t1}, archive {t2}; the two vectors differ by {d:.3g} (relative); log-likelihood {r1.ll:.10f} and {r2.ll:.10f}")
print(f"   largest relative difference between the improved vectors used: {worst:.3g}")
cols = [c for c in e.columns if e[c].dtype.kind != "f" and c not in ("improved_from",)]
same = all((e[c].astype(str) == ea[c].astype(str)).all() for c in cols)
print(f"   all text and decision columns other than improved_from identical: {same}; largest |numeric difference| "
      f"{max(np.nanmax(np.abs(e[c] - ea[c])) for c in e.columns if e[c].dtype.kind == 'f'):.3g}")

print("4. Descriptors (descriptor_detail.csv, the source of S2 Table)")
d1, d2 = pd.read_csv(f"{W}/p3/out/descriptor_detail.csv"), pd.read_csv(f"{R21}/descriptor_detail.csv")
num = [c for c in d1.columns if d1[c].dtype.kind == "f"]
print(f"   largest relative difference {max(rel(d1[c], d2[c]) for c in num):.3g}; text columns identical: "
      f"{all((d1[c].astype(str) == d2[c].astype(str)).all() for c in d1.columns if c not in num)}")

print("5. Cohort likelihood-ratio test (b01, lr_asymptotic.csv)")
l1, l2 = pd.read_csv(f"{W}/p3/outB/lr_asymptotic.csv"), pd.read_csv(f"{FQ}/outB/lr_asymptotic.csv")
for c in ("ll_box180", "ll_alt", "stat_70.77", "p_asym_70.77", "stat_82.1", "p_asym_82.1", "B2_alt"):
    print(f"   {c:13s} largest relative difference {rel(l1[c], l2[c]):.3g}")
for t in ("70.77", "82.1"):
    p1, p2 = l1[f"p_asym_{t}"], l2[f"p_asym_{t}"]
    print(f"   b0 = {t}: rejections at p < 0.05, replay {int((p1 < .05).sum())}, archive {int((p2 < .05).sum())}; identical calls in every well: {bool(((p1 < .05) == (p2 < .05)).all())}")
