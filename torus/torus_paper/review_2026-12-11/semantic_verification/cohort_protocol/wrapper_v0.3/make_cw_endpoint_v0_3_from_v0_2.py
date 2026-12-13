#!/usr/bin/env python3
"""Builds cw_endpoint.py of wrapper v0.3 from the hashed cw_endpoint.py of wrapper v0.2 by the replacements listed below,
each of which must match exactly once. Nothing else differs. usage: make_cw_endpoint_v0_3_from_v0_2.py SRC DST"""
import hashlib, sys

src = open(sys.argv[1]).read()
assert hashlib.sha256(src.encode()).hexdigest() == "5f84cd534dd7a10debb7fbcd1278995d5652db5024d2a1ce85605e3e480e4ab7", "source is not cw_endpoint.py of v0.2"
R = []


def rep(old, new):
    R.append((old, new))


# 1. header
rep('"""TORUS cohort wrapper v0.2 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).\n',
    '"""TORUS cohort wrapper v0.3 — endpoint module (protocol draft v0.2 with amendments A1 and A2, dynamic regime).\n\n'
    'v0.3 = v0.2 with the two corrections of owner ruling D2 and safeguard clarification S1 (see CHANGE_LEDGER_v0.3.md):\n'
    'C1, assignments that target a known quantity; C2, exact numerical literals. Nothing else is changed.\n')
rep("import libsbml\nimport sympy as sp\nimport sv_core as sv\nimport sv_contract as sc\n",
    "import xml.etree.ElementTree as ET\nimport libsbml\nimport sympy as sp\nimport sv_core as sv\nimport sv_contract as sc\nimport cw_exact as cx\n")

# 2. integer exponents are decided on exact values (C2)
rep('''def _int_literal(node):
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
''', '''def _int_literal(node, lit, path):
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
''')

# 3. the walker carries the exact literals and the position; pi inside an exponential argument is read (S1.7)
rep('''def walk(node, out):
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
''', '''def walk(node, out, lit, path=(), in_exp=False):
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
''')

# 4. rule W2 refuses floating-point numbers (C2.8)
rep('''    d = sp.together(sp.sympify(d))
    if d.free_symbols:
        return False
    exps = list(d.atoms(sp.exp))''', '''    d = sp.sympify(d)
    if d.atoms(sp.Float):                                # v0.3 (C2.8): floating-point arithmetic proves nothing
        return False
    d = sp.together(d)
    if d.free_symbols:
        return False
    exps = list(d.atoms(sp.exp))''')

# 5. new helpers, placed before the endpoint
rep('''# ------------------------------------------------------------------------------------------------------ endpoint
def endpoint(E, X, path, variant, supplied_witness=None):
''', '''# --------------------------------------------------------------------------------- v0.3: text of the file, engine exponents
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
''')

# 6. known values and expressions: from the text of the file, tied to the tree by position
rep('''    known = {sym[c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}
    known.update({sym[p]: sp.nsimplify(md["values"][p], rational=True) for p in md.get("fixed_exponent_params", []) if p in sym})
    loc = {str(s): s for s in sym.values()}
    to_sp = lambda text: sp.sympify(text.replace("^", "**"), locals=loc)
    _doc = libsbml.readSBML(path)                                          # B2: a function-definition call is read as an applied function
    loc.update({fd.getId(): sp.Function(fd.getId()) for fd in _doc.getModel().getListOfFunctionDefinitions() if fd.getId() not in loc})
    raw = {t: to_sp(a["formula"]) for t, a in info["ia"].items()}
    model = libsbml.readSBML(path).getModel()
    ast = {a.getSymbol(): a.getMath().deepCopy() for a in model.getListOfInitialAssignments()}
    unknown = set(names)
    out = dict(file=path.rsplit("/", 1)[-1], contract=variant, coordinates=dict(parameters=params, states=[names[i] for i in state_idx]),
               g=basis_dicts(G, names), assignments=[], notes=[], version="cohort wrapper v0.2", branches=branches)
''', '''    loc = {str(s): s for s in sym.values()}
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
''')

# 7. the walker has already run, with the exact literals
rep('''    base_sub = dict(sub)                                  # contract-independent description of every assignment
    walked = {}
    for t in sub:
        w = dict(dens=[], unread=[], user_call=False); walk(ast[t], w); walked[t] = w
''', '''    base_sub = dict(sub)                                  # contract-independent description of every assignment
''')

# 8. written denominators: exact numbers, from the tree, before any simplification
rep('''        for d in walked[t]["dens"]:
            e = to_sp(libsbml.formulaToL3String(d)).xreplace(known).xreplace(rep)
''', '''        for d, dpath in walked[t]["dens"]:
            e = cx.build(d, lits[t], loc, dpath).xreplace(known).xreplace(rep)
''')
rep('''                                       auxiliary_target=t not in unknown, unread_nodes=[k for k, _ in walked[t]["unread"]]))
''', '''                                       auxiliary_target=t not in unknown, unread_nodes=[k for k, _ in walked[t]["unread"]],
                                       exact_literals=[str(lits[t][p_]) for p_ in sorted(lits[t])]))
''')

# 9. S1.3: a known quantity is never a free coordinate
rep('''                aux_class[nm_] = "free" if (nm_ in info["params"] and nm_ not in info["rules"] and nm_ not in info["ia"]) else "unresolved"
''', '''                aux_class[nm_] = cx.aux_class(nm_, info["params"], info["rules"], info["ia"], KT)
''')
rep('''        if any(_has_exp(d_) for d_ in w["dens"]):
''', '''        if any(_has_exp(d_) for d_, _dp in w["dens"]):
''')

# 10. the two new fallbacks
rep('''    if fallback:
        tag("fallback"); established = False
    out["joint_domain"] = "established" if established else "not established"
    out["auxiliary_classes"] = aux_class; out["fallback"] = fallback; out["interval_defined"] = True
''', '''    fallback += new_fb                                                     # v0.3: C1 (known quantity) and C2 (exact value)
    if fallback:
        tag("fallback"); established = False
    out["joint_domain"] = "established" if established else "not established"
    out["auxiliary_classes"] = aux_class; out["fallback"] = fallback; out["interval_defined"] = True
''')
rep('''    if dL == dG:
        status, reason = "certified compatible", (None if scope else "no assignment in scope")
''', '''    if dL == dG:
        status, reason = "certified compatible", ("; ".join(new_fb) if new_fb else (None if scope else "no assignment in scope"))
''')
rep('''        rs = []
        if suff:
            rs.append("non-rational")
''', '''        rs = list(new_fb)
        if suff:
            rs.append("non-rational")
''')

out = src
for old, new in R:
    assert out.count(old) == 1, f"replacement does not match exactly once: {old[:70]!r}"
    out = out.replace(old, new)
assert "to_sp" not in out and "nsimplify" not in out and "getReal" not in out
open(sys.argv[2], "w").write(out)
print("replacements:", len(R), "| sha256:", hashlib.sha256(out.encode()).hexdigest())
