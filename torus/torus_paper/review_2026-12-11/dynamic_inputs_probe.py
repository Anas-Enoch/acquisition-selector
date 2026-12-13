#!/usr/bin/env python3
"""EXPLORATORY probe (11 Dec 2026): in the dynamic regime, how much of the parameter-acting residual after all absolute
concentrations is carried by unknown boundary-species values (inputs) rather than kinetic parameters?
Exact rational arithmetic; reaction-wise dynamic algebra as in engine v4.4 (w_x = c_r for N_ir != 0)."""
import json, os, signal, sys
import multiprocessing as mp
import flint, sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steady_probe as P

def analyse(args):
    epath, path = args
    E = P.engine(epath); out = dict(file=os.path.basename(path))
    md = E.load(path); E.fix_exponents(md); rx = md['rxns']
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk = [s for s in used if md['kinds'][md['names'][s]] != "compartment"]
    unk += [x for x in states if x not in unk]
    wv = {s: sp.Symbol(f"w_{s}") for s in unk}
    W = dict(wv); W[E.TIME] = sp.Integer(0)
    for s in used:
        if s not in W: W[s] = sp.Integer(0)
    cons = []
    for r in rx:
        c_r = sp.expand(E.weight(r['expr'], W, cons))
        for sid, nst in r['stoich'].items():
            if sid in md['dyn'] and nst != 0:
                cons.append(sp.expand(wv[md['sym'][sid]] - c_r))
    idx = {wv[s]: i for i, s in enumerate(unk)}; n = len(unk)
    def row(e):
        d = {}
        for term, coef in sp.expand(e).as_coefficients_dict().items():
            if term in idx: d[idx[term]] = d.get(idx[term], flint.fmpq(0)) + P.q(coef)
        return {k: v for k, v in d.items() if v != 0}
    A = [row(c) for c in cons if c != 0]
    kind = lambda s: md['kinds'][md['names'][s]]
    one = lambda s: {idx[wv[s]]: flint.fmpq(1)}
    Pall = [one(s) for s in unk if kind(s) in ("parameter", "local", "boundary")]
    Pkin = [one(s) for s in unk if kind(s) in ("parameter", "local")]
    Bnd = [one(s) for s in unk if kind(s) == "boundary"]
    conc = [one(md['sym'][sid]) for sid in md['dyn']]
    def dpi(S, Pset):
        a = n - P.rank(A + S, n)
        return a - (n - P.rank(A + S + Pset, n))
    out.update(n_boundary=len(Bnd), dpi_all_none=dpi([], Pall), dpi_all_conc=dpi(conc, Pall), dpi_kin_none=dpi([], Pkin),
               dpi_kin_conc=dpi(conc, Pkin), dpi_kin_conc_inputs_known=dpi(conc + Bnd, Pkin),
               dpi_all_conc_inputs_known=dpi(conc + Bnd, Pall))
    return out

if __name__ == "__main__":
    epath, cache, results, outp = sys.argv[1:5]
    cen = {json.loads(l)['file']: json.loads(l) for l in open(results)}
    files = [f for f, r in cen.items() if r.get('status') == "ok"]
    with mp.Pool(2, maxtasksperchild=20) as pool:
        out = list(pool.imap_unordered(analyse, [(epath, os.path.join(cache, f)) for f in files], chunksize=1))
    json.dump(out, open(outp, "w"))
    n = len(out)
    mism = [r['file'] for r in out if (r['dpi_all_none'], r['dpi_all_conc']) != (cen[r['file']]['dynamic']['param_acting_dim'], cen[r['file']]['dynamic']['param_dim_after_all_abs_conc'])]
    print(f"[sanity] reproduces recorded dynamic d_pi and floor after concentrations in {n - len(mism)} of {n}")
    p = lambda k, m=n: f"{k} of {m} ({100*k/m:.1f}%)"
    c = lambda key, pool=out: sum(r[key] > 0 for r in pool)
    print("relative data, parameter-acting symmetry survives: counting parameters and boundary species (published)", p(c('dpi_all_none')), "| kinetic parameters only", p(c('dpi_kin_none')))
    print("all absolute concentrations: published", p(c('dpi_all_conc')), "| a kinetic parameter moves", p(c('dpi_kin_conc')),
          "| a kinetic parameter moves when boundary-species values are also known", p(c('dpi_kin_conc_inputs_known')))
    only = sum(1 for r in out if r['dpi_all_conc'] > 0 and r['dpi_kin_conc'] == 0)
    print("models where the residual after all concentrations moves boundary-species values only:", only)
    nb = [r for r in out if r['n_boundary'] == 0]; wb = [r for r in out if r['n_boundary'] > 0]
    print("without boundary species:", p(c('dpi_all_conc', nb), len(nb)), "| with:", p(c('dpi_all_conc', wb), len(wb)), "-> inputs known:", p(c('dpi_kin_conc_inputs_known', wb), len(wb)))
