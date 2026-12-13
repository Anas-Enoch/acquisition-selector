"""TORUS cohort wrapper v0.3 — function-level controls: those of corrective expectations v1 (rule W2, literal reader,
guards) and those of safeguard clarification S1. Pure comparison of what the wrapper's functions return with the frozen,
hand-typed outcomes. Each row: dict(list, name, expected, actual, ok)."""
import libsbml
import sympy as sp
import cw_exact as cx
import cw_endpoint as ce


def _row(lst, name, expected, actual, ok):
    return dict(list=lst, name=str(name), expected=expected, actual=actual, ok=bool(ok))


def _tree(math):
    return libsbml.readMathMLFromString(math)


def _names(node, acc):
    if node.getType() == libsbml.AST_NAME:
        acc.add(node.getName())
    for i in range(node.getNumChildren()):
        _names(node.getChild(i), acc)
    return acc


def _dbl(v):
    return float("nan") if v == "nan" else v


def d2_controls(B):
    """The 21 controls of rule W2, the 18 of the literal reader and the 7 guard controls of CORRECTIVE_EXPECTATIONS_v1.json."""
    rows = []
    for c in B["rule_W2_controls"]:
        e = sp.sympify(c["expression"])
        parse = "float" if e.atoms(sp.Float) else "exact"
        got = bool(ce._proved_nonzero(e))
        rows.append(_row("rule W2", c["expression"], dict(parse=c["parse"], proved_nonzero=c["proved_nonzero"]), dict(parse=parse, proved_nonzero=got),
                         parse == c["parse"] and got is c["proved_nonzero"]))
    for c in B["literal_reader_controls"]:
        q = cx.literal_value(c["source"], c["type"], c["text"])
        got = "unavailable" if q is None else str(q)
        rows.append(_row("literal reader", f"{c['source']} {c['type']} {c['text']!r}", c["exact"], got, got == c["exact"]))
    for c in B["guard_controls"]:
        g = c["guard"]
        if g.startswith("exact value against"):
            got, nm = cx.guard_double(sp.Rational(c["exact"]), c["libsbml_double"]), f"{c['exact']} against {c['libsbml_double']!r}"
        elif g.startswith("number of <cn>"):
            got, nm = cx.guard_count(c["cn_elements"], c["numeric_nodes"]), f"{c['cn_elements']} <cn> against {c['numeric_nodes']} nodes"
        elif g.startswith("assigned value of a fixed exponent"):
            got, nm = cx.guard_exponent(c["assigned"], c["engine_value"]), f"assigned {c['assigned']}, engine {c['engine_value']!r}"
        else:
            got, nm = "control not recognised", g
        rows.append(_row("guard", nm, c["outcome"], got, got == c["outcome"]))
    return rows


def s1_controls(S, engines, case_path, label="S1"):
    """The controls of SAFEGUARD_CONTROLS_S1.json, or of its addendum (the lists present are run).
    engines: name -> loaded engine module; case_path(case) -> file."""
    rows = []
    for c in S.get("pair", []):
        pr = cx.pair(c["math"], _tree(c["math"] if c["tree_of"] == "own" else c["tree_of"]))
        leaves = [str(pr["leaves"][p]) for p in sorted(pr["leaves"])] if pr["outcome"] == "paired" else None
        want = dict(outcome=c["outcome"], leaves=c.get("leaves"))
        rows.append(_row(label + " pair", c["name"], want, dict(outcome=pr["outcome"], leaves=leaves, reason=pr["reason"]),
                         pr["outcome"] == c["outcome"] and leaves == c.get("leaves")))
    for c in S.get("build", []):
        a = _tree(c["math"]); paths = cx.numeric_paths(a)
        leaves = {p: (sp.Rational(v) if isinstance(v, str) else v) for p, v in zip(paths, c["leaves"])}
        loc = {n: sp.Symbol(n, positive=True) for n in _names(a, set())}
        e = cx.build(a, leaves, loc) if len(paths) == len(c["leaves"]) else None
        got = dict(outcome="unavailable" if e is None else "exact", expression=None if e is None else str(e))
        ok = got["outcome"] == c["outcome"]
        if ok and e is not None:
            ok = not e.atoms(sp.Float) and sp.simplify(e - sp.sympify(c["expression"], locals=loc)) == 0
        rows.append(_row(label + " build", c["name"], dict(outcome=c["outcome"], expression=c.get("expression")), got, ok))
    for c in S.get("engine_exponent", []):
        r = cx.engine_effective_exponent(_dbl(c["engine_double"]))
        got = None if r is None else str(r)
        rows.append(_row(label + " engine exponent", repr(c["engine_double"]), c["effective"], got, got == c["effective"]))
    for c in S.get("exponent_guard", []):
        got = cx.guard_exponent(c["assigned"], _dbl(c["engine_double"]))
        rows.append(_row(label + " exponent guard", c["name"], c["outcome"], got, got == c["outcome"]))
    for c in S.get("engine_reproduction", []):
        for eng in c["engines"]:
            E = engines[eng]; path = case_path(c["case"])
            md = E.load(path); E.fix_exponents(md)
            eff, ok_ = ce.effective_exponents(E, path, md)
            got = dict(exponents={k: (None if v is None else str(v)) for k, v in eff.items()}, reproduced=ok_)
            rows.append(_row(label + " engine reproduction", f"{c['case']} [{eng}]", dict(exponents=c["exponents"], reproduced=c["reproduced"]), got,
                             got["exponents"] == c["exponents"] and ok_ is c["reproduced"]))
    for c in S.get("known_targets", []):
        got = ce.control_known_targets(c["assignments"], c["kinds"], c["attributes"], c["engine_exponents"], c["unknowns"], c["free_parameters"], c.get("rules", ()))
        ok = set(got) == set(c["expect"])
        for t, w in c["expect"].items():
            g = got.get(t, {})
            ok = ok and g.get("outcome") == w["outcome"] and (("value" not in w and "value" not in g) or
                                                              ("value" in w and "value" in g and sp.Rational(g["value"]) == sp.Rational(w["value"])))
        rows.append(_row(label + " known targets", c["name"], c["expect"], got, ok))
    for c in S.get("known_value", []):
        q, why = cx.known_value(c["kind"], c["text"], None, None if c.get("engine_exponent") is None else sp.Rational(c["engine_exponent"]), c.get("rule_defined", False))
        got = dict(value=None if q is None else str(q), why=why)
        rows.append(_row(label + " known value", c["name"], c["expect"], got, got == c["expect"]))
    for c in S.get("aux_class", []):
        got = cx.aux_class(c["name"], c["parameters"], c["rules"], c["targets"], c["known"])
        rows.append(_row(label + " classifier", f"{c['name']}: {c['note']}", c["expect"], got, got == c["expect"]))
    for c in S.get("walk", []):
        got = ce.walk_summary(c["math"])
        rows.append(_row(label + " walker", c["name"], dict(unread=c["unread"], denominators=c["denominators"]), got,
                         got["unread"] == c["unread"] and got["denominators"] == c["denominators"] and got["pairing"] == "paired"))
    return rows
