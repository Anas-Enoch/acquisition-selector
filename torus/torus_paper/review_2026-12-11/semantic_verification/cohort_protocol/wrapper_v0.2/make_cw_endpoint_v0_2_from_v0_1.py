# Record: the initial derivation of cw_endpoint.py v0.2 from v0.1. Two corrections were applied after it and are in CHANGE_LEDGER_v0.2.md:
# the function-definition identifiers (change 5) and the helper _lcm (development runs 1 and 2). Not part of the wrapper.
src = open("/home/claude/semver/cohort_wrapper/cw_endpoint.py").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:70])
    src = src.replace(old, new)

rep('"""TORUS cohort wrapper v0.1 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).',
    '"""TORUS cohort wrapper v0.2 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).\n\n'
    'v0.2 = v0.1 with the branch treatments B1 to B7 of the owner directive of 2026-12-12 (see CHANGE_LEDGER_v0.2.md). Every\n'
    'output carries `branches`, the list of the branches actually taken.')
# ---- helpers: exact verification of a witness (B7)
rep('def basis_dicts(M, names):', '''def _has_exp(node):
    return node.getType() == libsbml.AST_FUNCTION_EXP or any(_has_exp(node.getChild(i)) for i in range(node.getNumChildren()))


def _proved_nonzero(d):
    """B7, exact rule W2: a number that is a rational function, with rational coefficients, of t = e^(1/D) and is not the zero
    function is not zero, because e is transcendental. Returns True only when this proof applies."""
    d = sp.together(sp.sympify(d))
    if d.free_symbols:
        return False
    exps = list(d.atoms(sp.exp))
    args = [a.args[0] for a in exps] + ([sp.Integer(1)] if d.has(sp.E) else [])
    if not all(a.is_Rational is True for a in args):
        return False
    D = sp.ilcm(*[int(a.q) for a in args]) if args else 1
    t = sp.Symbol("_t", positive=True)
    d2 = d.xreplace({a: t ** (a.args[0] * D) for a in exps}).xreplace({sp.E: t ** D})
    if d2.free_symbols - {t} or d2.atoms(sp.NumberSymbol) or d2.atoms(sp.Function):
        return False
    try:
        num, den = sp.fraction(sp.cancel(sp.together(d2)))
        P, Q = sp.Poly(num, t, domain="QQ"), sp.Poly(den, t, domain="QQ")
    except Exception:
        return False
    return (not P.is_zero) and (not Q.is_zero)


def _admissible_point(sym, names, sub, unknown):
    """The point of the frozen witness construction: every free symbol equal to 1, every target from its own expression."""
    free_all = set(sym[n] for n in names if n not in sub) | {s_ for e_ in sub.values() for s_ in e_.free_symbols}
    point = {s_: sp.Integer(1) for s_ in free_all}
    raw_sub = {t_: e_ for t_, e_ in sub.items() if t_ in unknown}
    for _ in range(len(raw_sub) + 1):
        for t_, e_ in raw_sub.items():
            if e_.free_symbols <= set(point):
                point[sym[t_]] = sp.simplify(e_.xreplace(point))
    return point


def verify_direction(v, U, names, sym, rel, point, how):
    """B7: exact verification that the scaling along v, with lambda = 2, moves the admissible point off one relation of `rel`.
    v is scaled to integer weights first, so every image coordinate is the point value times an integer power of 2."""
    den = sp.ilcm(*[int(sp.Rational(x).q) for x in v]) if len(v) else 1
    v = v * den
    if all(x == 0 for x in v):
        return None, "zero direction"
    w = {names[i]: sp.Integer(v[i]) for i in range(len(names))}
    nm = {sym[n]: n for n in names}
    lam = sp.Integer(2)
    img = {s_: val * lam ** w.get(nm.get(s_, ""), 0) for s_, val in point.items()}
    for t, e in rel.items():
        if sym[t] not in point or not e.free_symbols <= set(point):
            continue
        scaled, required = img[sym[t]], e.xreplace(img)
        if _proved_nonzero(scaled - required):
            shown = e.free_symbols | {sym[t]}
            return dict(direction={n: str(x) for n, x in w.items() if not x == 0}, member_of_subspace=_member(v, U), relation=f"{t} = {e}",
                        point={str(a): str(b) for a, b in point.items() if a in shown}, lam=2,
                        image={str(a): str(b) for a, b in img.items() if a in shown}, violated_relation_target=t,
                        scaled_target_value=str(scaled), value_the_relation_requires_at_the_image={t: str(required)},
                        proof="rule W2: non-zero rational function of e^(1/D) with rational coefficients", found_by=how), "verified"
    return None, "no relation is proved violated at the image of the point"


def basis_dicts(M, names):''')
rep('def endpoint(E, X, path, variant):', 'def endpoint(E, X, path, variant, supplied_witness=None):')
rep('''    known = {sym[c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}''',
    '''    branches = []
    tag = lambda s_: branches.append(s_) if s_ not in branches else None
    ids = list(dict.fromkeys(list(info["species"]) + list(info["params"]) + list(info["comps"]) + list(names)))
    noninj = not len({sym[i] for i in ids}) == len(ids)                    # B5: two identifiers written as one symbol
    if noninj:
        tag("symbols:non-injective")
    elif any("::" in n for n in names):
        tag("local-parameters:injective")
    known = {sym[c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}''')
