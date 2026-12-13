#!/usr/bin/env python3
"""EXPLORATORY probe 2, version 2 (11 Dec 2026), not frozen, not part of the TORUS package.
Question raised by the second-round review: a reaction can have zero flux at every steady state without being blocked by
stoichiometry alone, when the rate laws themselves are linked. This probe sizes the LINEAR part of that class only.

Per analysed model:
  relations  exact linear relations sum_r a_r v_r(z) = 0 that hold identically among the rate laws (compartment sizes
             at their known values): found as the numerical null space of the rate vector at random points (float64),
             rationalised, then confirmed at 4 fresh random points in 50-digit arithmetic (relative residual < 1e-25)
  blocked+   reactions with v_r = 0 for every v in ker N that also satisfies the confirmed relations
  recount    reaction-wise steady algebra (as engine v4.4): parameter-acting dimension after all concentrations and
             after adding the fluxes of the reactions not in blocked+
Nonlinear constraints among rate laws are NOT examined."""
import json, os, signal, sys, time
from fractions import Fraction
import multiprocessing as mp
import numpy as np, sympy as sp, flint, mpmath
PROBE = "/home/claude/torus_review_check/probe"
sys.path.insert(0, PROBE)
import steady_probe as P

def find_relations(E, md, seed):
    rx = md['rxns']; m = len(rx); rng = np.random.default_rng(seed)
    syms = sorted(set().union(*[r['expr'].free_symbols for r in rx]), key=str)
    is_comp = lambda s: s != E.TIME and md['kinds'].get(md['names'].get(s)) == "compartment"
    subs = {s: sp.nsimplify(md['values'][md['names'][s]], rational=True) for s in syms if is_comp(s)}
    free = [s for s in syms if s not in subs]
    exprs = [r['expr'].xreplace(subs) for r in rx]
    f = sp.lambdify(free, exprs, modules="numpy", cse=True)
    rows = []
    with np.errstate(all="ignore"):
        for _ in range(3 * (m + 8)):
            v = np.array(f(*np.exp(rng.uniform(-1, 1, len(free)))), dtype=float)
            if np.all(np.isfinite(v)): rows.append(v)
            if len(rows) >= m + 8: break
        if len(rows) < m + 3:                                   # v2: narrower sampling range as a fallback
            rows = []
            for _ in range(6 * (m + 8)):
                v = np.array(f(*np.exp(rng.uniform(-0.2, 0.2, len(free)))), dtype=float)
                if np.all(np.isfinite(v)): rows.append(v)
                if len(rows) >= m + 8: break
    if len(rows) < m + 3:
        return dict(status="too few finite points"), [], exprs, free
    V = np.array(rows); norm = np.linalg.norm(V, axis=0)
    zero = [k for k in range(m) if norm[k] == 0.0]
    nz = [k for k in range(m) if norm[k] > 0.0]
    rel = [{k: Fraction(1)} for k in zero]          # an identically zero rate law
    info = dict(status="ok", zero_laws=[rx[k]['id'] for k in zero], unconfirmed=0)
    if nz:
        Vn = V[:, nz] / norm[nz]
        s = np.linalg.svd(Vn, compute_uv=False)
        rk = int((s > 1e-10 * s[0]).sum())
        info['numeric_nullity'] = len(nz) - rk
        if rk < len(nz):
            _, _, Vt = np.linalg.svd(Vn)
            B = (Vt[rk:].T / norm[nz][:, None])                 # columns: relations in original scaling
            # v2: a numerically stable echelon basis. Pivot reactions by QR with column pivoting, then normalise so that
            # each relation has coefficient 1 on its own pivot reaction (v1 used an unpivoted float rref, which failed
            # to give clean coefficients in 8 models).
            import scipy.linalg
            _, _, piv = scipy.linalg.qr(B.T, pivoting=True)
            Pv = list(piv[:B.shape[1]])
            B = (B @ np.linalg.inv(B[Pv, :])).T                 # rows: relations
            mpmath.mp.dps = 50
            fm = sp.lambdify(free, [exprs[k] for k in nz], modules="mpmath")
            pts = [[mpmath.exp(mpmath.mpf(float(u))) for u in rng.uniform(-1, 1, len(free))] for _ in range(4)]
            vals = [fm(*p) for p in pts]
            for row in B:
                if not np.any(np.abs(row) > 1e-9): continue
                a = {}
                good = True
                for j, x in enumerate(row):
                    if abs(x) < 1e-9: continue
                    fr = Fraction(float(x)).limit_denominator(10 ** 6)
                    if abs(float(fr) - x) > 1e-8 * max(1.0, abs(x)): good = False
                    a[nz[j]] = fr
                if good:
                    for vv in vals:
                        num = abs(sum(mpmath.mpf(c.numerator) / c.denominator * vv[nz.index(k)] for k, c in a.items()))
                        den = sum(abs(mpmath.mpf(c.numerator) / c.denominator * vv[nz.index(k)]) for k, c in a.items())
                        if den == 0 or num / den > mpmath.mpf(10) ** -25: good = False
                if good: rel.append(a)
                else: info['unconfirmed'] += 1
    info['relations'] = [" + ".join(f"({c})*v[{rx[k]['id']}]" for k, c in a.items())[:200] for a in rel][:12]
    info['n_relations'] = len(rel)
    return info, rel, exprs, free

