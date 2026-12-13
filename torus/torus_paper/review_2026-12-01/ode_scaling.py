#!/usr/bin/env python3
"""TORUS item 3: the exact diagonal scaling algebra of each model's ODE (Hubert & Labahn 2013) versus the
reaction-wise algebra of the census. Specification: ODE_SCALING_SPEC_v0.1.md with amendment A1 (same folder).
v0.2: the lowest-terms form of f_i is computed with FLINT multivariate gcd over Q (SymPy cancel kept as fallback).
v0.3: tier 2 runs first and is kept if tier 1 exhausts memory (3 GiB per model) or time; the size bound scales with
the number of unknowns.
v0.3.1: the non-rationality reason is chosen deterministically.

usage:
  python3 ode_scaling.py --repo REPO --out OUT.jsonl [--only F1,F2] [--resume] [--jobs N]
  python3 ode_scaling.py --repo REPO --summarize OUT.jsonl [--summary-out FILE]
"""
import argparse, hashlib, importlib.util, json, multiprocessing as mp, os, sys, time
from fractions import Fraction
import xml.etree.ElementTree as ET

import flint
import numpy as np
import sympy as sp

ENGINE_V44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
RESULTS = "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl"
RESULTS_SHA = "7a3cfdfc9ad429751a0eac4af4ab6edba2fb45d67eff5733f962a9be6745cb29"
EXACT = "torus_paper/review_2026-11-30/exact_census.py"
CACHE = "biomodels_cache_ebi_full"
TIMEOUT = 900
MODES = ("dynamic", "steady")


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_module(path, name, sha=None):
    if sha and not sha_file(path) == sha:
        sys.exit(f"hash mismatch: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def modules(repo):
    E = load_module(os.path.join(repo, "biomodels_torus.py"), "torus_engine_v44", ENGINE_V44)
    X = load_module(os.path.join(repo, EXACT), "exact_census_v01")
    return E, X


# ------------------------------------------------------------------ the declared model, exact from the file
def xml_exact(path):
    """Exact stoichiometries per reaction and exact compartment sizes, from the XML text."""
    loc = lambda t: t.rsplit("}", 1)[-1]
    root = ET.parse(path).getroot()
    level = int(root.attrib.get("level", "2"))
    model = next(e for e in root if loc(e.tag) == "model")
    stoich, sizes, ia = {}, {}, set()
    for ch in model:
        tag = loc(ch.tag)
        if tag == "listOfCompartments":
            for c in ch:
                v = c.attrib.get("size", c.attrib.get("volume"))
                if v is not None:
                    sizes[c.attrib["id"]] = Fraction(v.strip())
        elif tag == "listOfInitialAssignments":
            ia |= {a.attrib.get("symbol") for a in ch}
        elif tag == "listOfReactions":
            for r in ch:
                d = {}
                for lst in r:
                    sign = {"listOfReactants": -1, "listOfProducts": 1}.get(loc(lst.tag))
                    if sign is None:
                        continue
                    for s in lst:
                        st = s.attrib.get("stoichiometry")
                        q = Fraction(st.strip()) if st is not None else Fraction(1)
                        d[s.attrib["species"]] = d.get(s.attrib["species"], Fraction(0)) + sign * q
                stoich[r.attrib["id"]] = d
    return stoich, sizes, ia, level


def load_declared(E, X, path, tmpdir):
    raw = open(path, "rb").read()
    new, st = X.rewrite_literals(raw)
    tmp = os.path.join(tmpdir, f"{os.getpid()}_{os.path.basename(path)}")
    with open(tmp, "wb") as f:
        f.write(new)
    try:
        md = E.load(tmp)
    finally:
        os.remove(tmp)
    vals, ia = X.xml_parameter_values(path)
    for key, s in vals.items():
        if key in ia or key not in md['values']:
            continue
        try:
            q = Fraction(s.strip())
        except ValueError:
            continue
        md['values'][key] = sp.Rational(q.numerator, q.denominator)
    E.fix_exponents(md)
    return md


def unknown_symbols(md):
    """The unknowns of the reaction-wise algebra, in the engine's order (as in algebra())."""
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk = [s for s in used if not md['kinds'][md['names'][s]] == "compartment"]
    unk += [x for x in states if x not in unk]
    return unk


def build_ode(E, md, path):
    """f_i for every dynamic species, exact. Returns (U, F, notes) with F a list of (species id, f_i)."""
    stoich, sizes, ia, level = xml_exact(path)
    notes = {}
    bad = []
    for r in md['rxns']:
        ex = stoich.get(r['id'], {})
        for sid, v in r['stoich'].items():
            if not float(ex.get(sid, 0)) == float(v):
                bad.append([r['id'], sid, str(ex.get(sid)), v])
    notes['stoich_mismatch'] = bad[:5]
    comp_subs = {}
    for cid in md['comps']:
        if cid in md['sym']:
            if cid in sizes and cid not in ia:
                q = sizes[cid]
            else:
                q = Fraction(str(md['values'].get(cid, 1.0)))
                notes.setdefault('compartment_value_from_engine', []).append(cid)
            comp_subs[md['sym'][cid]] = sp.Rational(q.numerator, q.denominator)
    U = unknown_symbols(md)
    F = []
    for sid in md['dyn']:
        terms = []
        for r in md['rxns']:
            n = stoich.get(r['id'], {}).get(sid, Fraction(0))
            if n:
                terms.append(sp.Rational(n.numerator, n.denominator) * r['expr'])
        F.append((sid, sp.Add(*terms).xreplace(comp_subs)))
    return U, F, notes


def nonrational_reason(f, U):
    Us = set(U)
    for p in sorted(f.atoms(sp.Pow), key=str):        # sorted: set order varies between runs (v0.3.1)
        if p.free_symbols & Us and not (p.exp.is_Integer):
            return "non-integer power of an unknown"
    for g in sorted(f.atoms(sp.Function), key=str):
        if g.free_symbols & Us:
            return f"function {type(g).__name__} of an unknown"
    return "other"


class NotFlint(Exception):
    pass


class TooLarge(Exception):
    pass


MAX_TERMS = 200000      # tier-1 size bound (A1): terms x max(1, unknowns/100) of any intermediate polynomial (v0.3)


def _cells(a):
    return len(a) * max(100, a.context().nvars()) // 100


def _guard(a, b):
    if len(a) * _cells(b) > 20 * MAX_TERMS:
        raise TooLarge(f"product of {len(a)}- and {len(b)}-term polynomials")


def _reduce(n, d):
    g = n.gcd(d)
    n, d = (n / g, d / g) if not g.is_one() else (n, d)
    if _cells(n) > MAX_TERMS or _cells(d) > MAX_TERMS:
        raise TooLarge(f"{max(len(n), len(d))} terms")
    return n, d


def _frac(e, ctx, G, one):
    """e as a reduced fraction (num, den) of FLINT polynomials over Q in the generators G (v0.2)."""
    if e in G:
        return G[e], one
    if e.is_Rational:
        return one * flint.fmpq(int(e.p), int(e.q)), one
    if e.is_Add:
        n, d = _frac(e.args[0], ctx, G, one)
        for a in e.args[1:]:
            n2, d2 = _frac(a, ctx, G, one)
            g = d.gcd(d2)
            d1, d2r = d / g, d2 / g
            _guard(n, d2r); _guard(n2, d1); _guard(d, d2r)
            n, d = _reduce(n * d2r + n2 * d1, d * d2r)
        return n, d
    if e.is_Mul:
        n, d = one, one
        for a in e.args:
            n2, d2 = _frac(a, ctx, G, one)
            _guard(n, n2); _guard(d, d2)
            n, d = _reduce(n * n2, d * d2)
        return n, d
    if e.is_Pow and e.exp.is_Integer:
        n, d = _frac(e.base, ctx, G, one)
        k = int(e.exp)
        if max(len(n), len(d)) ** abs(k) > MAX_TERMS and abs(k) > 1 and max(len(n), len(d)) > 1:
            raise TooLarge(f"power {k} of a {max(len(n), len(d))}-term polynomial")
        if k >= 0:
            return n ** k, d ** k
        if n.is_zero():
            raise NotFlint("division by zero")
        return d ** (-k), n ** (-k)
    raise NotFlint(type(e).__name__)


# ---- tier 2 (amendment A1): upper bound on dim g_F from the Euler identity at random points modulo a prime ----
# f is w-homogeneous of degree d  <=>  sum_j w_j x_j df/dx_j = d f.  At points where every divisor in the expression
# tree is a unit mod P, the reduced values are the images of the exact rational values, so the rank of the evaluated
# system mod P is at most its rank over Q, and its null space has dimension >= dim g_F.  With g_T in g_F, equality
# dim = dim g_T certifies g_F = g_T.  A larger null space is only a candidate gap (one-sided test).
PRIME = 2147483647
SLACK = 3


class NotEvaluable(Exception):
    pass


def _powm(v, k):
    r = np.ones_like(v); b = v.copy()
    while k:
        if k & 1:
            r = r * b % PRIME
        b = b * b % PRIME; k >>= 1
    return r


class ModpEval:
    def __init__(self, U, T, K, rng):
        self.n, self.K = len(U), K
        self.idx = {u: j for j, u in enumerate(U)}
        self.vals = {u: rng.integers(1, PRIME, size=K, dtype=np.int64) for u in U}
        self.T = T
        self.tval = rng.integers(1, PRIME, size=K, dtype=np.int64)
        self.bad = np.zeros(K, dtype=bool)

    def inv(self, v):
        self.bad |= (v == 0)
        return _powm(v, PRIME - 2)

    def const(self, c):
        return np.full(self.K, c % PRIME, dtype=np.int64)

    def ev(self, e):
        """(value[K], grad[K, n] or None) with grad_j = x_j df/dx_j, all mod PRIME."""
        if e in self.idx:
            v = self.vals[e]; g = np.zeros((self.K, self.n), dtype=np.int64); g[:, self.idx[e]] = v
            return v, g
        if e == self.T:
            return self.tval, None
        if e.is_Rational:
            q = int(e.q) % PRIME
            if q == 0:
                raise NotEvaluable("denominator divisible by the prime")
            return self.const(int(e.p) * pow(q, PRIME - 2, PRIME)), None
        if e.is_Add:
            v, g = self.ev(e.args[0])
            for a in e.args[1:]:
                v2, g2 = self.ev(a)
                v = (v + v2) % PRIME
                g = g2 if g is None else g if g2 is None else (g + g2) % PRIME
            return v, g
        if e.is_Mul:
            v, g = self.ev(e.args[0])
            for a in e.args[1:]:
                v2, g2 = self.ev(a)
                gn = None
                if g is not None:
                    gn = g * v2[:, None] % PRIME
                if g2 is not None:
                    t = g2 * v[:, None] % PRIME
                    gn = t if gn is None else (gn + t) % PRIME
                v, g = v * v2 % PRIME, gn
            return v, g
        if e.is_Pow and e.exp.is_Integer:
            v, g = self.ev(e.base)
            k = int(e.exp)
            if k >= 0:
                vk = _powm(v, k); vk1 = _powm(v, k - 1) if k >= 1 else None
            else:
                iv = self.inv(v); vk = _powm(iv, -k); vk1 = _powm(iv, -k + 1)
            if g is None or k == 0:
                return vk, None
            return vk, g * (vk1 * (k % PRIME) % PRIME)[:, None] % PRIME
        raise NotEvaluable(type(e).__name__)


def modp_bound(U, F, T, BT, BTw, symof, seed=0):
    """Tier 2: dimension of the null space mod PRIME of the Euler system (dynamic: d_i = w_i; steady: d_i free),
    evaluated at s_i + SLACK random points for species i (s_i = unknowns in f_i), plus the check that every
    reaction-wise basis vector satisfies it."""
    n = len(U)
    sp_list = [(sid, f) for sid, f in F if not f == 0]
    sizes = [len(f.free_symbols & set(U)) for _, f in sp_list]
    K = (max(sizes) if sizes else 0) + SLACK
    rng = np.random.default_rng(seed)
    M = ModpEval(U, T, K, rng)
    idx = {u: j for j, u in enumerate(U)}
    m = len(sp_list)
    dyn_rows, ss_rows, blocks = [], [], []
    for i, ((sid, f), s) in enumerate(zip(sp_list, sizes)):
        M.bad[:] = False
        v, g = M.ev(f)
        if g is None:
            g = np.zeros((K, n), dtype=np.int64)
        good = [k for k in range(K) if not M.bad[k]][: s + SLACK]
        blocks.append((sid, v[good], g[good]))
        for k in good:
            r = g[k].tolist()
            ss_rows.append(r + [0] * m); ss_rows[-1][n + i] = (-int(v[k])) % PRIME
            rd = list(r); j = idx[symof[sid]]; rd[j] = (rd[j] - int(v[k])) % PRIME
            dyn_rows.append(rd)
    rk_d = flint.nmod_mat(dyn_rows, PRIME).rank() if dyn_rows else 0
    rk_s = flint.nmod_mat(ss_rows, PRIME).rank() if ss_rows else 0
    incl_d = all(all(sum(a * b for a, b in zip(r, w)) % PRIME == 0 for r in dyn_rows) for w in BT)
    incl_s = True
    for w in BTw:
        wv = np.array([x % PRIME for x in w], dtype=object)
        for sid, vals, grads in blocks:
            lw = [int(sum(int(a) * b for a, b in zip(row, wv)) % PRIME) for row in grads]
            fv = [int(x) for x in vals]
            k0 = next((k for k in range(len(fv)) if fv[k]), None)
            if k0 is None:
                ok = all(x == 0 for x in lw)
            else:
                d = lw[k0] * pow(fv[k0], PRIME - 2, PRIME) % PRIME
                ok = all((lw[k] - d * fv[k]) % PRIME == 0 for k in range(len(fv)))
            incl_s &= ok
    return dict(points=K, dynamic_upper=n - rk_d, steady_upper=n + m - rk_s, g_T_satisfies_dynamic=incl_d,
                g_T_satisfies_steady=bool(incl_s), species_used=m)


def reduced_monomials(f, U, T):
    """Monomials (in U) of the numerator and denominator of f in lowest terms. FLINT multivariate gcd over Q with
    generators U (+ time); falls back to SymPy cancel when f has a constant FLINT cannot represent (v0.2)."""
    n = len(U)
    gens = list(U) + ([T] if T in f.free_symbols else [])
    try:
        ctx = flint.fmpq_mpoly_ctx.get(tuple(f"v{i}" for i in range(len(gens))), "lex")
        G = dict(zip(gens, ctx.gens()))
        one = ctx.from_dict({(0,) * len(gens): 1})
        num, den = _frac(f, ctx, G, one)
        num, den = _reduce(num, den)
        if num.is_zero():
            return None, None, "flint"
        proj = lambda P: sorted({m[:n] for m in P.monoms()})
        return proj(num), proj(den), "flint"
    except NotFlint:
        g = sp.cancel(sp.together(f))
        if g == 0:
            return None, None, "sympy"
        num, den = sp.fraction(g)
        if not (num.is_polynomial(*U) and den.is_polynomial(*U)):
            raise ValueError(nonrational_reason(g, U))
        return sp.Poly(num, *U).monoms(), sp.Poly(den, *U).monoms(), "sympy"


def constraints(U, F, T=None, methods=None):
    """Integer constraint rows (Hubert-Labahn). Returns homogeneity rows, dynamic rows, or a non-rational reason."""
    idx = {u: i for i, u in enumerate(U)}
    n = len(U)
    hom, dyn = [], []
    for sid, f in F:                      # rationality of every f_i is decided before any expansion (A1 fix)
        if not f == 0 and not f.is_rational_function(*U):
            return None, None, nonrational_reason(f, U)
    for sid, f in F:
        if f == 0:
            continue
        try:
            mn, mdn, how = reduced_monomials(f, U, T)
        except ValueError as e:
            return None, None, str(e)
        if methods is not None:
            methods.append(how)
        if mn is None:
            continue
        for mons in (mn, mdn):
            b = mons[0]
            for m in mons[1:]:
                hom.append([m[j] - b[j] for j in range(n)])
        row = [mn[0][j] - mdn[0][j] for j in range(n)]
        dyn.append((sid, row))
    return hom, dyn, None


def kernel(rows, n):
    """Integer kernel lattice of an integer matrix, in row Hermite normal form (FLINT)."""
    uniq = sorted({tuple(r) for r in rows if any(r)})
    if not uniq:
        return flint.fmpz_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)]).hnf(), n
    K = flint.fmpz_mat([list(r) for r in uniq])
    rk = K.rank()
    H, T = K.transpose().hnf(transform=True)
    keep = [i for i in range(H.nrows()) if all(H[i, j] == 0 for j in range(H.ncols()))]
    if not keep:
        return None, 0
    B = flint.fmpz_mat([[T[i, j] for j in range(n)] for i in keep])
    KB = K * B.transpose()
    assert len(keep) == n - rk and all(KB[i, j] == 0 for i in range(KB.nrows()) for j in range(KB.ncols()))
    return B.hnf(), n - rk


