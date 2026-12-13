"""TORUS semantic verification harness v3 (amendments A2, A3), layer 2: the identifiability-contract manifest and block L2-C.

Manifest: one row per symbol, SBML side from the libSBML-only reader (sv_core.sbml_info), TORUS side from the engine's
model dictionary. Verdicts follow v0.2 part III and v0.3 section 5 (provisions K1-K9).
L2-C: the part of the detected algebra that preserves the relaxed initial assignments, as a subspace (v0.3 section 2,
amendment A1). It uses the frozen exact census module for the weight constraints and the engine's weight calculus for
non-rational expressions, and is therefore a TORUS-side diagnostic, not an independent check."""
from fractions import Fraction
import random
import mpmath, sympy as sp


# --------------------------------------------------------------------------------------------------- manifest
def ia_class(target, info, unknown):
    deps = info["ia"][target]["deps"]
    if any(d in info["ia"] for d in deps):
        return "chained"
    unk = [d for d in deps if d in unknown or (d in info["params"] and d not in info["ia"]) or d in info["species"]]
    if not unk:
        return "value-setting"
    if any(d in info["comps"] for d in deps):
        return "mixed"
    if target in info["species"]:
        return "S-P"
    return "P-S" if any(d in info["species"] for d in deps) else "P-P"


