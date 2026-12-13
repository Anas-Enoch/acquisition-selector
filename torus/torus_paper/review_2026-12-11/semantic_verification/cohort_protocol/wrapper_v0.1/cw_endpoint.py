"""TORUS cohort wrapper v0.1 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).

Computes, for one SBML file and one contract (a: dependency-preserving, value-relaxed; b: initial-assignment-preserving),
the subspaces L and U inside the detected algebra g, the witness cap, and the derived quantities of v0.2 section 6.4.
It imports the frozen harness modules unchanged and uses their functions `_nullspace`, `_exact_rows`, `_compat`,
`_nonrational_parts` and `exact_witness`. It calls no identifiability solver and no reference simulator.
Block L2-C is a TORUS-side diagnostic: the algebra g and the engine's model dictionary come from TORUS itself."""
import libsbml
import sympy as sp
import sv_core as sv
import sv_contract as sc

ARITH = {libsbml.AST_PLUS, libsbml.AST_MINUS, libsbml.AST_TIMES}
NUMBERS = {libsbml.AST_INTEGER, libsbml.AST_REAL, libsbml.AST_REAL_E, libsbml.AST_RATIONAL}
POWERS = {libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER}


# ------------------------------------------------------------------------------------------ expression as written
def _all_names(node, acc):
    if node.getType() == libsbml.AST_NAME:
        acc.add(node.getName())
    for i in range(node.getNumChildren()):
        _all_names(node.getChild(i), acc)
    return acc


def _int_literal(node):
    """Integer value of a numeric literal (also -n written as a unary minus), else None."""
    t = node.getType()
    if t == libsbml.AST_INTEGER:
        return int(node.getInteger())
    if t in (libsbml.AST_REAL, libsbml.AST_REAL_E):
        v = node.getReal()
        return int(v) if float(v).is_integer() else None
    if t == libsbml.AST_MINUS and node.getNumChildren() == 1:
        v = _int_literal(node.getChild(0))
        return None if v is None else -v
    return None


def walk(node, out):
    """A1 section 3.2. Collects the denominators of the expression as written and the nodes the walker does not read.
    out: dict(dens=[ASTNode], unread=[(kind, names below)], user_call=bool)."""
    t = node.getType()
    if t in NUMBERS or t == libsbml.AST_NAME:
        return
    if t in ARITH:
        for i in range(node.getNumChildren()):
            walk(node.getChild(i), out)
        return
    if t == libsbml.AST_DIVIDE:
        walk(node.getChild(0), out); walk(node.getChild(1), out)
        out["dens"].append(node.getChild(1))
        return
    if t in POWERS and node.getNumChildren() == 2 and _int_literal(node.getChild(1)) is not None:
        walk(node.getChild(0), out)
        if _int_literal(node.getChild(1)) < 0:
            out["dens"].append(node.getChild(0))
        return
    kind = "exp" if t == libsbml.AST_FUNCTION_EXP else (node.getName() or f"type {t}")
    out["unread"].append((kind, sorted(_all_names(node, set()))))
    if t == libsbml.AST_FUNCTION:
        out["user_call"] = True
    if t == libsbml.AST_FUNCTION_EXP:                    # A2 section 2, condition 2: the argument is read for restrictions
        for i in range(node.getNumChildren()):
            walk(node.getChild(i), out)


def _rk(M):
    return 0 if M.shape[1] == 0 else M.rank()


def _proj_rank(M, idx):
    return 0 if (M.shape[1] == 0 or not idx) else M.extract(idx, list(range(M.shape[1]))).rank()


def _member(v, M):
    if M.shape[1] == 0:
        return all(x == 0 for x in v)
    return sp.Matrix.hstack(M, v).rank() == M.rank()


def _monomial_rows(poly, col):
    """Rows saying that all monomials of `poly` have the same weight."""
    syms = sorted(poly.free_symbols, key=str)
    if not syms:
        return []
    mons = sp.Poly(poly, *syms).monoms()
    rows = []
    for mm in mons[1:]:
        r = {col[s]: sp.Integer(a - b) for s, a, b in zip(syms, mm, mons[0]) if not a == b}
        if r:
            rows.append(r)
    return rows