def rows_of(M):
    return [[int(M[i, j]) for j in range(M.ncols())] for i in range(M.nrows())] if M is not None else []


def rank_of(rows):
    rows = [r for r in rows if any(r)]
    return flint.fmpz_mat(rows).rank() if rows else 0


def torus_basis(X, E, md, mode):
    """Exact integer basis of the reaction-wise algebra (columns of the FLINT nullspace), as rows."""
    S = X.exact_system(E, md, mode)
    N = S['N']
    uniq = sorted({X.int_row(d) for d in S['A'] if d})
    if not uniq:
        B = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
    else:
        M = flint.fmpz_mat([[0] * N for _ in uniq])
        for i, r in enumerate(uniq):
            for k, v in r:
                M[i, k] = v
        Xn, nul = M.nullspace()
        B = [[int(Xn[i, j]) for i in range(N)] for j in range(nul)]
    return S, B


def compare(U, md, hom, dyn, X, E, mode):
    n = len(U)
    S, BT = torus_basis(X, E, md, mode)
    names = S['names']
    prow = S['prow']
    idx = {u: i for i, u in enumerate(U)}
    if mode == "dynamic":
        rows = list(hom)
        for sid, r in dyn:
            r = list(r)
            r[idx[md['sym'][sid]]] -= 1
            rows.append(r)
        BTw = BT
    else:
        rows = list(hom)
        BTw = [v[:n] for v in BT]          # projection on the weights of the unknowns
    assert all(len(v) == n for v in BTw)
    BF, dimF = kernel(rows, n)
    BFr = rows_of(BF)
    dimT = rank_of(BTw)
    incl = all(all(sum(a * b for a, b in zip(r, v)) == 0 for r in rows) for v in BTw)
    pT = rank_of([[v[k] for k in prow] for v in BTw]) if prow else 0
    pF = rank_of([[v[k] for k in prow] for v in BFr]) if prow else 0
    rec = dict(dim_T=dimT, dim_F=dimF, inclusion=incl, equal=(incl and dimF == dimT), pdim_T=pT, pdim_F=pF,
               n_rows=len(rows))
    if not rec['equal']:
        extra, base, r0 = [], list(BTw), rank_of(BTw)
        for v in BFr:
            if rank_of(base + [v]) > r0:
                base.append(v); r0 += 1
                extra.append({names[k]: v[k] for k in range(n) if v[k]})
        moved_T = {k for v in BTw for k in range(n) if v[k]}
        moved_F = {k for v in BFr for k in range(n) if v[k]}
        rec['extra_directions'] = extra
        rec['moved_only_at_ODE_level'] = sorted(names[k] for k in moved_F - moved_T)
    if mode == "dynamic":
        rec['hnf_sha256'] = hashlib.sha256(json.dumps(BFr).encode()).hexdigest()
    return rec


