"""TORUS cohort wrapper v0.3 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).

v0.3 = v0.2 with the two corrections of owner ruling D2 and safeguard clarification S1 (see CHANGE_LEDGER_v0.3.md):
C1, assignments that target a known quantity; C2, exact numerical literals. Nothing else is changed.

v0.2 = v0.1 with the branch treatments B1 to B7 of the owner directive of 2026-12-12 (see CHANGE_LEDGER_v0.2.md). Every
output carries `branches`, the list of the branches actually taken.

Computes, for one SBML file and one contract (a: dependency-preserving, value-relaxed; b: initial-assignment-preserving),
the subspaces L and U inside the detected algebra g, the witness cap, and the derived quantities of v0.2 section 6.4.
It imports the frozen harness modules unchanged and uses their functions `_nullspace`, `_exact_rows`, `_compat`,
`_nonrational_parts` and `exact_witness`. It calls no identifiability solver and no reference simulator.
Block L2-C is a TORUS-side diagnostic: the algebra g and the engine's model dictionary come from TORUS itself."""
import xml.etree.ElementTree as ET
import libsbml
import sympy as sp
import sv_core as sv
import sv_contract as sc
import cw_exact as cx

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


def _int_literal(node, lit, path):
    """Integer value of a numeric literal (also -n written as a unary minus), else None. v0.3: decided on the exact value of
    the literal (lit: path in the tree -> rational), never on the double libSBML holds."""
    t = node.getType()
    if t in NUMBERS:
        q = lit.get(path)
        return int(q) if (isinstance(q, sp.Rational) and q.q == 1) else None
    if t == libsbml.AST_MINUS and node.getNumChildren() == 1:
        v = _int_literal(node.getChild(0), lit, path + (0,))
        return None if v is None else -v
    return None


def walk(node, out, lit, path=(), in_exp=False):
    """A1 section 3.2. Collects the denominators of the expression as written and the nodes the walker does not read.
    out: dict(dens=[(ASTNode, path)], unread=[(kind, names below)], user_call=bool). lit: exact literals by path (v0.3)."""
    t = node.getType()
    if t in NUMBERS or t == libsbml.AST_NAME:
        return
    if t == libsbml.AST_CONSTANT_PI and in_exp:          # S1.7: an exact constant inside the argument of an exponential
        return
    if t in ARITH:
        for i in range(node.getNumChildren()):
            walk(node.getChild(i), out, lit, path + (i,), in_exp)
        return
    if t == libsbml.AST_DIVIDE:
        walk(node.getChild(0), out, lit, path + (0,), in_exp); walk(node.getChild(1), out, lit, path + (1,), in_exp)
        out["dens"].append((node.getChild(1), path + (1,)))
        return
    if t in POWERS and node.getNumChildren() == 2 and _int_literal(node.getChild(1), lit, path + (1,)) is not None:
        walk(node.getChild(0), out, lit, path + (0,), in_exp)
        if _int_literal(node.getChild(1), lit, path + (1,)) < 0:
            out["dens"].append((node.getChild(0), path + (0,)))
        return
    kind = "exp" if t == libsbml.AST_FUNCTION_EXP else (node.getName() or f"type {t}")
    out["unread"].append((kind, sorted(_all_names(node, set()))))
    if t == libsbml.AST_FUNCTION:
        out["user_call"] = True
    if t == libsbml.AST_FUNCTION_EXP:                    # A2 section 2, condition 2: the argument is read for restrictions
        for i in range(node.getNumChildren()):
            walk(node.getChild(i), out, lit, path + (i,), True)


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


def _lcm(ints):
    out = 1
    for i in ints:
        out = int(sp.ilcm(out, i))
    return out


def _has_exp(node):
    return node.getType() == libsbml.AST_FUNCTION_EXP or any(_has_exp(node.getChild(i)) for i in range(node.getNumChildren()))