rep('''               g=basis_dicts(G, names), assignments=[], notes=[])''',
    '''               g=basis_dicts(G, names), assignments=[], notes=[], version="cohort wrapper v0.2", branches=branches)''')
rep('''    aux_targets = [t for t in sub if t not in unknown]
''', '''    aux_targets = [t for t in sub if t not in unknown]
    sub0 = dict(sub)
''')
rep('''    base_sub = dict(sub)                                  # contract-independent description of every assignment''',
    '''    if any(not sub[t].free_symbols and sym[t] in e0.free_symbols for t in aux_targets for u, e0 in sub0.items() if not u == t):
        tag("aux-target:value-set-substituted")                            # B1: a fixed auxiliary is eliminated, never left free
    base_sub = dict(sub)                                  # contract-independent description of every assignment''')
rep('''    aux_rep = {sym[t]: sub[t] for t in aux_targets}
''', '''    aux_rep = {sym[t]: sub[t] for t in aux_targets}
    if any(restrictions(t, aux_rep)[2] for t in sub):                      # B3: a written denominator identically zero, whatever the contract
        tag("domain:empty-proven")
        out.update(status="no admissible configuration", reason="a restriction is identically zero", interval_defined=False); return out
''')
rep('''            new = {t: (lowest(sp.simplify(e.xreplace(rep))) if e.free_symbols & set(rep) else e) for t, e in sub.items()}''',
    '''            if any(e.free_symbols & set(rep) for e in sub.values()):
                tag("contract-b:fixed-target-substituted")                 # B6
            new = {t: (lowest(sp.simplify(e.xreplace(rep))) if e.free_symbols & set(rep) else e) for t, e in sub.items()}''')
rep('''    aux = []

    def column(s):
        if s not in col:
            col[s] = N + len(aux); aux.append(s)
        return col[s]
''', '''    aux = []
    aux_class = {}

    def column(s):
        if s not in col:
            col[s] = N + len(aux); aux.append(s)
            nm_ = str(s)
            if not (nm_.startswith("_atom") or nm_.startswith("_part")):  # B1: a model quantity outside the unknowns remains
                aux_class[nm_] = "free" if (nm_ in info["params"] and nm_ not in info["rules"] and nm_ not in info["ia"]) else "unresolved"
        return col[s]
''')
rep('''    established, reasons_dom, deps_missing, empty_domain, aux_remains = True, [], False, False, False
    for t in scope:''', '''    established, reasons_dom, deps_missing, empty_domain, aux_remains = True, [], False, False, False
    any_polys = False
    for t in ([] if noninj else scope):''')
