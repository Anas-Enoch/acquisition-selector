"""agg_ranks.py — exact ranks of coordinate projections of a basis carried by an endpoint record (specification v0.2, section 5.3).
Pure Fraction arithmetic; no SymPy, no floating point. A basis is a list of {coordinate: "rational string"}."""
from fractions import Fraction


class RankError(ValueError):
    pass


def _rank(rows):
    m = [list(r) for r in rows if any(r)]
    if not m:
        return 0
    ncol = len(m[0]); r = 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c] / m[r][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        r += 1
        if r == len(m):
            break
    return r


def _nullspace(rows, ncol):
    """basis of {c : rows · c = 0} over Q, rows given as lists of length ncol"""
    m = [list(r) for r in rows]
    piv_cols = []; r = 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        p = m[r][c]; m[r] = [a / p for a in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        piv_cols.append(c); r += 1
        if r == len(m):
            break
    free = [c for c in range(ncol) if c not in piv_cols]
    basis = []
    for fc in free:
        v = [Fraction(0)] * ncol; v[fc] = Fraction(1)
        for i, pc in enumerate(piv_cols):
            v[pc] = -m[i][fc]
        basis.append(v)
    return basis


def matrix(g, coords):
    params, states = coords["parameters"], coords["states"]
    known = set(params) | set(states)
    for v in g:
        extra = set(v) - known
        if extra:
            raise RankError(f"basis entry on coordinates not listed: {sorted(extra)}")
    try:
        P = [[Fraction(str(v.get(p, "0"))) for v in g] for p in params]
        S = [[Fraction(str(v.get(s, "0"))) for v in g] for s in states]
    except (ValueError, ZeroDivisionError) as e:
        raise RankError(f"basis entry is not a rational number: {e}")
    return P, S


def projected_ranks(g, coords):
    """(rank of the parameter rows of g, rank of the parameter rows of g ∩ {w_x = 0})"""
    if not g:
        return 0, 0
    P, S = matrix(g, coords)
    k = len(g)
    alg = _rank(P)
    N = _nullspace(S, k) if S else [[Fraction(int(i == j)) for i in range(k)] for j in range(k)]
    if not N:
        return alg, 0
    PN = [[sum(row[i] * n[i] for i in range(k)) for n in N] for row in P]
    return alg, _rank(PN)
