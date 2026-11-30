#!/usr/bin/env python3
"""
bm2a_exceptions.py — TORUS-BM2-A: adjudicate the numeric-vs-symbolic Lie-algebra mismatches. Read-only w.r.t. results.

For each listed model and data regime (dynamic, steady):
  g_rxn : the engine's reaction-wise algebra (every reaction rate homogeneous), rebuilt EXACTLY (sympy, rationals).
  g_ODE : an exact summed-term algebra (reported as dim_g_ode / dim_g_sum). Each right-hand side f_i = sum_r N_ir v_r
          is expanded with SBML decimals as exact rationals, so identical terms from different reactions cancel, and
          every remaining term must carry weight w(x_i) (dynamic) or s_i (steady). g_rxn <= g_sum <= true ODE
          algebra; common-denominator cancellation is not attempted (polynomial GCDs were intractable on large models).
  H     : the engine's numeric null space (multi-scale, as in v4.x).
Every basis direction of g_ODE not in g_rxn, and every numeric direction of H not in g_ODE, is tested by a finite
transformation f_i(lambda^w .) = lambda^{s_i} f_i(.) at 3 random points in 60-digit arithmetic (mpmath):
  residual < 1e-40  -> the identity holds at that precision (certificate of an exact symmetry, together with the
                        exact algebra that produced it);
  residual > 1e-10  -> a disproof (the identity fails at a point; NOT a symmetry).
Labels: EXACT_MISSED_SYMMETRY, NUMERICAL_ARTIFACT, CONSISTENT, UNRESOLVED.
Writes EXCEPTION_REGISTER.json and SYMMETRY_CERTIFICATES.json.

Usage: python3 bm2a_exceptions.py --engine /path/to/biomodels_torus.py --cache cache_dir --models 217 246 ... --out dir
"""
import argparse, importlib.util, json, math, signal
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp


class TO(BaseException):
    pass


def _alarm(*a):
    raise TO()