def manifest(info, md, jl_roles=None, drop_ia=()):
    """Rows keyed by symbol. `drop_ia` removes initial-assignment records on the SBML side (mutation 11 only)."""
    kept = {r["id"] for r in md["rxns"]}
    used = {md["names"][s] for s in md.get("used", set()) if s in md["names"]}
    fixed = set(md.get("fixed_exponent_params", []))
    exponent_names = set().union(*[set(info["reactions"][r]["exponent_names"]) for r in kept]) if kept else set()
    changed = {s for r in kept for s in info["reactions"][r]["net"]}
    removed = [r for r in info["reactions"] if r not in kept]
    in_removed = set().union(*[set(info["reactions"][r]["names"]) | set(info["reactions"][r]["net"]) for r in removed]) if removed else set()
    in_kept = set().union(*[set(info["reactions"][r]["names"]) | set(info["reactions"][r]["net"]) for r in kept]) if kept else set()
    # a compartment also enters the analysed system through the division by V_i in Eq. (1)
    vol_comps = {info["species"][s]["comp"] for s in md["dyn"] if not info["species"][s]["hosu"]}
    symbols = list(info["species"]) + list(info["params"]) + list(info["comps"]) + \
        [f"{rid}::{lid}" for rid, r in info["reactions"].items() for lid in r["locals"]]
    unknown = {n for n in used if not md["kinds"].get(n) == "compartment"} | set(md["dyn"])
    rows = {}
    for n in symbols:
        role = "species" if n in info["species"] else "compartment" if n in info["comps"] else "local parameter" if "::" in n else "parameter"
        row = dict(sbml_role=role, constraint=None, depends=None, klass=None, provision=None, absent=False)
        if n in info["rules"]:
            row.update(constraint="assignment rule", depends=info["rules"][n]["deps"])
        elif n in info["ia"] and n not in drop_ia:
            row.update(constraint="initial assignment", depends=info["ia"][n]["deps"], klass=ia_class(n, info, unknown))
        # ---- TORUS role
        if n in md["dyn"]:
            t = "state"
        elif n in fixed:
            t = "fixed number"
        elif n in info["rules"]:
            t = "substituted expression"
        elif n in used or (role == "compartment" and n in vol_comps):
            # a compartment that occurs in no kinetic law has no engine symbol: it enters only as the number V_i
            kind = md["kinds"].get(n, "compartment" if role == "compartment" else None)
            t = "known constant" if kind == "compartment" else "free parameter"
        else:
            t = "absent"
        row["torus_role"] = t
        # ---- transformation, provision, verdict
        if t == "state":
            row["initial_condition"] = "unknown"
            sp_ = info["species"].get(n)
            if sp_ is None or sp_["boundary"] or sp_["constant"]:
                row.update(transformation="preserved", verdict="INCONSISTENT", why="a state that is not a floating species (K2, K6)")
            elif n in changed:
                row.update(transformation="preserved", provision="K2", verdict="CONFORMING")
            else:
                row.update(transformation="preserved", verdict="UNDOCUMENTED", why="a state that no kept reaction changes; 'dynamic species' is not defined in the text")
        elif t == "fixed number":
            if n in exponent_names:
                row.update(transformation="fixed", provision="K4", verdict="CONFORMING")
            else:
                row.update(transformation="fixed", verdict="INCONSISTENT", why="fixed, but it occurs in no exponent (K4, K6)")
        elif t == "substituted expression":
            row.update(transformation="substituted", provision="K1", verdict="CONFORMING")
        elif t == "known constant":
            if info["comps"][n]["size"] is None:
                row.update(transformation="fixed", verdict="UNDOCUMENTED", why="unset compartment size taken as 1.0")
            else:
                row.update(transformation="preserved", provision="K5", verdict="CONFORMING")
        elif t == "free parameter":
            if role == "compartment":
                row.update(transformation="relaxed", verdict="INCONSISTENT", why="a compartment size treated as unknown (K5)")
            elif row["constraint"] == "initial assignment":
                row.update(transformation="relaxed", verdict="UNDOCUMENTED", why="initial assignment evaluated, then the target is free")
            elif role == "species" and info["species"][n]["constant"] and not info["species"][n]["boundary"]:
                row.update(transformation="preserved", verdict="UNDOCUMENTED", why="constant non-boundary species treated as a parameter")
            else:
                row.update(transformation="preserved", provision="K6", verdict="CONFORMING")
        else:                                          # A2, section 7 (with erratum 1): absent is a fact, not a verdict
            row.update(absent=True, transformation="dropped")
            short = n.split("::")[-1] if "::" in n else n
            if short in in_removed and short not in in_kept and "::" not in n:
                row.update(provision="K3", verdict="CONFORMING")
            elif "::" in n and n.split("::")[0] in removed:
                row.update(provision="K3", verdict="CONFORMING")
            elif role == "compartment":
                row.update(provision="K5", verdict="CONFORMING")
            else:
                row.update(verdict="UNDOCUMENTED", why="absent from the analysed system; no provision supports the omission")
        # ---- comparator role
        if jl_roles is not None:
            row["comparator_role"] = jl_roles.get(n, "absent")
            c = row["comparator_role"]
            agree = (t == "state" and c == "state") or (t == "free parameter" and c in ("unknown parameter",)) or \
                    (t in ("known constant", "fixed number", "substituted expression", "absent") and c in ("absent", "inlined number"))
            if not agree and not row["verdict"] == "INCONSISTENT":
                row.update(verdict="INCONSISTENT", why=f"TORUS role '{t}' but comparator role '{c}' (K8)")
        rows[n] = row
    return rows


def manifest_summary(rows):
    out = {}
    for r in rows.values():
        out[r["verdict"]] = out.get(r["verdict"], 0) + 1
    return out


# ------------------------------------------------------------------------------------------------------- L2-C
def _nullspace(rows, n):
    M = sp.Matrix([[sp.Rational(r.get(j, 0).numerator, r.get(j, 0).denominator) if j in r else 0 for j in range(n)] for r in rows]) if rows else sp.zeros(0, n)
    ns = M.nullspace() if rows else [sp.eye(n)[:, j] for j in range(n)]
    return sp.Matrix.hstack(*ns) if ns else sp.zeros(n, 0)