def basis_dicts(M, names):
    return [{names[i]: str(M[i, j]) for i in range(M.shape[0]) if not M[i, j] == 0} for j in range(M.shape[1])]


# ------------------------------------------------------------------------------------------------------ endpoint
def endpoint(E, X, path, variant):
    info = sv.sbml_info(path)
    md = E.load(path); E.fix_exponents(md)
    S = X.exact_system(E, md, "dynamic")
    names, N, prow = S["names"], S["N"], list(S["prow"])
    G = sc._nullspace(S["A"], N)
    params = [names[i] for i in prow]
    state_idx = [i for i, n in enumerate(names) if n in md["dyn"]]
    # symbols, known values and the sympy reading of each assignment: exactly as in the frozen l2c
    sym = {n: sp.Symbol(n.replace("::", "__"), positive=True) for n in list(info["species"]) + list(info["params"]) + list(info["comps"])}
    for n in names:
        sym.setdefault(n, sp.Symbol(n.replace("::", "__").replace(":", "_"), positive=True))
    known = {sym[c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}
    known.update({sym[p]: sp.nsimplify(md["values"][p], rational=True) for p in md.get("fixed_exponent_params", []) if p in sym})
    loc = {str(s): s for s in sym.values()}
    to_sp = lambda text: sp.sympify(text.replace("^", "**"), locals=loc)
    raw = {t: to_sp(a["formula"]) for t, a in info["ia"].items()}
    model = libsbml.readSBML(path).getModel()
    ast = {a.getSymbol(): a.getMath().deepCopy() for a in model.getListOfInitialAssignments()}
    unknown = set(names)
    out = dict(file=path.rsplit("/", 1)[-1], contract=variant, coordinates=dict(parameters=params, states=[names[i] for i in state_idx]),
               g=basis_dicts(G, names), assignments=[], notes=[])
    # ---- elimination of auxiliary targets and known constants (A1 rules 1 and 2, as in the frozen l2c)
    sub = {t: e.xreplace(known) for t, e in raw.items()}
    aux_targets = [t for t in sub if t not in unknown]
    for _ in range(len(aux_targets) + 1):
        rep = {sym[t]: sub[t] for t in aux_targets}
        sub = {t: sp.simplify(e.xreplace(rep)) if e.free_symbols & set(rep) else e for t, e in sub.items()}
    # v0.2 section 6.2: a rational expression is classified in lowest terms (3*(p1 - 1)/(p1 - 1) is the value 3)
    lowest = lambda e: sp.cancel(sp.together(e)) if (not e.free_symbols or e.is_rational_function(*e.free_symbols)) else e
    sub = {t: lowest(e) for t, e in sub.items()}
    base_sub = dict(sub)                                  # contract-independent description of every assignment
    walked = {}
    for t in sub:
        w = dict(dens=[], unread=[], user_call=False); walk(ast[t], w); walked[t] = w

    def classify(e):
        free = e.free_symbols
        content = "dependency" if free else ("value-setting, zero" if e == 0 else "value-setting, nonzero")
        if not free or e.is_rational_function(*free):
            form = "rational explicit" if all(str(s) in unknown for s in free) else "auxiliary remains"
        else:
            form = "non-rational"
        return content, form

    def restrictions(t, rep):
        """Restriction polynomials of assignment t after substitution: (list of polynomials, contains unread term, empty domain)."""
        polys, opaque, empty = [], False, False
        for d in walked[t]["dens"]:
            e = to_sp(libsbml.formulaToL3String(d)).xreplace(known).xreplace(rep)
            parts = sc._nonrational_parts(e)
            if parts:
                opaque = True
                e = e.xreplace({p: sp.Symbol(f"_atom{k}", positive=True) for k, p in enumerate(parts)})
            c = sp.cancel(sp.together(e))
            if c == 0:                                   # A2 section 3: detected before any factorisation or division
                empty = True; continue
            num = sp.fraction(c)[0]
            if num.free_symbols:
                polys.append(sp.expand(num))
        return polys, opaque, empty

    aux_rep = {sym[t]: sub[t] for t in aux_targets}
    for t in sub:
        content, form = classify(base_sub[t])
        polys, _, _ = restrictions(t, aux_rep)
        num, den = (sp.fraction(sp.cancel(sp.together(base_sub[t]))) if form != "non-rational" else (None, None))
        out["assignments"].append(dict(target=t, written=info["ia"][t]["formula"], after_elimination_and_constants=str(base_sub[t]),
                                       reduced_numerator=(None if num is None else str(num)), reduced_denominator=(None if den is None else str(den)),
                                       content=content, form=form, restriction_polynomials=[str(p) for p in polys],
                                       auxiliary_target=t not in unknown, unread_nodes=[k for k, _ in walked[t]["unread"]]))
    # ---- contract b: targets fixed at a value are replaced by that value everywhere (A1 section 3.1)
    fixed = {}
    if variant == "b":
        for _ in range(len(sub) + 1):
            fixed = {t: e for t, e in sub.items() if t in unknown and not e.free_symbols}
            rep = {sym[t]: e for t, e in fixed.items()}
            new = {t: (lowest(sp.simplify(e.xreplace(rep))) if e.free_symbols & set(rep) else e) for t, e in sub.items()}
            if new == sub:
                break
            sub = new
    cls = {t: classify(e) for t, e in sub.items()}
    scope = [t for t in sub if variant == "b" or cls[t][0] == "dependency"]
    in_scope = [t for t in scope if t in unknown]
    out["in_scope"] = in_scope
    out["auxiliary_in_scope"] = [t for t in scope if t not in unknown]
    out["independent_parameters"] = [p for p in params if p not in in_scope]
    rep_all = dict(aux_rep); rep_all.update({sym[t]: e for t, e in fixed.items()})
    # ---- rows
    col = {sym[n]: i for i, n in enumerate(names)}
    aux = []

    def column(s):
        if s not in col:
            col[s] = N + len(aux); aux.append(s)
        return col[s]

    U_rows, L_rows, D_rows, suff = [], [], [], []
    established, reasons_dom, deps_missing, empty_domain, aux_remains = True, [], False, False, False
    for t in scope:
        e = sub[t]; content, form = cls[t]; w = walked[t]
        kinds = {k for k, _ in w["unread"]}
        below = set().union(*[set(nm) for _, nm in w["unread"]]) if w["unread"] else set()
        # A2 section 3: transitive dependencies of unread nodes
        zero_syms = set()
        for nme in below:
            if nme in info["rules"] or nme not in sym or w["user_call"]:
                deps_missing = True
            elif nme in aux_targets:
                zero_syms |= set(base_sub[nme].free_symbols)
            elif nme in fixed or sym[nme] in known:
                pass
            else:
                zero_syms.add(sym[nme])
        if w["user_call"] or any(nme in info["rules"] for nme in _all_names(ast[t], set())):
            deps_missing = True
        if kinds - {"exp"}:
            established = False
        polys, opaque, empty = restrictions(t, rep_all)
        if opaque:
            established = False
        if empty:
            empty_domain = True
        for s_ in zero_syms:                             # A1 section 3.2: every unknown below an unread node has weight zero in L
            L_rows.append({column(s_): sp.Integer(1)})
        for p in polys:                                  # domain rows: every irreducible factor homogeneous (sufficient)
            for f, _m in sp.factor_list(p)[1]:
                for s_ in f.free_symbols:
                    if str(s_).startswith("_atom"):
                        L_rows.append({column(s_): sp.Integer(1)})
                    else:
                        column(s_)
                D_rows += _monomial_rows(f, col)
        if t not in unknown:
            continue                                     # an eliminated auxiliary target: restrictions only
        if content == "value-setting, zero":
            continue
        if content == "value-setting, nonzero":
            r = [{col[sym[t]]: sp.Integer(1)}]
            U_rows += r; L_rows += r
            continue
        if form == "rational explicit":
            r = sc._exact_rows(sym[t], e, {**{s_: column(s_) for s_ in e.free_symbols}, sym[t]: col[sym[t]]})
            U_rows += r; L_rows += r
            continue
        # sufficient only: an auxiliary quantity remains, or the expression is not rational
        if form == "auxiliary remains":
            aux_remains = True
        else:
            suff.append((t, e))
            if not all(isinstance(p, sp.exp) for p in sc._nonrational_parts(e)):
                established = False
        parts = sc._nonrational_parts(e)
        atoms = {p: sp.Symbol(f"_part{len(aux)}_{k}", positive=True) for k, p in enumerate(parts)}
        for p in parts:
            for s_ in p.free_symbols:
                L_rows.append({column(s_): sp.Integer(1)})
        e2 = e.xreplace(atoms)
        for a_ in atoms.values():
            L_rows.append({column(a_): sp.Integer(1)})
        if e2.is_rational_function(*e2.free_symbols):
            L_rows += sc._exact_rows(sym[t], e2, {**{s_: column(s_) for s_ in e2.free_symbols}, sym[t]: col[sym[t]]})
        else:                                             # nothing sufficient can be derived: freeze every unknown and the target
            for s_ in e.free_symbols:
                L_rows.append({column(s_): sp.Integer(1)})
            L_rows.append({col[sym[t]]: sp.Integer(1)})
    naux = len(aux)
    out["joint_domain"] = "established" if established else "not established"
    if empty_domain:
        out.update(status="no admissible configuration", reason="a restriction is identically zero"); return out
    U = sc._compat(G, U_rows, N, naux) if established else G
    Lnod = sc._compat(G, L_rows, N, naux)
    L = sc._compat(G, L_rows + D_rows, N, naux)
    if deps_missing:
        L = sp.zeros(N, 0)
    assert all(_member(L[:, j], U) for j in range(L.shape[1])) and all(_member(U[:, j], G) for j in range(U.shape[1]))
    # ---- exact witness, searched inside U (A1 section 3.4), with the frozen construction
    witness, wnote, cap = None, "not searched", None
    if suff and not aux_remains and _rk(L) < _rk(U):
        free_all = set(sym[n] for n in names if n not in sub) | {s_ for e_ in sub.values() for s_ in e_.free_symbols}
        for t, e in suff:
            witness, wnote = sc.exact_witness(U, names, sym, {t_: e_ for t_, e_ in sub.items() if t_ in unknown}, t, e, free_all)
            if witness:
                break
        if witness and witness["member_of_subspace"]:
            cap = _rk(U) - 1
    closure = cap is not None and cap == _rk(L)
    Ueff = L if closure else U
    dL, dU0, dG = _rk(L), _rk(U), _rk(G)
    out.update(U=basis_dicts(U, names), L=basis_dicts(L, names), witness=(None if not witness else witness["direction"]),
               witness_record=witness, witness_note=wnote, cap=cap, closure=closure,
               dim_h=[dL, min(dU0, cap) if cap is not None else dU0])
    # ---- status
    if dL == dG:
        status, reason = "certified compatible", (None if scope else "no assignment in scope")
    elif closure:
        status, reason = "demonstrated reduction", "witness closure"
    elif dL == dU0:
        status, reason = "demonstrated reduction", None
    else:
        rs = []
        if suff:
            rs.append("non-rational")
        if aux_remains:
            rs.append("auxiliary symbol")
        if _rk(Lnod) > dL:
            rs.append("domain")
        if deps_missing:
            rs.append("dependencies not enumerated")
        if not established:
            rs.append("joint domain not established")
        status, reason = "unresolved", "; ".join(rs)
    out.update(status=status, reason=reason)
    # ---- movement (A1 section 3.3 with A2 section 2)
    movement = {}
    for p in params:
        if variant == "b" and p in fixed and fixed[p] == 0:
            m = "identically zero"
        elif p in in_scope and cls[p][0] == "dependency" and cls[p][1] == "rational explicit" and sp.cancel(sub[p]) == 0:
            m = "identically zero"
        elif not established:
            m = "unresolved"
        elif variant == "b" and p in fixed:
            m = "fixed at a nonzero value"
        elif p in in_scope and cls[p][1] == "rational explicit":
            m = "dependent, rational, not identically zero"
        elif p in in_scope:
            m = "unresolved"
        else:
            m = "free"
        movement[p] = m
    out["movement"] = movement
    zero = [p for p in params if movement[p] == "identically zero"]
    cert = [p for p in params if movement[p] in ("free", "dependent, rational, not identically zero", "fixed at a nonzero value")]
    pidx = {p: prow[k] for k, p in enumerate(params)}
    out["dependent_targets_changing_along_L"] = sorted(p for p in in_scope if p in pidx and cls[p][0] == "dependency"
                                                       and any(not L[pidx[p], j] == 0 for j in range(L.shape[1])))
    # ---- regimes
    xrows = [{i: sp.Integer(1)} for i in state_idx]
    wv = None
    if witness:
        wv = sp.Matrix([sp.Rational(witness["direction"].get(n, 0)) for n in names])
    regimes = {}
    for rname in ("O-alg/O-rel", "O-abs"):
        if rname == "O-abs":
            gO, LO, U0O = sc._compat(G, xrows, N, 0), sc._compat(L, xrows, N, 0), sc._compat(U, xrows, N, 0)
            UO = sc._compat(Ueff, xrows, N, 0)
            c = None if cap is None else (min(cap, _rk(U0O) - 1) if (wv is not None and _rk(U0O) and _member(wv, U0O)) else cap)
        else:
            gO, LO, UO, c = G, L, Ueff, cap
        capped = lambda v: min(v, c) if c is not None else v
        sets = {"pi_common": params, "pi_independent": out["independent_parameters"]}
        r = dict(dim_g=_rk(gO), dim_L=_rk(LO), dim_U=_rk(UO), cap=c, dim_h=[_rk(LO), capped(_rk(UO))])
        for key, keep in sets.items():
            idx = [pidx[p] for p in keep]
            r[key] = dict(g=_proj_rank(gO, idx), L=_proj_rank(LO, idx), U=_proj_rank(UO, idx),
                          h=[_proj_rank(LO, idx), capped(_proj_rank(UO, idx))])
        r["pi_moving_h"] = [_proj_rank(LO, [pidx[p] for p in cert]), capped(_proj_rank(UO, [pidx[p] for p in params if p not in zero]))]
        r["R"] = None if r["pi_common"]["g"] == 0 else r["pi_common"]["h"] + [r["pi_common"]["g"]]
        nz = lambda M, p: any(not M[pidx[p], j] == 0 for j in range(M.shape[1]))
        r["retained"] = sorted(p for p in params if nz(LO, p))
        r["lost"] = sorted(p for p in params if nz(gO, p) and not nz(UO, p))
        r["unresolved"] = sorted(p for p in params if nz(gO, p) and nz(UO, p) and not nz(LO, p))
        r["retained_weight_not_moving"] = sorted(p for p in r["retained"] if p in zero)
        r["certificates"] = sorted(p for p in r["retained"] if p in cert)
        r["S3_check"] = 0 <= r["pi_common"]["g"] - r["pi_common"]["L"] <= r["dim_g"] - r["dim_L"]
        regimes[rname] = r
    out["regimes"] = regimes
    # ---- consistency with the frozen harness, and invariance under a change of basis
    fr = sc.l2c(E, X, md, info, variant=variant)
    out["frozen_l2c"] = dict(d=fr["d"], compatible=fr["compatible"], status=fr["status"], interval=fr["true_dimension_interval"],
                             basis_invariant=fr["basis_invariant"])
    d = G.shape[1]
    Mx = sp.Matrix(d, d, lambda i, j: 1 if j >= i else 0)
    L2 = sc._compat(G * Mx, L_rows + D_rows, N, naux) if not deps_missing else sp.zeros(N, 0)
    U2 = sc._compat(G * Mx, U_rows, N, naux) if established else G * Mx
    out["basis_invariant"] = (_rk(L2) == dL and _rk(U2) == dU0 and all(_member(L2[:, j], L) for j in range(L2.shape[1]))
                              and all(_member(U2[:, j], U) for j in range(U2.shape[1])))
    return out
