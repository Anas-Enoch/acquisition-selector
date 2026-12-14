#!/usr/bin/env python3
"""
torus_selector.py — symmetry-breaking measurement selection for pathway models (scaling / torus symmetries).

Model: mass-action network  dx/dt = N diag(k) x^Y  (species x, rate constants k).
A one-parameter scaling group x_i -> e^{t a_i} x_i, k_r -> e^{t b_r} k_r, time -> e^{t g} time is a symmetry iff
  dynamic mode : a_i - g = b_r + y_r . a   for every (i, r) with N_ir != 0          (g = 0 if time units are known)
  steady  mode : b_r + y_r . a = s_i       for every (i, r) with N_ir != 0, s_i free (steady-state equations)
The solutions form an abelian Lie algebra g (the Lie algebra of the scaling torus). Exact rational arithmetic (sympy).

Measurements are monomials y = c * x^mu. With KNOWN scale c (absolute quantification, or a ratio of two absolutely
comparable signals) the output is invariant only if mu . a = 0: one linear functional v_mu on g. With UNKNOWN scale
(relative / untargeted intensity) c absorbs the scaling: no constraint.

Theorem A (linear matroid). Residual symmetry after measuring S:  dim g_S = dim g - rank{v_mu : mu in S}.
  The rank function is that of a linear matroid, so greedy (add any measurement that raises the rank) is exactly
  optimal for every budget B, and the minimum number of measurements that break all scaling symmetries equals
  rank{v_mu : all mu} (= dim g when the candidate functionals span g*).
Proposition B (parameter-only objective is not submodular). The dimension of the symmetry acting on rate constants,
  dim b(g_S) = dim b(g) - [rank(S) - rank_K(S)],  K = {w in g : b(w) = 0},
  admits synergy: two measurements can each break nothing on the parameters but jointly break a parameter symmetry.
  Exact criterion: all parameter symmetries are broken iff K^perp is contained in span{v_mu : mu in S}.
"""
import itertools
import sympy as sp


def symmetry_algebra(species, reactions, mode="dynamic", time_known=True):
    m, R = len(species), len(reactions)
    idx = {s: i for i, s in enumerate(species)}
    a = sp.symbols(f"a0:{m}"); b = sp.symbols(f"b0:{R}"); g = sp.Symbol("g")
    s_ = sp.symbols(f"s0:{m}")
    eqs = []
    for r, (lhs, rhs) in enumerate(reactions):
        ya = sum(c * a[idx[sp_]] for sp_, c in lhs.items())
        net = {sp_: rhs.get(sp_, 0) - lhs.get(sp_, 0) for sp_ in set(lhs) | set(rhs)}
        for sp_, n in net.items():
            if n == 0:
                continue
            i = idx[sp_]
            eqs.append((a[i] - g) - (b[r] + ya) if mode == "dynamic" else s_[i] - (b[r] + ya))
    if mode == "dynamic" and time_known:
        eqs.append(g)
    unknowns = list(a) + list(b) + ([g] if mode == "dynamic" else list(s_))
    A = sp.Matrix([[sp.diff(e, u) for u in unknowns] for e in eqs])
    basis = A.nullspace()                      # columns span g in (a, b, g|s) coordinates
    G = sp.Matrix.hstack(*basis) if basis else sp.zeros(len(unknowns), 0)
    return G, m, R


def functional(mu, m, G, flux=None):
    """Row vector: measurement functional restricted to g (coordinates in the basis of g).
    mu: {species index: exponent} for an absolutely scaled monomial in concentrations.
    flux: optional reaction index r, for a measured flux k_r x^{y_r} (then mu must hold y_r)."""
    row = sp.zeros(1, G.rows)
    for i, c in mu.items():
        row[0, i] = c
    if flux is not None:
        row[0, m + flux] = 1
    return row * G


def rank(rows):
    return sp.Matrix.vstack(*rows).rank() if rows else 0


def greedy(cands, B):
    chosen, rows = [], []
    for _ in range(B):
        best = None
        for name, v in cands.items():
            if name in chosen:
                continue
            if rank(rows + [v]) > rank(rows):
                best = name; break
        if best is None:
            break
        chosen.append(best); rows.append(cands[best])
    return chosen, rank(rows)


def param_symmetry_dim(Gs, m):
    """dim of the projection of the residual algebra onto rate-constant coordinates."""
    return Gs[m:m + (Gs.rows - m), :].rank() if Gs.cols else 0


def residual(G, rows):
    if not rows:
        return G
    C = sp.Matrix.vstack(*rows)               # constraints on coordinates of g
    ns = C.nullspace()
    return G * sp.Matrix.hstack(*ns) if ns else sp.zeros(G.rows, 0)
