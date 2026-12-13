"""End-to-end check on real BioModels files (exploratory, 11 Dec 2026).
For a model: (1) the engine's own float code path with flux candidates = all reactions (as published) and = reactions
that can carry steady flux; (2) an explicit direction w in the engine's steady algebra with zero weight on every
species and on every non-blocked rate, moving a parameter; (3) SymPy check that every rate law is covariant under w with
the stated weight. Then at any steady state the blocked rates are 0 and stay 0, the other rates and all concentrations
are unchanged: the direction survives every concentration and flux measurement."""
import os, sys
import numpy as np, sympy as sp, flint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steady_probe as P
epath, cache = sys.argv[1], sys.argv[2]
E = P.engine(epath)
lam = sp.Symbol("lam", positive=True)
for bid in sys.argv[3].split(","):
    path = os.path.join(cache, f"BIOMD{int(bid):010d}.xml")
    md = E.load(path); E.fix_exponents(md); st = P.structure(md); rx = md['rxns']; blocked = set(st['blocked'])
    nm = md['names']
    print(f"\n=== BIOMD {bid}: {md['name'][:60]} | species {len(md['dyn'])} reactions {len(rx)} rank N {st['rank']}")
    for k, r in enumerate(rx):
        e = r['expr'].xreplace({s: sp.Symbol(nm[s].replace('::', '_'), positive=True) for s in r['expr'].free_symbols if s in nm})
        print(f"   {'BLOCKED ' if k in blocked else '        '}{r['id']}: {dict((a, int(b) if float(b).is_integer() else b) for a, b in r['stoich'].items() if a in md['dyn'])}  v = {str(e)[:110]}")
    alg = E.algebra(md, "steady"); G = alg['G']; prow = E.param_rows(md, alg)
    conc, flux = E.candidates(md, alg)
    fl_all = list(flux.values()); fl_nb = [flux[f"v({r['id']})"] for k, r in enumerate(rx) if k not in blocked]
    f = lambda rows: E.residual_param_dim(G, rows, prow)
    print(f"   engine float path, steady: d_pi none {f([])}, all conc {f(list(conc.values()))}, conc + all fluxes (published) "
          f"{f(list(conc.values()) + fl_all)}, conc + fluxes that can be nonzero {f(list(conc.values()) + fl_nb)}")
    # explicit surviving direction, exact
    unk = alg['unk_syms']; n = len(unk); wv = alg['wv']; idx = {wv[s]: i for i, s in enumerate(unk)}
    W = dict(wv); W[E.TIME] = sp.Integer(0)
    for s in md['used']:
        if s not in W: W[s] = sp.Integer(0)
    cons, rw = [], []
    for r in rx: rw.append(sp.expand(E.weight(r['expr'], W, cons)))
    def row(e):
        d = [sp.Integer(0)] * n
        for term, coef in sp.expand(e).as_coefficients_dict().items():
            if term in idx: d[idx[term]] += sp.nsimplify(coef, rational=True)
        return d
    rows = [row(c) for c in cons if c != 0]
    for comp in st['graph']:
        rows += [row(rw[comp[k]] - rw[comp[0]]) for k in range(1, len(comp))]
    rows += [row(wv[md['sym'][sid]]) for sid in md['dyn']]
    rows += [row(rw[k]) for k in range(len(rx)) if k not in blocked]
    ns = sp.Matrix(rows).nullspace() if rows else []
    pidx = [idx[wv[s]] for s in unk if md['kinds'][nm[s]] in ("parameter", "local", "boundary")]
    ns = [v for v in ns if any(v[i] != 0 for i in pidx)]
    print(f"   exact residual directions after all concentrations and all non-blocked fluxes that move a parameter: {len(ns)}")
    for v in ns[:2]:
        w = {unk[i]: v[i] for i in range(n) if v[i] != 0}
        print("   direction:", {nm[s]: str(c) for s, c in w.items()})
        T = {s: lam ** c * s for s, c in w.items()}
        okc = True
        for k, r in enumerate(rx):
            c_r = rw[k].xreplace({wv[s]: w.get(s, 0) for s in unk})
            ratio = sp.simplify(r['expr'].xreplace(T) / r['expr'])
            good = sp.simplify(ratio - lam ** c_r) == 0
            okc &= bool(good)
            if c_r != 0: print(f"      rate {r['id']}: scales by lam^{c_r}  (blocked: {k in blocked}; covariance verified: {bool(good)})")
        print("      every rate law covariant with its stated weight:", okc,
              "| species weights all zero:", all(w.get(md['sym'][sid], 0) == 0 for sid in md['dyn']),
              "| rates with nonzero weight are all blocked:", all((k in blocked) for k in range(len(rx)) if rw[k].xreplace({wv[s]: w.get(s, 0) for s in unk}) != 0))
