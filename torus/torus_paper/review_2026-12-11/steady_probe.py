#!/usr/bin/env python3
"""EXPLORATORY probe (11 Dec 2026), not a frozen analysis and not part of the TORUS package.
Question: in the steady-state regime of the census, (II) how often does the engine credit the flux of a reaction
whose flux is zero at every steady state, and (I) how often is the reaction-wise steady algebra strictly inside a
sound extension that lets separately balanced flux components rescale separately?

Per analysed model, in exact rational arithmetic:
  N            stoichiometric matrix over the species that reactions change (engine v4.4 load + fix_exponents)
  blocked      reactions r with v_r = 0 for every v in ker N  (pivot columns of rref(N) outside every fundamental circuit)
  components   connected components of the column matroid of N (fundamental graph of rref(N)); graph components are the
               classes of reactions linked through a shared species (what the engine's s_i = c_r constraints enforce)
  T algebra    weight-calculus constraints + c_r equal within each graph component   (= engine's steady algebra)
  F algebra    weight-calculus constraints + c_r equal within each matroid component, free on blocked reactions
  d_pi(S)      parameter-acting dimension after S, as nullity(A_S) - nullity(A_S + {w_p = 0})
"""
import importlib.util, json, os, signal, sys, time
from fractions import Fraction
import multiprocessing as mp
import flint, sympy as sp

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

ENGINE = None
def engine(path):
    global ENGINE
    if ENGINE is None:
        ENGINE = load_module(path, "torus_engine_v44")
    return ENGINE

def q(x):
    if isinstance(x, Fraction):
        return flint.fmpq(x.numerator, x.denominator)
    x = sp.nsimplify(x, rational=True) if not isinstance(x, (sp.Rational, int)) else sp.Rational(x)
    return flint.fmpq(int(x.p), int(x.q))

def rank(rows, ncols):
    rows = [r for r in rows if r]
    if not rows or ncols == 0:
        return 0
    M = flint.fmpq_mat(len(rows), ncols)
    for i, r in enumerate(rows):
        for j, v in r.items():
            M[i, j] = v
    return M.rref()[1]

class UF:
    def __init__(s, n): s.p = list(range(n))
    def f(s, a):
        while s.p[a] != a:
            s.p[a] = s.p[s.p[a]]; a = s.p[a]
        return a
    def u(s, a, b): s.p[s.f(a)] = s.f(b)
    def classes(s):
        d = {}
        for i in range(len(s.p)): d.setdefault(s.f(i), []).append(i)
        return sorted(d.values())

def structure(md):
    rx = md['rxns']; nr = len(rx)
    rows = [sid for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in rx)]
    N = [[Fraction(r['stoich'].get(sid, 0.0)).limit_denominator(10 ** 6) for r in rx] for sid in rows]
    M = flint.fmpq_mat(len(rows), nr, [flint.fmpq(x.numerator, x.denominator) for row in N for x in row])
    R, rk = M.rref()
    piv = []
    for i in range(rk):
        piv.append(next(j for j in range(nr) if R[i, j] != 0))
    pset = set(piv); free = [j for j in range(nr) if j not in pset]
    um = UF(nr); in_circuit = set()
    for j in free:
        in_circuit.add(j)
        for i, p in enumerate(piv):
            if R[i, j] != 0:
                um.u(j, p); in_circuit.add(p)
    blocked = sorted(set(range(nr)) - in_circuit)
    ug = UF(nr)
    for row in N:
        idx = [j for j in range(nr) if row[j] != 0]
        for j in idx[1:]: ug.u(idx[0], j)
    return dict(rows=rows, N=N, rank=rk, blocked=blocked, matroid=um.classes(), graph=ug.classes())

def analyse(args):
    epath, path = args
    E = engine(epath)
    out = dict(file=os.path.basename(path)); t0 = time.time()
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(TimeoutError()))
    signal.alarm(300)
    try:
        md = E.load(path); E.fix_exponents(md)
        st = structure(md); rx = md['rxns']; nr = len(rx); blocked = set(st['blocked'])
        used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
        states = [md['sym'][s] for s in md['dyn']]
        unk = [s for s in used if md['kinds'][md['names'][s]] != "compartment"]
        unk += [x for x in states if x not in unk]
        wv = {s: sp.Symbol(f"w_{s}") for s in unk}
        W = dict(wv); W[E.TIME] = sp.Integer(0)
        for s in used:
            if s not in W: W[s] = sp.Integer(0)
        cons, rw = [], []
        for r in rx:
            rw.append(sp.expand(E.weight(r['expr'], W, cons)))
        idx = {wv[s]: i for i, s in enumerate(unk)}; n = len(unk)
        def row(e):
            d = {}
            for term, coef in sp.expand(e).as_coefficients_dict().items():
                if term in idx:
                    d[idx[term]] = d.get(idx[term], flint.fmpq(0)) + q(coef)
                elif term != 1 or coef != 0:
                    raise ValueError("non-linear weight constraint")
            return {k: v for k, v in d.items() if v != 0}
        base = [row(c) for c in cons if c != 0]
        link = lambda classes, skip=(): [row(rw[c[k]] - rw[c[0]]) for c in classes for k in range(1, len(c))
                                         if not (set(c) & set(skip))]
        AT = base + link(st['graph'])
        AF = base + link([c for c in st['matroid'] if not (len(c) == 1 and c[0] in blocked)])
        P = [idx[wv[s]] for s in unk if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]
        prow = [{k: flint.fmpq(1)} for k in P]
        conc = [{idx[wv[md['sym'][sid]]]: flint.fmpq(1)} for sid in md['dyn']]
        flux_all = [row(c) for c in rw]
        flux_nb = [row(c) for k, c in enumerate(rw) if k not in blocked]
        def dims(A, S):
            a = n - rank(A + S, n)
            return a, a - (n - rank(A + S + prow, n))
        res = {}
        for name, A in (("T", AT), ("F", AF)):
            res[name] = dict(none=dims(A, []), conc=dims(A, conc), conc_flux_all=dims(A, conc + flux_all),
                             conc_flux_nonblocked=dims(A, conc + flux_nb))
        sign = []
        for k, r in enumerate(rx):
            e = r['expr']
            sign.append("+" if e.is_positive else "-" if e.is_negative else "?")
        out.update(status="ok", n_reactions=nr, n_species_rows=len(st['rows']), rank_N=st['rank'],
                   blocked=[rx[k]['id'] for k in st['blocked']], blocked_sign=[sign[k] for k in st['blocked']],
                   n_matroid_components=len([c for c in st['matroid'] if not (len(c) == 1 and c[0] in blocked)]),
                   n_graph_components=len(st['graph']), signs="".join(sign), res=res,
                   uses_time=any(E.TIME in r['expr'].free_symbols for r in rx),
                   N=[[str(x) for x in rowN] for rowN in st['N']] if nr * len(st['rows']) <= 4000 else None)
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
    done = set()
    if os.path.exists(outp):
        done = {json.loads(l)['file'] for l in open(outp)}
    todo = [(epath, os.path.join(cache, f)) for f in files if f not in done]
    print(len(files), "models;", len(todo), "to do", flush=True)
    with mp.Pool(2, maxtasksperchild=20) as pool, open(outp, "a") as fo:
        for k, r in enumerate(pool.imap_unordered(analyse, todo, chunksize=1)):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", flush=True)