def load_engine(path):
    spec = importlib.util.spec_from_file_location("torus_engine", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def exact_null(cons, unknowns):
    if not cons:
        return [sp.Matrix([1 if j == i else 0 for j in range(len(unknowns))]) for i in range(len(unknowns))]
    A = sp.Matrix([[sp.nsimplify(c.coeff(u), rational=True) if c.has(u) else 0 for u in unknowns] for c in cons])
    return A.nullspace()


def lin_constraints(exprs, unknowns):
    out = []
    for e in exprs:
        e = sp.expand(e)
        if e != 0:
            out.append(e)
    return out


def ode_algebra(bt, md, alg, mode, budget_s):
    """Exact ODE-level constraints from canonical numerator/denominator homogeneity."""
    W = {}
    for s in md['used']:
        W[s] = alg['wv'].get(s, sp.Integer(0))
    for s in alg['wv']:
        W[s] = alg['wv'][s]
    W[bt.TIME] = sp.Integer(0)
    cons, info = [], {}
    for sid in alg['touched']:
        f = sp.Add(*[r['stoich'].get(sid, 0) * r['expr'] for r in md['rxns'] if r['stoich'].get(sid, 0)])
        f = sp.nsimplify(f, rational=True) if f.has(sp.Float) else f
        f = sp.expand(f)                    # identical terms from different reactions cancel here
        local = []
        if f == 0:                          # f_i identically zero: no constraint from this species
            info[sid] = "f identically 0"
            continue
        wf = bt.weight(f, W, local)         # every remaining term must carry the same weight
        cons += local
        lhs = alg['wv'][md['sym'][sid]] if mode == "dynamic" else alg['svars'][sid]
        cons.append(sp.expand(wf - lhs))
    return lin_constraints(cons, alg['unknowns']), info


def rhs_mp(bt, md, alg):
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    args = [bt.TIME] + used
    fs = []
    for sid in alg['touched']:
        f = sp.Add(*[r['stoich'].get(sid, 0) * r['expr'] for r in md['rxns'] if r['stoich'].get(sid, 0)])
        fs.append(sp.nsimplify(f, rational=True) if f.has(sp.Float) else f)   # SBML decimals as exact rationals
    F = sp.lambdify(args, fs, modules="mpmath")
    return args, F


def to_mp(w):
    if isinstance(w, sp.Rational):
        return mp.mpf(int(w.p)) / int(w.q)
    if isinstance(w, sp.Basic):
        return mp.mpf(str(sp.N(w, 70)))
    return mp.mpf(float(w))


def finite_test(bt, md, alg, mode, args, F, vec, rng, npts=3):
    """max over points/species of |f_i(lambda^w x) - lambda^{s_i} f_i(x)| / sum|terms| in 60-digit arithmetic."""
    mp.mp.dps = 60
    lam = mp.e ** mp.mpf("0.3")
    def wcol(s):
        return vec[alg['idx'][alg['wv'][s]]] if s in alg['wv'] else 0
    wa = [0] + [wcol(s) for s in args[1:]]
    si = [vec[alg['idx'][alg['wv'][md['sym'][sid]]]] if mode == "dynamic" else vec[alg['idx'][alg['svars'][sid]]]
          for sid in alg['touched']]
    worst = mp.mpf(0)
    for _ in range(npts):
        vals = [mp.mpf(1)] + [mp.e ** mp.mpf(float(rng.uniform(-1, 1))) for _ in args[1:]]
        v0 = F(*vals)
        v1 = F(*[v * lam ** to_mp(w) for v, w in zip(vals, wa)])
        for i in range(len(si)):
            s_i = to_mp(si[i])
            scale = abs(v0[i]) + abs(v1[i]) + mp.mpf(10) ** -55
            worst = max(worst, abs(v1[i] - lam ** s_i * v0[i]) / scale)
    return float(worst)


def rref_rows(M, tol=1e-9):
    """Reduced row echelon form (partial pivoting) of a k x n matrix whose rows span a subspace."""
    A = np.array(M, float).copy(); k, n = A.shape; r = 0
    for c in range(n):
        if r == k:
            break
        p = r + int(np.argmax(np.abs(A[r:, c])))
        if abs(A[p, c]) < tol:
            continue
        A[[r, p]] = A[[p, r]]; A[r] /= A[r, c]
        for i in range(k):
            if i != r:
                A[i] -= A[i, c] * A[r]
        r += 1
    return A[:r]


def spans(A, B, tol=1e-6):
    """Is col-span(B) inside col-span(A)?"""
    if B.shape[1] == 0:
        return True
    if A.shape[1] == 0:
        return False
    Q, _ = np.linalg.qr(A)
    return float(np.linalg.norm(B - Q @ (Q.T @ B)) / max(np.linalg.norm(B), 1e-300)) < tol


def numeric_H(bt, md, alg, mode, seed):
    cap = {}
    orig = bt.nullspace
    def spy(A, tol=bt.RANK_TOL):
        H, info = orig(A, tol)
        if tol == 1e-7:
            cap['H'] = H
        return H, info
    bt.nullspace = spy
    try:
        res = bt.numeric_algebra(md, alg, mode, np.random.default_rng(seed))
    finally:
        bt.nullspace = orig
    return cap.get('H'), res


def adjudicate(bt, path, mode, seed, budget_s):
    md = bt.load(path); bt.fix_exponents(md)
    alg = bt.algebra(md, mode)
    rng = np.random.default_rng(seed)
    # exact reaction-wise algebra
    W = dict(alg['wv']); W[bt.TIME] = sp.Integer(0)
    for s in md['used']:
        W.setdefault(s, sp.Integer(0))
    cons_r = []
    for r in md['rxns']:
        c_r = bt.weight(r['expr'], W, cons_r)
        for sid, n in r['stoich'].items():
            if sid in md['dyn'] and n != 0:
                lhs = alg['wv'][md['sym'][sid]] if mode == "dynamic" else alg['svars'][sid]
                cons_r.append(sp.expand(lhs - c_r))
    g_rxn = exact_null(lin_constraints(cons_r, alg['unknowns']), alg['unknowns'])
    cons_o, info = ode_algebra(bt, md, alg, mode, budget_s)
    g_ode = exact_null(cons_o, alg['unknowns'])
    Gr = np.array([[float(x) for x in v] for v in g_rxn]).T if g_rxn else np.zeros((len(alg['unknowns']), 0))
    Go = np.array([[float(x) for x in v] for v in g_ode]).T if g_ode else np.zeros((len(alg['unknowns']), 0))
    H, res = numeric_H(bt, md, alg, mode, seed)
    args, F = rhs_mp(bt, md, alg)
    rec = dict(mode=mode, dim_g_rxn=len(g_rxn), dim_g_sum=len(g_ode), dim_g_ode=len(g_ode), dim_numeric=None if H is None else int(H.shape[1]),
               engine_dim_g=int(alg['G'].shape[1]), g_rxn_inside_g_ode=spans(Go, Gr), zero_rhs_species=info)
    certs = []
    # 1. every g_rxn basis vector: finite test (should hold)
    rec['g_rxn_max_residual_60d'] = max((finite_test(bt, md, alg, mode, args, F, list(v), rng) for v in g_rxn), default=0.0)
    # 2. g_ode directions beyond g_rxn: exact basis of the complement, certified
    extra_exact = []
    if len(g_ode) > len(g_rxn):
        M = sp.Matrix.hstack(*g_rxn) if g_rxn else sp.zeros(len(alg['unknowns']), 0)
        for v in g_ode:
            Mv = sp.Matrix.hstack(M, v) if M.shape[1] else v
            if Mv.rank() > (M.rank() if M.shape[1] else 0):
                M = Mv
                r = finite_test(bt, md, alg, mode, args, F, list(v), rng)
                names = {(md['names'].get(sp.Symbol(str(u)[2:], positive=True), str(u)) if str(u).startswith("w_v") else str(u)): str(c)
                         for u, c in zip(alg['unknowns'], v) if c != 0}
                extra_exact.append(dict(direction=names, residual_60d=r, holds=r < 1e-40))
    rec['extra_exact_directions'] = extra_exact
    certs += [dict(model=Path(path).stem, mode=mode, **e) for e in extra_exact]
    # 3. numeric directions outside g_ode: disprove
    artifacts = []
    if H is not None and H.shape[1]:
        P = np.eye(H.shape[0]) - (Go @ np.linalg.pinv(Go) if Go.shape[1] else 0)
        u_, sv, _ = np.linalg.svd(P @ H)
        for k in range(int((sv > 1e-6).sum())):
            v = u_[:, k] / max(np.abs(u_[:, k]).max(), 1e-12)
            r_float = finite_test(bt, md, alg, mode, args, F, list(v), rng)
            # rational reconstruction of the direction (an exact symmetry has small rational weights)
            vq = [sp.nsimplify(float(x), rational=True, tolerance=1e-7) for x in v]
            ok = all(abs(float(q) - float(x)) < 1e-7 and (q.q if isinstance(q, sp.Rational) else 10**9) < 1000 for q, x in zip(vq, v))
            r_rat = finite_test(bt, md, alg, mode, args, F, vq, rng) if ok else None
            artifacts.append((r_float, r_rat))
    rec['numeric_outside_g_ode_residuals_60d'] = [a_[0] for a_ in artifacts]
    rec['numeric_outside_g_ode_rational_residuals_60d'] = [a_[1] for a_ in artifacts]
    artifacts = [a_[0] if a_[1] is None else a_[1] for a_ in artifacts]
    rec['numeric_H_contains_g_rxn'] = None if H is None else spans(H, Gr)
    rec['numeric_H_rref_certified'] = None
    if H is not None and H.shape[1]:
        R = rref_rows(H.T)
        res_rows = []
        for row in R:
            q = [sp.nsimplify(float(x), rational=True, tolerance=1e-8) for x in row]
            good = all(abs(float(qq) - float(x)) < 1e-8 and (qq.q if isinstance(qq, sp.Rational) else 10**9) < 1000 for qq, x in zip(q, row))
            res_rows.append(finite_test(bt, md, alg, mode, args, F, q, rng) if good else None)
        rec['numeric_H_rref_residuals_60d'] = res_rows
        rec['numeric_H_rref_certified'] = bool(all(r is not None and r < 1e-40 for r in res_rows))
    rec['numeric_H_equals_g_ode'] = None if H is None else bool(H.shape[1] == Go.shape[1] and spans(H, Go) and spans(Go, H))
    # label (v2): rational-direction residuals are exact tests; float-direction residuals have a 1e-11 floor
    pairs = list(zip(rec['numeric_outside_g_ode_residuals_60d'], rec['numeric_outside_g_ode_rational_residuals_60d']))
    cls = []
    for rf, rq in pairs:
        if rq is not None and rq < 1e-40:
            cls.append("exact")
        elif rq is not None:
            cls.append("near" if rq < 1e-6 else "artifact")
        elif rf <= 1e-11:
            cls.append("undecided")
        else:
            cls.append("near" if rf < 1e-6 else "artifact")
    rec['numeric_outside_classes'] = cls
    extra_ok = all(e['holds'] for e in extra_exact)
    if rec['numeric_H_rref_certified'] and rec['dim_numeric'] > rec['dim_g_rxn']:
        lab = "EXACT_MISSED_SYMMETRY"
    elif "undecided" in cls or not extra_ok:
        lab = "UNRESOLVED"
    elif (extra_exact or "exact" in cls) and not ({"near", "artifact"} & set(cls)):
        lab = "EXACT_MISSED_SYMMETRY"
    elif extra_exact or "exact" in cls:
        lab = "EXACT_MISSED_SYMMETRY + " + ("NEAR_SYMMETRY" if "near" in cls else "NUMERICAL_ARTIFACT")
    elif "near" in cls:
        lab = "NEAR_SYMMETRY"
    elif "artifact" in cls:
        lab = "NUMERICAL_ARTIFACT"
    elif rec['numeric_H_contains_g_rxn'] is False and rec['g_rxn_max_residual_60d'] < 1e-40:
        lab = "NUMERICAL_ARTIFACT"
    else:
        lab = "CONSISTENT"
    rec['label'] = lab
    return rec, certs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True); ap.add_argument("--cache", required=True)
    ap.add_argument("--models", nargs="+", required=True); ap.add_argument("--out", default="bm2a_out")
    ap.add_argument("--seed", type=int, default=20261012); ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    bt = load_engine(a.engine)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    signal.signal(signal.SIGALRM, _alarm)
    register, certs = {}, []
    for m in a.models:
        mid = m if m.startswith("BIOMD") else f"BIOMD{int(m):010d}"
        path = Path(a.cache) / f"{mid}.xml"
        register[mid] = {}
        for mode in ("dynamic", "steady"):
            signal.alarm(a.timeout)
            try:
                rec, c = adjudicate(bt, path, mode, a.seed, a.timeout); certs += c
            except TO:
                rec = dict(mode=mode, label="UNRESOLVED", reason=f"timeout {a.timeout}s")
            except Exception as e:
                rec = dict(mode=mode, label="UNRESOLVED", reason=f"{type(e).__name__}: {e}"[:200])
            finally:
                signal.alarm(0)
            register[mid][mode] = rec
            print(f"{mid} {mode}: {rec['label']} | g_rxn {rec.get('dim_g_rxn')} g_ODE {rec.get('dim_g_ode')} numeric {rec.get('dim_numeric')}"
                  f" | g_rxn residual {rec.get('g_rxn_max_residual_60d', float('nan')):.1e}"
                  f" | extra exact {[round(math.log10(e['residual_60d'] + 1e-300)) for e in rec.get('extra_exact_directions', [])]}"
                  f" | numeric-outside residuals {[f'{r:.1e}' for r in rec.get('numeric_outside_g_ode_residuals_60d', [])]}"
                  + (f" | {rec.get('reason')}" if rec.get('reason') else ""), flush=True)
    (out / "EXCEPTION_REGISTER.json").write_text(json.dumps(register, indent=1, default=str))
    (out / "SYMMETRY_CERTIFICATES.json").write_text(json.dumps(certs, indent=1, default=str))


if __name__ == "__main__":
    main()
