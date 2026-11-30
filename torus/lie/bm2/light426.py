import sys, json, numpy as np, sympy as sp
sys.path.insert(0, "/mnt/user-data/outputs/lie")
import bm2a_exceptions as X
bt = X.load_engine("/mnt/user-data/outputs/lie/biomodels_torus.py")
md = bt.load("cache_all/BIOMD0000000426.xml"); bt.fix_exponents(md)
mode = "steady"; alg = bt.algebra(md, mode)
W = dict(alg['wv']); W[bt.TIME] = sp.Integer(0)
for s in md['used']:
    W.setdefault(s, sp.Integer(0))
cons = []
for r in md['rxns']:
    c_r = bt.weight(r['expr'], W, cons)
    for sid, n in r['stoich'].items():
        if sid in md['dyn'] and n != 0:
            cons.append(sp.expand(alg['svars'][sid] - c_r))
g = X.exact_null(X.lin_constraints(cons, alg['unknowns']), alg['unknowns'])
args, F = X.rhs_mp(bt, md, alg); rng = np.random.default_rng(3)
gres = max(X.finite_test(bt, md, alg, mode, args, F, list(v), rng) for v in g)
H, _ = X.numeric_H(bt, md, alg, mode, 20261012)
Gr = np.array([[float(x) for x in v] for v in g]).T
P = np.eye(H.shape[0]) - Gr @ np.linalg.pinv(Gr)
u_, sv, _ = np.linalg.svd(P @ H); extra = []
for k in range(int((sv > 1e-6).sum())):
    v = u_[:, k] / np.abs(u_[:, k]).max()
    extra.append(X.finite_test(bt, md, alg, mode, args, F, list(v), rng))
out = dict(mode=mode, dim_g_rxn=len(g), dim_numeric=int(H.shape[1]), g_max_residual_60d=gres, H_contains_g=X.spans(H, Gr), extra_float_residuals_60d=extra)
print(out); json.dump(out, open("light_426_steady.json", "w"))