rep('''        if w["user_call"] or any(nme in info["rules"] for nme in _all_names(ast[t], set())):
            deps_missing = True
''', '''        if w["user_call"] or any(nme in info["rules"] for nme in _all_names(ast[t], set())):
            deps_missing = True
        if w["user_call"]:
            tag("deps:function-call")                                      # B2
        if any(nme in info["rules"] for nme in _all_names(ast[t], set())):
            tag("deps:rule-defined")                                       # B2
        if any(_has_exp(d_) for d_ in w["dens"]):
            tag("exp-in-denominator")                                      # B4
''')
rep('''        if empty:
            empty_domain = True
''', '''        if empty:
            empty_domain = True
        if polys:
            any_polys = True
''')
rep('''    naux = len(aux)
    out["joint_domain"] = "established" if established else "not established"
    if empty_domain:
        out.update(status="no admissible configuration", reason="a restriction is identically zero"); return out
    U = sc._compat(G, U_rows, N, naux) if established else G
    Lnod = sc._compat(G, L_rows, N, naux)
    L = sc._compat(G, L_rows + D_rows, N, naux)
    if deps_missing:
        L = sp.zeros(N, 0)
''', '''    naux = len(aux)
    if empty_domain:
        tag("domain:empty-proven")
        out["joint_domain"] = "established" if established else "not established"
        out.update(status="no admissible configuration", reason="a restriction is identically zero", interval_defined=False); return out
    fallback = []                                                          # conservative fallback: L = 0, U = g, no certificate
    if noninj:
        fallback.append("symbol mapping not injective")                    # B5
    if any(v_ == "unresolved" for v_ in aux_class.values()):
        fallback.append("auxiliary quantity of unestablished status"); tag("aux:unresolved")   # B1
    if any(v_ == "free" for v_ in aux_class.values()):
        tag("aux:free")
    if deps_missing:
        fallback.append("dependencies not enumerated")                     # B2: no necessary condition through an unread dependency
    if fallback:
        tag("fallback"); established = False
    out["joint_domain"] = "established" if established else "not established"
    out["auxiliary_classes"] = aux_class; out["fallback"] = fallback; out["interval_defined"] = True
    U = sc._compat(G, U_rows, N, naux) if established else G
    Lnod = sc._compat(G, L_rows, N, naux)
    L = sc._compat(G, L_rows + D_rows, N, naux)
    if fallback:
        L = sp.zeros(N, 0)
''')
rep('''    witness, wnote, cap = None, "not searched", None
    if suff and not aux_remains and _rk(L) < _rk(U):
        free_all = set(sym[n] for n in names if n not in sub) | {s_ for e_ in sub.values() for s_ in e_.free_symbols}
        for t, e in suff:
            witness, wnote = sc.exact_witness(U, names, sym, {t_: e_ for t_, e_ in sub.items() if t_ in unknown}, t, e, free_all)
            if witness:
                break
        if witness and witness["member_of_subspace"]:
            cap = _rk(U) - 1
''', '''    witness, wnote, cap = None, "not searched", None
    rel = {t_: e_ for t_, e_ in sub.items() if t_ in unknown and (variant == "b" or cls[t_][0] == "dependency")}
    exp_only = bool(suff) and all(isinstance(p_, sp.exp) for _t, e_ in suff for p_ in sc._nonrational_parts(e_))
    w2_allowed = established and not fallback and not aux_remains and exp_only and not any_polys   # scope of rule W2 (B7)
    xrows_ = [{i: sp.Integer(1)} for i in state_idx]
    if supplied_witness is not None:                                       # B7: verification, separate from discovery
        tag("witness:supplied")
        ver = dict(supplied=True, verified=False, member_of_U=None, member_of_restricted_upper=None)
        vs = sp.Matrix([sp.Rational(str(supplied_witness["direction"].get(n, 0))) for n in names])
        if not w2_allowed:
            wnote = "supplied witness not examined: outside the scope of rule W2"
        elif not int(supplied_witness.get("lam", 2)) == 2:
            wnote = "supplied witness not examined: lambda must be 2"
        else:
            point = _admissible_point(sym, names, sub, unknown)
            given = {k_: sp.sympify(v_) for k_, v_ in supplied_witness.get("point", {}).items()}
            same = all(k_ in sym and sym[k_] in point and sp.simplify(point[sym[k_]] - v_) == 0 for k_, v_ in given.items())
            ver["point_is_the_admissible_point"] = bool(same)
            ver["member_of_U"] = bool(_member(vs, U)); ver["member_of_restricted_upper"] = bool(_member(vs, sc._compat(U, xrows_, N, 0)))
            if not same:
                wnote = "supplied point is not the admissible point of the construction"
            else:
                witness, wnote = verify_direction(vs, U, names, sym, rel, point, "supplied")
                ver["verified"] = bool(witness)
        out["witness_verification"] = ver
        if witness and witness["member_of_subspace"]:
            cap = _rk(U) - 1
    elif suff and not aux_remains and not fallback and _rk(L) < _rk(U):
        free_all = set(sym[n] for n in names if n not in sub) | {s_ for e_ in sub.values() for s_ in e_.free_symbols}
        for t, e in suff:
            witness, wnote = sc.exact_witness(U, names, sym, {t_: e_ for t_, e_ in sub.items() if t_ in unknown}, t, e, free_all)
            if witness:
                tag("witness:frozen-search")
                break
        if not witness and w2_allowed:                                     # B7: second search, only where the frozen one finds nothing
            point = _admissible_point(sym, names, sub, unknown)
            UOc = sc._compat(U, xrows_, N, 0)
            for M_, how in ((UOc, "extended search, restricted algebra first"), (U, "extended search, basis of U")):
                for j in range(M_.shape[1]):
                    witness, wn2 = verify_direction(M_[:, j], U, names, sym, rel, point, how)
                    if witness:
                        break
                if witness:
                    wnote = "found by the extended search (frozen search: " + wnote + ")"; tag("witness:extended-search")
                    break
        if witness and witness["member_of_subspace"]:
            cap = _rk(U) - 1
''')
rep('''        if aux_remains:
            rs.append("auxiliary symbol")
        if _rk(Lnod) > dL:
            rs.append("domain")''', '''        if aux_remains or any(v_ == "unresolved" for v_ in aux_class.values()):
            rs.append("auxiliary symbol")
        if noninj:
            rs.append("symbol mapping not injective")
        if _rk(Lnod) > dL and not fallback:
            rs.append("domain")''')