def _proved_nonzero(d):
    """B7, exact rule W2: a number that is a rational function, with rational coefficients, of t = e^(1/D) and is not the zero
    function is not zero, because e is transcendental. Returns True only when this proof applies."""
    d = sp.sympify(d)
    if d.atoms(sp.Float):                                # v0.3 (C2.8): floating-point arithmetic proves nothing
        return False
    d = sp.together(d)
    if d.free_symbols:
        return False
    exps = list(d.atoms(sp.exp))
    args = [a.args[0] for a in exps] + ([sp.Integer(1)] if d.has(sp.E) else [])
    if not all(a.is_Rational is True for a in args):
        return False
    D = _lcm([int(a.q) for a in args])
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
    den = _lcm([int(sp.Rational(x).q) for x in v])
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


def basis_dicts(M, names):
    return [{names[i]: str(M[i, j]) for i in range(M.shape[0]) if not M[i, j] == 0} for j in range(M.shape[1])]


# --------------------------------------------------------------------------------- v0.3: text of the file, engine exponents
def _read_xml(path):
    """The <math> element of every initial assignment and the text of the size and value attributes, from the file itself."""
    out = dict(ia={}, comps={}, params={}, problem=None)
    model = next((e for e in ET.parse(path).getroot() if cx._loc(e.tag) == "model"), None)
    if model is None:
        out["problem"] = "no model element"; return out
    for ch in model:
        tag = cx._loc(ch.tag)
        if tag == "listOfInitialAssignments":
            for a in ch:
                if cx._loc(a.tag) == "initialAssignment":
                    m, s_ = [k for k in a if cx._loc(k.tag) == "math"], a.attrib.get("symbol")
                    if s_ is None or s_ in out["ia"] or not len(m) == 1:
                        out["problem"] = "initial assignment without symbol, repeated, or without exactly one math element"; continue
                    out["ia"][s_] = m[0]
        elif tag == "listOfCompartments":
            for c in ch:
                if "id" in c.attrib:
                    out["comps"][c.attrib["id"]] = c.attrib.get("size", c.attrib.get("volume"))
        elif tag == "listOfParameters":
            for p_ in ch:
                if "id" in p_.attrib:
                    out["params"][p_.attrib["id"]] = p_.attrib.get("value")
    return out


def effective_exponents(E, path, md):
    """S1.4. For every parameter the engine fixed because it stands in an exponent: the exponent the engine used, as a
    rational, or None. The candidate is the engine's own formula applied to the double the engine holds; it is accepted
    only if, put into the engine's rate laws as they are before fix_exponents, it reproduces the rate laws after it.
    Returns (dict name -> rational or None, reproduced)."""
    names = list(md.get("fixed_exponent_params", []))
    if not names:
        return {}, True
    md0 = E.load(path)
    inv = {v: k for k, v in md0["names"].items()}
    cand = {n: cx.engine_effective_exponent(md["values"].get(n)) for n in names}
    subs = {inv[n]: c for n, c in cand.items() if c is not None and n in inv}
    before = {r["id"]: r["expr"] for r in md0["rxns"]}
    ok = (all(c is not None and n in inv for n, c in cand.items())
          and all(r["id"] in before and before[r["id"]].xreplace(subs) == r["expr"] for r in md["rxns"]))
    return {n: (c if ok else None) for n, c in cand.items()}, ok


def walk_summary(math):
    """Function-level view of the walker on one MathML expression (controls of S1)."""
    a = libsbml.readMathMLFromString(math)
    pr = cx.pair(math, a)
    w = dict(dens=[], unread=[], user_call=False); walk(a, w, pr["leaves"])
    return dict(unread=[k for k, _ in w["unread"]], denominators=len(w["dens"]), pairing=pr["outcome"])