def run_model(repo, fname, tmpdir, emit=None):
    """Tier 2 first (its record is emitted as a partial result), then tier 1 (v0.3)."""
    E, X = modules(repo)
    path = os.path.join(repo, CACHE, fname)
    t0 = time.time()
    md = load_declared(E, X, path, tmpdir)
    U, F, notes = build_ode(E, md, path)
    out = dict(file=fname, n_unknowns=len(U), n_species=len(F), notes=notes,
               uses_time=any(E.TIME in f.free_symbols for _, f in F))
    for sid, f in F:
        if not f == 0 and not f.is_rational_function(*U):
            out.update(status="nonrational", reason=nonrational_reason(f, U), seconds=round(time.time() - t0, 2))
            return out
    out['zero_rhs_species'] = [sid for sid, f in F if f == 0]
    S, BT = torus_basis(X, E, md, "dynamic")
    S2, BT2 = torus_basis(X, E, md, "steady")
    BTw = [v[:len(U)] for v in BT2]
    try:
        out["modp"] = modp_bound(U, F, E.TIME, BT, BTw, md["sym"])
    except NotEvaluable as e:
        out['modp'] = dict(status=f"not evaluable: {e}")
    for mode, B in (("dynamic", BT), ("steady", BTw)):
        dT = rank_of(B)
        up = out['modp'].get(f"{mode}_upper")
        out[mode] = dict(dim_T=dT, dim_F=None, modp_upper=up, certified_equal=(up is not None and up == dT))
    out.update(status="ok", tier1="not computed: process ended before tier 1 finished",
               seconds=round(time.time() - t0, 2))
    if emit:
        emit(dict(out, _partial=True))
    methods = []
    try:
        hom, dyn, why = constraints(U, F, E.TIME, methods)
    except TooLarge as e:
        out['tier1'] = f"not computed: expansion too large ({e})"
        return out
    assert why is None
    out['tier1'] = "done"
    out['reduction'] = sorted(set(methods))
    for mode in MODES:
        out[mode] = compare(U, md, hom, dyn, X, E, mode)
    out['seconds'] = round(time.time() - t0, 2)
    return out