rep('''        movement[p] = m
    out["movement"] = movement''', '''        movement[p] = m
    if fallback:
        movement = {p: "unresolved" for p in params}                       # no movement certificate from a fallback block
    out["movement"] = movement''')
rep('''            c = None if cap is None else (min(cap, _rk(U0O) - 1) if (wv is not None and _rk(U0O) and _member(wv, U0O)) else cap)
        else:
            gO, LO, UO, c = G, L, Ueff, cap''', '''            inside = bool(wv is not None and _rk(U0O) and _member(wv, U0O))
            c = None if cap is None else (min(cap, _rk(U0O) - 1) if inside else cap)
            trace = dict(branch=("none" if cap is None else ("first" if inside else "second")),
                         witness_in_restricted_upper=(None if wv is None else inside), dim_restricted_upper_before_closure=_rk(U0O))
            if cap is not None:
                tag("cap:restricted-first-branch" if inside else "cap:restricted-second-branch")
        else:
            gO, LO, UO, c = G, L, Ueff, cap
            trace = None''')
rep('''        r["S3_check"] = 0 <= r["pi_common"]["g"] - r["pi_common"]["L"] <= r["dim_g"] - r["dim_L"]''',
    '''        r["S3_check"] = 0 <= r["pi_common"]["g"] - r["pi_common"]["L"] <= r["dim_g"] - r["dim_L"]
        if trace is not None:
            r["cap_trace"] = trace''')
rep('''    fr = sc.l2c(E, X, md, info, variant=variant)
    out["frozen_l2c"] = dict(d=fr["d"], compatible=fr["compatible"], status=fr["status"], interval=fr["true_dimension_interval"],
                             basis_invariant=fr["basis_invariant"])''', '''    try:
        fr = sc.l2c(E, X, md, info, variant=variant)
        out["frozen_l2c"] = dict(d=fr["d"], compatible=fr["compatible"], status=fr["status"], interval=fr["true_dimension_interval"],
                                 basis_invariant=fr["basis_invariant"])
    except Exception as ex:                                                # the frozen block is a historical comparison only
        out["frozen_l2c_error"] = f"{type(ex).__name__}: {ex}"[:300]''')
rep('''    L2 = sc._compat(G * Mx, L_rows + D_rows, N, naux) if not deps_missing else sp.zeros(N, 0)''',
    '''    L2 = sc._compat(G * Mx, L_rows + D_rows, N, naux) if not fallback else sp.zeros(N, 0)''')
open("cw_endpoint.py", "w").write(src)
print("written", len(src))
