import sys, time, json, numpy as np, sympy as sp
sys.path.insert(0, "/mnt/user-data/outputs/lie")
import bm2a_exceptions as X
bt = X.load_engine("/mnt/user-data/outputs/lie/biomodels_torus.py")
out = {}
for mid in sys.argv[1:]:
    md = bt.load(f"cache_all/{mid}.xml"); bt.fix_exponents(md)
    out[mid] = {}
    for mode in ("dynamic", "steady"):
        t = time.time()
        alg = bt.algebra(md, mode)
        W = dict(alg['wv']); W[bt.TIME] = sp.Integer(0)
        for s in md['used']:
            W.setdefault(s, sp.Integer(0))
        cons = []
        for r in md['rxns']:
            c_r = bt.weight(r['expr'], W, cons)
            for sid, n in r['stoich'].items():
                if sid in md['dyn'] and n != 0:
                    lhs = alg['wv'][md['sym'][sid]] if mode == "dynamic" else alg['svars'][sid]
                    cons.append(sp.expand(lhs - c_r))
        g = X.exact_null(X.lin_constraints(cons, alg['unknowns']), alg['unknowns'])
        args, F = X.rhs_mp(bt, md, alg)
        res = [X.finite_test(bt, md, alg, mode, args, F, list(v), np.random.default_rng(3)) for v in g]
        H, nres = X.numeric_H(bt, md, alg, mode, 20261012)
        Gr = np.array([[float(x) for x in v] for v in g]).T
        out[mid][mode] = dict(dim_g_rxn=len(g), dim_numeric=int(H.shape[1]), g_rxn_basis_residuals_60d=res,
                              numeric_H_contains_g_rxn=X.spans(H, Gr), seconds=round(time.time() - t, 1))
        print(mid, mode, out[mid][mode], flush=True)
json.dump(out, open("light_385_246.json", "w"), indent=1)