def control_known_targets(assignments, kinds, attributes, engine_exponents, unknowns=(), free_parameters=(), rules=()):
    """Function-level view of the decision on assignments that target a known quantity (controls of S1): the same pairing,
    builder, walker and decision the endpoint uses, on MathML given as text."""
    asts = {t: libsbml.readMathMLFromString(m) for t, m in assignments.items()}
    names = set(assignments) | set(kinds) | set(unknowns) | set(free_parameters)
    for a in asts.values():
        names |= _all_names(a, set())
    sym = {n: sp.Symbol(n, positive=True) for n in names}
    lits, raw, walked = {}, {}, {}
    for t, m in assignments.items():
        pr = cx.pair(m, asts[t])
        if not pr["outcome"] == "paired":
            return {k: dict(outcome="fallback") for k in assignments if k in kinds}
        lits[t] = pr["leaves"]; raw[t] = cx.build(asts[t], lits[t], dict(sym))
        w = dict(dens=[], unread=[], user_call=False); walk(asts[t], w, lits[t]); walked[t] = w
    eff = {k: (None if v is None else sp.Rational(v)) for k, v in engine_exponents.items()}
    kv = {k: cx.known_value(kinds[k], attributes.get(k), None, eff.get(k), k in rules)[0] for k in kinds if k not in assignments}
    dens = {t: [cx.build(d, lits[t], dict(sym), dp) for d, dp in walked[t]["dens"]] for t in raw}
    res = cx.decide_known_targets([t for t in assignments if t in kinds], {t: _all_names(asts[t], set()) for t in raw},
                                  {t: bool(walked[t]["unread"]) for t in raw}, raw, dens, kinds, kv, eff, sym)
    return {t: (dict(outcome=o, value=str(v)) if o == "value-set" else dict(outcome=o)) for t, (o, v) in res.items()}