def _exact_rows(target, expr, col):
    """Necessary and sufficient homogeneity conditions for target = expr, expr rational in symbols that are all weights
    we hold (v0.3 section 2, A1 rule 3). Returns rows as dicts column -> Rational, or [] when expr is identically zero."""
    num, den = sp.fraction(sp.cancel(sp.together(expr)))
    if num == 0:
        return []
    syms = sorted(expr.free_symbols, key=str)
    rows, lead = [], []
    for poly in (num, den):
        P = sp.Poly(poly, *syms) if syms else None
        mons = P.monoms() if P is not None else [()]
        for mm in mons[1:]:
            rows.append({col[s]: sp.Integer(a - b) for s, a, b in zip(syms, mm, mons[0]) if not a == b})
        lead.append(dict(zip(syms, mons[0])))
    r = {col[s]: sp.Integer(lead[0].get(s, 0) - lead[1].get(s, 0)) for s in syms}
    r[col[target]] = r.get(col[target], 0) - 1
    rows.append(r)
    return [{k: v for k, v in row.items() if not v == 0} for row in rows if any(not v == 0 for v in row.values())]


def _calculus_rows(E, target, expr, col):
    """Sufficient conditions from the engine's recursive weight calculus (diagonal treatment of every symbol)."""
    W = {s: sp.Symbol(f"W_{s}") for s in set(expr.free_symbols) | {target}}
    cons = []
    w = E.weight(expr, W, cons)
    inv = {v: k for k, v in W.items()}
    rows = []
    for c in cons + [w - W[target]]:
        d = {}
        for term, coef in sp.expand(c).as_coefficients_dict().items():
            if term in inv:
                d[col[inv[term]]] = d.get(col[inv[term]], 0) + sp.nsimplify(coef, rational=True)
            elif not term == 1 or not coef == 0:
                raise ValueError("non-linear condition from the calculus")
        d = {k: v for k, v in d.items() if not v == 0}
        if d:
            rows.append(d)
    return rows


def _compat(G, rows, ncol_g, naux):
    """Columns of G a with C_g G a + C_u u = 0 for some u. Returns a basis matrix of the compatible subspace."""
    d = G.shape[1]
    if not rows or d == 0:
        return G
    C = sp.zeros(len(rows), ncol_g + naux)
    for i, r in enumerate(rows):
        for j, v in r.items():
            C[i, j] = v
    Mx = sp.Matrix.hstack(C[:, :ncol_g] * G, C[:, ncol_g:])
    ns = Mx.nullspace()
    if not ns:
        return sp.zeros(G.shape[0], 0)
    A = sp.Matrix.hstack(*[v[:d, :] for v in ns])
    piv = A.columnspace()
    return G * sp.Matrix.hstack(*piv) if piv else sp.zeros(G.shape[0], 0)


def _describe(G, Gc, prow, names):
    sup = lambda B: sorted(names[i] for i in prow if any(not x == 0 for x in B[i, :])) if B.shape[1] else []
    rk = lambda B: (B.extract(prow, list(range(B.shape[1]))).rank() if B.shape[1] and prow else 0)
    return dict(d=G.shape[1], compatible=Gc.shape[1] if Gc.shape[1] == 0 else Gc.rank(), dpi=rk(G), dpi_compatible=rk(Gc),
                support=sup(G), support_compatible=sup(Gc))


# ------------------------------------------------------------------------- exact witness (amendment A3, section 3)
def _nonrational_parts(e):
    """Maximal subterms of e that are not rational: applied functions, and powers whose exponent is not a rational
    number."""
    if isinstance(e, sp.Function) or (isinstance(e, sp.Pow) and not e.exp.is_Rational):
        return [e]
    out = []
    for a in e.args:
        out += _nonrational_parts(a)
    return out


def _nonzero_algebraic(x):
    """True only when x is an algebraic number proved nonzero by its minimal polynomial."""
    try:
        z = sp.Symbol("z")
        mp_ = sp.minimal_polynomial(x, z)
        return not sp.expand(mp_ - z) == 0
    except Exception:
        return False