MEM_LIMIT = 3 * 2 ** 30      # address-space cap per model process (v0.3)


def _child(repo, fname, tmpdir, q):
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEM_LIMIT, MEM_LIMIT))
    try:
        r = run_model(repo, fname, tmpdir, emit=lambda d: q.put(json.dumps(d, default=str)))
    except MemoryError:
        r = dict(file=fname, _memory=True)
    except Exception as e:
        r = dict(file=fname, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    if r is not None:
        q.put(json.dumps(r, default=str))


def run(a):
    rp = os.path.join(a.repo, RESULTS)
    if not sha_file(rp) == RESULTS_SHA:
        sys.exit("results hash mismatch")
    modules(a.repo)
    files = [json.loads(l)['file'] for l in open(rp) if json.loads(l)['status'] == "ok"]
    if a.only:
        files = [f for f in files if f in a.only.split(",")]
    done = {json.loads(l)['file'] for l in open(a.out)} if a.resume and os.path.exists(a.out) else set()
    todo = [f for f in files if f not in done]
    os.makedirs(a.tmp, exist_ok=True)
    ctx = mp.get_context("fork")
    active = []
    with open(a.out, "a") as fo:
        while todo or active:
            while todo and len(active) < a.jobs:
                f = todo.pop(0); q = ctx.Queue()
                p = ctx.Process(target=_child, args=(a.repo, f, a.tmp, q)); p.start()
                active.append((p, q, f, time.time(), None))
            still = []
            for p, q, f, t0, last in active:
                line = None
                while line is None:
                    try:
                        msg = q.get(timeout=0.05)
                    except Exception:
                        break
                    m = json.loads(msg)
                    if m.get('_partial'):
                        last = msg
                    elif m.get('_memory'):
                        memo = "memory limit (3 GiB) reached in tier 1"
                        if last:
                            r = json.loads(last); r.pop('_partial'); r['tier1'] = f"not computed: {memo}"
                            line = json.dumps(r)
                        else:
                            line = json.dumps(dict(file=f, status="error", reason=memo))
                    else:
                        line = msg
                if line is None:
                    why = None
                    if not p.is_alive():
                        why = f"process exit {p.exitcode}" + (" (FLINT allocation failure under the 3 GiB cap)"
                                                              if p.exitcode == -6 else "")
                    elif time.time() - t0 > TIMEOUT:
                        p.kill(); why = f"time limit {TIMEOUT} s"
                    if why:
                        if last:
                            r = json.loads(last); r.pop('_partial')
                            r['tier1'] = f"not computed: {why}"
                            line = json.dumps(r)
                        else:
                            line = json.dumps(dict(file=f, status="timeout" if why.startswith("time") else "error",
                                                   reason=why))
                if line is None:
                    still.append((p, q, f, t0, last)); continue
                p.join(2)
                if p.is_alive():
                    p.kill()
                fo.write(line + "\n"); fo.flush()
                r = json.loads(line)
                print(f"{f} {r['status']} {r.get('seconds')} {r.get('tier1', '')[:40]}", flush=True)
            active = still
            time.sleep(0.05)


def summarize(a):
    R = [json.loads(l) for l in open(a.summarize)]
    L = []; P = L.append
    from collections import Counter
    P(f"models {len(R)}: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r['status'] for r in R).items())))
    P("non-rational reasons: " + str(dict(Counter(r.get('reason') for r in R if r['status'] == 'nonrational'))))
    for r in R:
        if r['status'] in ("error", "timeout"):
            P(f"  {r['file']}: {r['status']} {r.get('reason', '')}")
    ok = [r for r in R if r['status'] == "ok"]
    t1 = [r for r in ok if r['tier1'] == "done"]
    t2 = [r for r in ok if not r['tier1'] == "done"]
    P(f"rational models {len(ok)}: tier 1 (exact Hubert-Labahn) computed in {len(t1)}, not computed (size bound) in {len(t2)}")
    P(f"stoichiometry: exact value equals the engine's double in {sum(1 for r in ok if not r['notes']['stoich_mismatch'])} of {len(ok)}")
    P(f"time-dependent right-hand sides: {sum(1 for r in ok if r['uses_time'])}; reduction via SymPy fallback: "
      f"{sum(1 for r in t1 if 'sympy' in r.get('reduction', []))}")
    nev = [r['file'] for r in ok if 'status' in r.get('modp', {})]
    P(f"tier 2 not evaluable mod p: {len(nev)} {nev}")
    for mode in MODES:
        P(f"\n== {mode}")
        P(f"tier 1: inclusion g_T in g_F holds in {sum(1 for r in t1 if r[mode]['inclusion'])} of {len(t1)}")
        eq = [r for r in t1 if r[mode]['equal']]
        gaps = [r for r in t1 if not r[mode]['equal']]
        P(f"tier 1: g_T = g_F in {len(eq)} of {len(t1)}; gaps {len(gaps)}")
        for r in gaps:
            x = r[mode]
            P(f"  {r['file']}: dim {x['dim_T']} -> {x['dim_F']}, parameter-acting {x['pdim_T']} -> {x['pdim_F']}; "
              f"moved only at ODE level: {x.get('moved_only_at_ODE_level')}")
            for d in x.get('extra_directions', [])[:3]:
                P(f"     extra direction: {d}")
        c = Counter()
        for r in t1:
            up = r.get('modp', {}).get(f"{mode}_upper")
            c['not evaluable' if up is None else 'equal' if up == r[mode]['dim_F'] else
              'above' if up > r[mode]['dim_F'] else 'BELOW (error)'] += 1
        P(f"tier 2 versus tier 1 (mod-p bound vs dim g_F): {dict(c)}")
        for r in t1:
            up = r.get('modp', {}).get(f"{mode}_upper")
            if up is not None and not up == r[mode]['dim_F']:
                P(f"  {r['file']}: dim g_F {r[mode]['dim_F']}, mod-p bound {up}")
        ce = [r for r in t2 if r[mode].get('certified_equal')]
        P(f"tier 2 only: g_T = g_F certified in {len(ce)} of {len(t2)}")
        for r in t2:
            if not r[mode].get('certified_equal'):
                P(f"  {r['file']}: dim g_T {r[mode]['dim_T']}, mod-p bound {r[mode].get('modp_upper')} (candidate gap or not evaluable)")
        P(f"OVERALL {mode}: g_T = g_F established in {len(eq) + len(ce)} of {len(ok)} rational models; "
          f"exact gaps {len(gaps)}; unresolved {len(t2) - len(ce)}")
    bad = [r['file'] for r in ok if r.get('modp', {}).get('g_T_satisfies_dynamic') is False
           or r.get('modp', {}).get('g_T_satisfies_steady') is False]
    P(f"\nconsistency: g_T basis violates the mod-p system in {len(bad)} models {bad}")
    secs = sorted(r.get('seconds') or 0 for r in R if r['status'] in ("ok", "nonrational"))
    if secs:
        P(f"seconds: median {secs[len(secs)//2]}, max {secs[-1]}, total {round(sum(secs), 1)}")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if a.summary_out:
        open(a.summary_out, "w").write(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--out"); ap.add_argument("--only")
    ap.add_argument("--resume", action="store_true"); ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_ode_scaling"))
    ap.add_argument("--summarize"); ap.add_argument("--summary-out")
    a = ap.parse_args()
    if a.summarize:
        summarize(a)
    elif a.out:
        run(a)
    else:
        ap.error("--out or --summarize required")