def blocked_with(st, rel, nr):
    rows = [list(r) for r in st['N']] + [[a.get(k, Fraction(0)) for k in range(nr)] for a in rel]
    M = flint.fmpq_mat(len(rows), nr, [flint.fmpq(x.numerator, x.denominator) for row in rows for x in row])
    R, rk = M.rref()
    piv = [next(j for j in range(nr) if R[i, j] != 0) for i in range(rk)]
    pset = set(piv); inc = set()
    for j in range(nr):
        if j in pset: continue
        inc.add(j)
        for i, p in enumerate(piv):
            if R[i, j] != 0: inc.add(p)
    return sorted(set(range(nr)) - inc)

def torus_floors(E, md, st, excluded):
    rx = md['rxns']
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk = [s for s in used if md['kinds'][md['names'][s]] != "compartment"]
    unk += [x for x in states if x not in unk]
    wv = {s: sp.Symbol(f"w_{s}") for s in unk}
    W = dict(wv); W[E.TIME] = sp.Integer(0)
    for s in used:
        if s not in W: W[s] = sp.Integer(0)
    cons, rw = [], []
    for r in rx: rw.append(sp.expand(E.weight(r['expr'], W, cons)))
    idx = {wv[s]: i for i, s in enumerate(unk)}; n = len(unk)
    def row(e):
        d = {}
        for term, coef in sp.expand(e).as_coefficients_dict().items():
            if term in idx: d[idx[term]] = d.get(idx[term], flint.fmpq(0)) + P.q(coef)
        return {k: v for k, v in d.items() if v != 0}
    A = [row(c) for c in cons if c != 0]
    A += [row(rw[c[k]] - rw[c[0]]) for c in st['graph'] for k in range(1, len(c))]
    Pr = [{idx[wv[s]]: flint.fmpq(1)} for s in unk if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]
    conc = [{idx[wv[md['sym'][sid]]]: flint.fmpq(1)} for sid in md['dyn']]
    dpi = lambda S: (n - P.rank(A + S, n)) - (n - P.rank(A + S + Pr, n))
    return dict(conc=dpi(conc), conc_flux_all=dpi(conc + [row(c) for c in rw]),
                conc_flux_excl=dpi(conc + [row(c) for k, c in enumerate(rw) if k not in excluded]))

def analyse(args):
    epath, path = args
    E = P.engine(epath); out = dict(file=os.path.basename(path)); t0 = time.time()
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(TimeoutError()))
    signal.alarm(420)
    try:
        md = E.load(path); E.fix_exponents(md); st = P.structure(md); rx = md['rxns']; nr = len(rx)
        info, rel, _, _ = find_relations(E, md, [20261211, nr])
        out.update(info); out['linear_blocked'] = [rx[k]['id'] for k in st['blocked']]
        if info['status'] == "ok" and rel:
            b2 = blocked_with(st, rel, nr)
            new = sorted(set(b2) - set(st['blocked']))
            out['new_blocked'] = [rx[k]['id'] for k in new]
            if new:
                out['floors'] = torus_floors(E, md, st, set(b2))
                out['floors_linear_only'] = torus_floors(E, md, st, set(st['blocked']))['conc_flux_excl']
        else:
            out['new_blocked'] = []
    except TimeoutError:
        out.update(status="timeout")
    except Exception as e:
        out.update(status="error", reason=f"{type(e).__name__}: {e}"[:200])
    finally:
        signal.alarm(0)
    out['seconds'] = round(time.time() - t0, 2)
    return out

if __name__ == "__main__":
    epath, cache, results, outp = sys.argv[1:5]
    only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    files = only or [json.loads(l)['file'] for l in open(results) if json.loads(l).get('status') == "ok"]
    done = {json.loads(l)['file'] for l in open(outp)} if os.path.exists(outp) else set()
    todo = [(epath, os.path.join(cache, f)) for f in files if f not in done]
    print(len(files), "models;", len(todo), "to do", flush=True)
    with mp.Pool(2, maxtasksperchild=10) as pool, open(outp, "a") as fo:
        for r in pool.imap_unordered(analyse, todo, chunksize=1):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", flush=True)