def _nonzero_value(v):
    """Elementary exact rules only (A3, section 3, step 4)."""
    if isinstance(v, sp.exp) or v == sp.E:
        arg = v.args[0] if isinstance(v, sp.exp) else sp.Integer(1)
        return arg.is_Rational is True
    if isinstance(v, sp.log):
        a = v.args[0]
        return a.is_Rational is True and a > 0 and not a == 1
    return _nonzero_algebraic(v)


def _single_term(poly_expr, cs):
    """(True, coefficient) when poly_expr is one monomial in the symbols cs."""
    if not cs:
        return True, poly_expr
    P = sp.Poly(sp.expand(poly_expr), *cs)
    terms = P.terms()
    if not len(terms) == 1:
        return False, None
    return True, terms[0][1]


def exact_witness(Gx, names, sym, raw_sub, target, expr, free_all):
    """A constructive exact incompatibility witness for the relation target = expr, searched in the subspace Gx.
    raw_sub: every initial assignment after substitution (target -> expression), used to make the point admissible."""
    parts = _nonrational_parts(expr)
    if not parts or Gx.shape[1] == 0:
        return None, "no non-rational part, or empty subspace"
    argsyms = set().union(*[p.free_symbols for p in parts])
    idx = {sym[n]: i for i, n in enumerate(names)}
    if sym[target] in argsyms or any(a not in idx for a in argsyms):
        return None, "an argument symbol is the target or is not a coordinate of the algebra"
    rows = [list(Gx[idx[a], :]) for a in argsyms]
    K = sp.Matrix(rows).nullspace() if rows else [sp.eye(Gx.shape[1])[:, j] for j in range(Gx.shape[1])]
    if not K:
        return None, "no direction of the subspace has zero weight on the argument symbols"
    cs = [sp.Symbol(f"c{k}", positive=True) for k in range(len(parts))]
    ec = expr.xreplace(dict(zip(parts, cs)))
    if ec.free_symbols & argsyms - set(cs):
        pass                                           # argument symbols outside the parts keep weight 0: they stay fixed
    point = {s_: sp.Integer(1) for s_ in free_all}     # step 2: every free symbol equal to 1
    for _ in range(len(raw_sub) + 1):                  # initial-assignment targets from their own expressions
        for t_, e_ in raw_sub.items():
            if e_.free_symbols <= set(point):
                point[sym[t_]] = sp.simplify(e_.xreplace(point))
    cval = [p.xreplace(point) for p in parts]
    if not all(_nonzero_value(v) for v in cval):
        return None, f"a non-rational subterm has no elementary proof of being nonzero at the point: {cval}"
    for k in K:
        v = Gx * k
        member = sp.Matrix.hstack(Gx, v).rank() == Gx.rank()
        w = {names[i]: sp.Rational(v[i]) for i in range(len(names))}
        wt = w.get(target, 0)
        lam = sp.Integer(2)
        z0 = {s_: point[s_] for s_ in ec.free_symbols if s_ not in cs}
        if not all(s_ in point for s_ in ec.free_symbols - set(cs)):
            continue
        nm = {sym[n]: n for n in names}
        img = {s_: point[s_] * lam ** w.get(nm.get(s_, ""), 0) for s_ in z0}
        R = sp.together(lam ** wt * ec.xreplace(z0) - ec.xreplace(img))
        shown = expr.free_symbols | {sym[target]}
        img_all = {s_: point[s_] * lam ** w.get(nm.get(s_, ""), 0) for s_ in shown}
        num, den = sp.fraction(sp.cancel(R))
        okn, cn = _single_term(num, cs); okd, cd = _single_term(den, cs)
        if okn and okd and _nonzero_algebraic(cn) and _nonzero_algebraic(cd):
            return dict(direction={n: str(x) for n, x in w.items() if not x == 0}, member_of_subspace=member,
                        relation=f"{target} = {expr}", point={str(a): str(b) for a, b in point.items() if a in expr.free_symbols or a == sym[target]},
                        lam=2, image={str(a): str(b) for a, b in img_all.items()},
                        value_the_relation_requires_at_the_image={target: str(expr.xreplace(img_all))},
                        subterms={str(p): str(c) for p, c in zip(parts, cval)},
                        residual_numerator_coefficient=str(cn), residual_denominator_coefficient=str(cd)), "found"
    return None, "no direction of the zero-argument-weight subspace gives a single-term residual"