# ------------------------------------------------------------------------------------------------------ endpoint
def endpoint(E, X, path, variant, supplied_witness=None):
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
    branches = []
    tag = lambda s_: branches.append(s_) if s_ not in branches else None
    ids = list(dict.fromkeys(list(info["species"]) + list(info["params"]) + list(info["comps"]) + list(names)))
    noninj = not len({sym[i] for i in ids}) == len(ids)                    # B5: two identifiers written as one symbol
    if noninj:
        tag("symbols:non-injective")
    elif any("::" in n for n in names):
        tag("local-parameters:injective")
    loc = {str(s): s for s in sym.values()}
    _doc = libsbml.readSBML(path)                                          # B2: a function-definition call is read as an applied function
    loc.update({fd.getId(): sp.Function(fd.getId()) for fd in _doc.getModel().getListOfFunctionDefinitions() if fd.getId() not in loc})
    model = libsbml.readSBML(path).getModel()
    ast = {a.getSymbol(): a.getMath().deepCopy() for a in model.getListOfInitialAssignments()}
    unknown = set(names)
    out = dict(file=path.rsplit("/", 1)[-1], contract=variant, coordinates=dict(parameters=params, states=[names[i] for i in state_idx]),
               g=basis_dicts(G, names), assignments=[], notes=[], version="cohort wrapper v0.3", branches=branches)
    # ---- v0.3, C2 with S1.5 and S1.6: every literal exact and tied to its place in the tree, before any expression is formed
    new_fb, unavailable, known_fb = [], None, None
    prov = dict(status="no initial assignment", literals=0, known_values={}, reason=None)
    xml = _read_xml(path) if info["ia"] else dict(ia={}, comps={}, params={}, problem=None)
    lits, raw, walked = {}, {}, {}
    if info["ia"] and (xml["problem"] or not set(xml["ia"]) == set(ast) or not set(ast) == set(info["ia"])):
        unavailable = xml["problem"] or "the initial assignments of the file and of libSBML differ"
    for t in (info["ia"] if unavailable is None else []):
        pr = cx.pair(xml["ia"][t], ast[t])
        if not pr["outcome"] == "paired":
            unavailable = f"{t}: {pr['outcome']} ({pr['reason']})"; break
        lits[t] = pr["leaves"]
    for t in (info["ia"] if unavailable is None else []):
        e_ = cx.build(ast[t], lits[t], loc)
        if e_ is None:
            unavailable = f"{t}: no exact reading of the expression (a root or logarithm form that is not read, or a leaf without exact value)"; break
        raw[t] = e_
        w_ = dict(dens=[], unread=[], user_call=False); walk(ast[t], w_, lits[t]); walked[t] = w_
    # ---- v0.3, C1 with S1.1 to S1.4: known quantities, as arguments and as targets
    K = {c: "compartment" for c, v in info["comps"].items() if v["size"] is not None}
    K.update({p: "exponent" for p in md.get("fixed_exponent_params", []) if p in sym})
    KT = dict(K); KT.update({c: "compartment" for c in info["comps"] if c not in KT})   # A1: the engine holds every compartment fixed, sized or not
    known, kv, eff, decisions = {}, {}, {}, {}
    if unavailable is None and raw:
        written = {t: _all_names(ast[t], set()) for t in raw}
        named = set().union(*written.values())
        k_targets = [t for t in raw if t in KT]
        k_args = sorted(k for k in K if k in named and k not in raw)
        if any(KT[k] == "exponent" for k in k_targets + k_args):
            eff, _reproduced = effective_exponents(E, path, md)
            prov["engine_exponents"] = dict(values={k: (None if v is None else str(v)) for k, v in eff.items()}, reproduced=_reproduced)
        for k in k_args:
            text = xml["comps"].get(k) if K[k] == "compartment" else xml["params"].get(k)
            dbl = info["comps"][k]["size"] if K[k] == "compartment" else (info["params"].get(k) or {}).get("value")
            kv[k], why = cx.known_value(K[k], text, dbl, eff.get(k), k in info["rules"])
            if kv[k] is not None:
                known[sym[k]] = kv[k]
            elif why == "exact value":
                unavailable = f"{k}: attribute without exact value"
            elif why == "rule":
                known_fb = f"{k} is defined by a rule"
            else:
                known_fb = f"the value of the fixed exponent {k} in the file is not the exponent the engine used"
        if unavailable is None and k_targets:
            dens_ = {t: [cx.build(d_, lits[t], loc, dp_) for d_, dp_ in walked[t]["dens"]] for t in raw}
            decisions = cx.decide_known_targets(k_targets, written, {t: bool(walked[t]["unread"]) for t in raw}, raw, dens_, KT, kv, eff, sym)
            got_ = {o_ for o_, _v in decisions.values()}
            out["known_targets"] = {t: o_ for t, (o_, _v) in decisions.items()}
            if "empty" in got_:
                tag("domain:empty-proven")
                out.update(status="no admissible configuration", reason="a restriction is identically zero", interval_defined=False); return out
            if "dependency" in got_:
                tag("known-target:dependency"); known_fb = "an assignment that targets it is a dependency"
            elif "fallback" in got_:
                known_fb = known_fb or "the value an assignment sets for it is not established"
            else:
                tag("known-target:value-set")
    if unavailable is not None:                                            # C2.4: no classification, no emptiness claim, no witness
        tag("literals:unavailable"); new_fb.append("exact value of a literal or attribute, or exact reading of a form, not available")
        prov.update(status="unavailable", reason=unavailable)
        lits, raw, walked, known = {}, {}, {}, {}
    elif info["ia"]:
        tag("literals:exact")
        prov.update(status="exact", literals=sum(len(v_) for v_ in lits.values()), known_values={k: str(v_) for k, v_ in kv.items() if v_ is not None})
        if known_fb:
            new_fb.append("known quantity: " + known_fb)
        if any(e_.free_symbols & set(known) for e_ in raw.values()):
            tag("known:argument-substituted")
    out["exact_provenance"] = prov
    # ---- elimination of auxiliary targets and known constants (A1 rules 1 and 2, as in the frozen l2c)
    sub = {t: e.xreplace(known) for t, e in raw.items()}
    aux_targets = [t for t in sub if t not in unknown]
    sub0 = dict(sub)
    for _ in range(len(aux_targets) + 1):
        rep = {sym[t]: sub[t] for t in aux_targets}
        sub = {t: sp.simplify(e.xreplace(rep)) if e.free_symbols & set(rep) else e for t, e in sub.items()}
    # v0.2 section 6.2: a rational expression is classified in lowest terms (3*(p1 - 1)/(p1 - 1) is the value 3)
    lowest = lambda e: sp.cancel(sp.together(e)) if (not e.free_symbols or e.is_rational_function(*e.free_symbols)) else e
    sub = {t: lowest(e) for t, e in sub.items()}
    if any(not sub[t].free_symbols and sym[t] in e0.free_symbols for t in aux_targets for u, e0 in sub0.items() if not u == t):
        tag("aux-target:value-set-substituted")                            # B1: a fixed auxiliary is eliminated, never left free
    base_sub = dict(sub)                                  # contract-independent description of every assignment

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
        for d, dpath in walked[t]["dens"]:
            e = cx.build(d, lits[t], loc, dpath).xreplace(known).xreplace(rep)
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
    if any(restrictions(t, aux_rep)[2] for t in sub):                      # B3: a written denominator identically zero, whatever the contract
        tag("domain:empty-proven")
        out.update(status="no admissible configuration", reason="a restriction is identically zero", interval_defined=False); return out
    for t in sub:
        content, form = classify(base_sub[t])
        polys, _, _ = restrictions(t, aux_rep)
        num, den = (sp.fraction(sp.cancel(sp.together(base_sub[t]))) if form != "non-rational" else (None, None))
        out["assignments"].append(dict(target=t, written=info["ia"][t]["formula"], after_elimination_and_constants=str(base_sub[t]),
                                       reduced_numerator=(None if num is None else str(num)), reduced_denominator=(None if den is None else str(den)),
                                       content=content, form=form, restriction_polynomials=[str(p) for p in polys],
                                       auxiliary_target=t not in unknown, unread_nodes=[k for k, _ in walked[t]["unread"]],
                                       exact_literals=[str(lits[t][p_]) for p_ in sorted(lits[t])]))
    # ---- contract b: targets fixed at a value are replaced by that value everywhere (A1 section 3.1)
    fixed = {}
    if variant == "b":
        for _ in range(len(sub) + 1):
            fixed = {t: e for t, e in sub.items() if t in unknown and not e.free_symbols}
            rep = {sym[t]: e for t, e in fixed.items()}
            if any(e.free_symbols & set(rep) for e in sub.values()):
                tag("contract-b:fixed-target-substituted")                 # B6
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
    aux_class = {}

    def column(s):
        if s not in col:
            col[s] = N + len(aux); aux.append(s)
            nm_ = str(s)
            if not (nm_.startswith("_atom") or nm_.startswith("_part")):  # B1: a model quantity outside the unknowns remains
                aux_class[nm_] = cx.aux_class(nm_, info["params"], info["rules"], info["ia"], KT)
        return col[s]

    U_rows, L_rows, D_rows, suff = [], [], [], []
    established, reasons_dom, deps_missing, empty_domain, aux_remains = True, [], False, False, False
    any_polys = False
    for t in ([] if noninj else scope):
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
        if w["user_call"]:
            tag("deps:function-call")                                      # B2
        if any(nme in info["rules"] for nme in _all_names(ast[t], set())):
            tag("deps:rule-defined")                                       # B2
        if any(_has_exp(d_) for d_, _dp in w["dens"]):
            tag("exp-in-denominator")                                      # B4
        if kinds - {"exp"}:
            established = False
        polys, opaque, empty = restrictions(t, rep_all)
        if opaque:
            established = False
        if empty:
            empty_domain = True
        if polys:
            any_polys = True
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
    fallback += new_fb                                                     # v0.3: C1 (known quantity) and C2 (exact value)
    if fallback:
        tag("fallback"); established = False
    out["joint_domain"] = "established" if established else "not established"
    out["auxiliary_classes"] = aux_class; out["fallback"] = fallback; out["interval_defined"] = True
    U = sc._compat(G, U_rows, N, naux) if established else G
    Lnod = sc._compat(G, L_rows, N, naux)
    L = sc._compat(G, L_rows + D_rows, N, naux)
    if fallback:
        L = sp.zeros(N, 0)
    assert all(_member(L[:, j], U) for j in range(L.shape[1])) and all(_member(U[:, j], G) for j in range(U.shape[1]))
    # ---- exact witness, searched inside U (A1 section 3.4), with the frozen construction
    witness, wnote, cap = None, "not searched", None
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
    closure = cap is not None and cap == _rk(L)
    Ueff = L if closure else U
    dL, dU0, dG = _rk(L), _rk(U), _rk(G)
    out.update(U=basis_dicts(U, names), L=basis_dicts(L, names), witness=(None if not witness else witness["direction"]),
               witness_record=witness, witness_note=wnote, cap=cap, closure=closure,
               dim_h=[dL, min(dU0, cap) if cap is not None else dU0])
    # ---- status
    if dL == dG:
        status, reason = "certified compatible", ("; ".join(new_fb) if new_fb else (None if scope else "no assignment in scope"))
    elif closure:
        status, reason = "demonstrated reduction", "witness closure"
    elif dL == dU0:
        status, reason = "demonstrated reduction", None
    else:
        rs = list(new_fb)
        if suff:
            rs.append("non-rational")
        if aux_remains or any(v_ == "unresolved" for v_ in aux_class.values()):
            rs.append("auxiliary symbol")
        if noninj:
            rs.append("symbol mapping not injective")
        if _rk(Lnod) > dL and not fallback:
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
    if fallback:
        movement = {p: "unresolved" for p in params}                       # no movement certificate from a fallback block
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
            inside = bool(wv is not None and _rk(U0O) and _member(wv, U0O))
            c = None if cap is None else (min(cap, _rk(U0O) - 1) if inside else cap)
            trace = dict(branch=("none" if cap is None else ("first" if inside else "second")),
                         witness_in_restricted_upper=(None if wv is None else inside), dim_restricted_upper_before_closure=_rk(U0O))
            if cap is not None:
                tag("cap:restricted-first-branch" if inside else "cap:restricted-second-branch")
        else:
            gO, LO, UO, c = G, L, Ueff, cap
            trace = None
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
        if trace is not None:
            r["cap_trace"] = trace
        regimes[rname] = r
    out["regimes"] = regimes
    # ---- consistency with the frozen harness, and invariance under a change of basis
    try:
        fr = sc.l2c(E, X, md, info, variant=variant)
        out["frozen_l2c"] = dict(d=fr["d"], compatible=fr["compatible"], status=fr["status"], interval=fr["true_dimension_interval"],
                                 basis_invariant=fr["basis_invariant"])
    except Exception as ex:                                                # the frozen block is a historical comparison only
        out["frozen_l2c_error"] = f"{type(ex).__name__}: {ex}"[:300]
    d = G.shape[1]
    Mx = sp.Matrix(d, d, lambda i, j: 1 if j >= i else 0)
    L2 = sc._compat(G * Mx, L_rows + D_rows, N, naux) if not fallback else sp.zeros(N, 0)
    U2 = sc._compat(G * Mx, U_rows, N, naux) if established else G * Mx
    out["basis_invariant"] = (_rk(L2) == dL and _rk(U2) == dU0 and all(_member(L2[:, j], L) for j in range(L2.shape[1]))
                              and all(_member(U2[:, j], U) for j in range(U2.shape[1])))
    return out