def l2c(E, X, md, info, mode="dynamic", variant="a", vectorwise=False, seed=20261212):
    S = X.exact_system(E, md, mode)
    names, N, prow = S["names"], S["N"], S["prow"]
    G = _nullspace(S["A"], N)
    sym = {n: sp.Symbol(n.replace("::", "__"), positive=True) for n in list(info["species"]) + list(info["params"]) + list(info["comps"])}
    for n in names:
        sym.setdefault(n, sp.Symbol(n.replace("::", "__").replace(":", "_"), positive=True))
    known = {sym[c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}
    known.update({sym[p]: sp.nsimplify(md["values"][p], rational=True) for p in md.get("fixed_exponent_params", []) if p in sym})
    loc = {str(s): s for s in sym.values()}
    raw = {t: sp.sympify(a["formula"].replace("^", "**"), locals=loc) for t, a in info["ia"].items()}
    out = dict(mode=mode, variant=variant, relations=[], not_applied=[])
    if not raw:
        out.update(_describe(G, G, prow, names), status="no initial assignment"); return out
    unknown = set(names)
    # A1 rule 2: known quantities become their exact values; rule 1: dependent auxiliary targets are substituted
    sub = {t: e.xreplace(known) for t, e in raw.items()}
    aux_targets = [t for t in sub if t not in unknown]
    for _ in range(len(aux_targets) + 1):
        rep = {sym[t]: sub[t] for t in aux_targets}
        sub = {t: sp.simplify(e.xreplace(rep)) if e.free_symbols & set(rep) else e for t, e in sub.items()}
    col = {sym[n]: i for i, n in enumerate(names)}
    aux = []
    def column(s):
        if s not in col:
            col[s] = N + len(aux); aux.append(s)
        return col[s]
    exact_rows, all_rows, suff_only = [], [], []
    for t in sub:
        if t not in unknown:
            continue                                   # the definition of an eliminated auxiliary symbol
        e = sub[t]
        if mode == "steady" and any(str(s) in info["species"] for s in e.free_symbols | {sym[t]}):
            out["not_applied"].append(t); continue
        free = e.free_symbols
        rel = dict(target=t, expression=str(e))
        if not free:                                    # value-setting (v0.3 3.3, A1)
            rel["kind"] = "value-setting"
            rows = [{col[sym[t]]: sp.Integer(1)}] if (variant == "b" and not e == 0) else []
            exact_rows += rows; all_rows += rows
        elif e.is_rational_function(*free) and all(str(s) in unknown for s in free):
            rel["kind"] = "exact"
            rows = _exact_rows(sym[t], e, {**{s: column(s) for s in free}, sym[t]: col[sym[t]]})
            exact_rows += rows; all_rows += rows
        else:
            rel["kind"] = "sufficient only"
            for s in free:
                column(s)
            rows = _calculus_rows(E, sym[t], e, col)
            all_rows += rows; suff_only.append((t, e))
        rel["rows"] = len(rows); out["relations"].append(rel)
    Gc = _compat(G, all_rows, N, len(aux)); Gx = _compat(G, exact_rows, N, len(aux))
    out.update(_describe(G, Gc, prow, names)); out["exact_upper_dimension"] = Gx.shape[1] if Gx.shape[1] == 0 else Gx.rank()
    out["auxiliary_symbols"] = [str(a) for a in aux]
    # invariance under a change of basis (upper-triangular matrix of ones)
    d = G.shape[1]
    M = sp.Matrix(d, d, lambda i, j: 1 if j >= i else 0)
    alt = _describe(G * M, _compat(G * M, all_rows, N, len(aux)), prow, names)
    out["basis_invariant"] = all(alt[k] == out[k] for k in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible"))
    if vectorwise:                                      # the erroneous count, kept only so that mutation 16 can be run
        def count(B):
            ok = 0
            for j in range(B.shape[1]):
                if _compat(B[:, j], all_rows, N, len(aux)).shape[1] == 1:
                    ok += 1
            return ok
        out["vectorwise_original_basis"], out["vectorwise_changed_basis"] = count(G), count(G * M)
        out["vectorwise_invariant"] = out["vectorwise_original_basis"] == out["vectorwise_changed_basis"]
    # A3, section 3: a 50-digit numerical observation (reported only) and an exact witness (changes the interval)
    witness = None
    if suff_only and not aux and out["compatible"] < out["exact_upper_dimension"]:
        rng = random.Random(seed); mpmath.mp.dps = 50
        for j in range(d):
            w = {names[i]: G[i, j] for i in range(N)}
            for t, e in suff_only:
                free = sorted(e.free_symbols, key=str)
                z = {s: mpmath.mpf(rng.uniform(0.5, 2.0)) for s in free}
                lam = mpmath.mpf(2)
                f = sp.lambdify(free, e, modules="mpmath")
                powr = lambda q: lam ** (mpmath.mpf(sp.Rational(q).p) / mpmath.mpf(sp.Rational(q).q))
                lhs = f(*[z[s] * powr(w.get(str(s), 0)) for s in free])
                rhs = powr(w.get(t, 0)) * f(*[z[s] for s in free])
                if abs(lhs - rhs) > mpmath.mpf(10) ** -30 * max(abs(lhs), abs(rhs), 1):
                    witness = dict(direction=j, relation=t, relative_difference=float(abs(lhs - rhs) / max(abs(lhs), abs(rhs))))
                    break
            if witness:
                break
    out["numerical_observation"] = witness
    lo = out["compatible"]; hi = out["exact_upper_dimension"]
    out["interval_from_weight_conditions"] = [lo, hi]
    ex, why = None, "no relation without an exact condition"
    if suff_only and not aux and lo < hi:
        free_all = set(sym[n] for n in names if n not in sub) | {s_ for e_ in sub.values() for s_ in e_.free_symbols}
        for t, e in suff_only:
            ex, why = exact_witness(Gx, names, sym, {t_: e_ for t_, e_ in sub.items() if t_ in unknown}, t, e, free_all)
            if ex:
                break
    out["exact_witness"] = ex; out["exact_witness_note"] = why
    if ex:
        hi = hi - 1
    out["true_dimension_interval"] = [lo, hi]
    out["status"] = "certified compatible" if lo == d else "demonstrated reduction" if lo == hi else "unresolved"
    # A1: the diagonal-extension subspace of the original, unsubstituted relations, for comparison on chains
    col2 = {sym[n]: i for i, n in enumerate(names)}; aux2 = []
    rows2 = []
    for t, e in raw.items():
        e = e.xreplace(known)
        for s in e.free_symbols | {sym[t]}:
            if s not in col2:
                col2[s] = N + len(aux2); aux2.append(s)
        if e.free_symbols:
            try:
                rows2 += _calculus_rows(E, sym[t], e, col2)
            except Exception as ex:
                out["diagonal_extension_note"] = f"{type(ex).__name__}: {ex}"
        elif variant == "b" and not e == 0 and sym[t] in col2:
            rows2.append({col2[sym[t]]: sp.Integer(1)})
    Gd = _compat(G, rows2, N, len(aux2))
    out["diagonal_extension_compatible"] = Gd.shape[1] if Gd.shape[1] == 0 else Gd.rank()
    return out
