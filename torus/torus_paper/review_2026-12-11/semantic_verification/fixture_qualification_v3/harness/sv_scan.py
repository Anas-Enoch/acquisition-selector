"""TORUS semantic verification harness v2, block L1-G (amendment A2, section 4).

A support scanner written for this harness: libSBML only, no TORUS code. It reports every construct of the classes
G1-G16 that it finds in a file, with its location. The engine's status is obtained separately (run_qualification)."""
import libsbml

CLASSES = {
    "G1": "event", "G2": "rate rule", "G3": "algebraic rule", "G4": "conversion factor",
    "G5": "assignment rule on a species that is neither boundary nor constant", "G6": "variable stoichiometry",
    "G7": "variable compartment", "G8": "piecewise", "G9": "delay", "G10": "floor", "G11": "ceiling", "G12": "rateOf",
    "G13": "symbolic exponent without a value", "G14": "species changed by a reaction in an exponent",
    "G15": "reaction without a kinetic law", "G16": "no reaction changes a species that is neither boundary nor constant"}
MATH = {libsbml.AST_FUNCTION_PIECEWISE: "G8", libsbml.AST_FUNCTION_DELAY: "G9", libsbml.AST_FUNCTION_FLOOR: "G10",
        libsbml.AST_FUNCTION_CEILING: "G11", libsbml.AST_FUNCTION_RATE_OF: "G12"}
POWER = (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER)


def _walk(ast, fn, inexp=False):
    if ast is None:
        return
    fn(ast, inexp)
    t = ast.getType(); n = ast.getNumChildren()
    for i in range(n):
        e = (t in POWER and i == 1) or (t == libsbml.AST_FUNCTION_ROOT and n == 2 and i == 0)
        _walk(ast.getChild(i), fn, inexp or e)


def _names(ast):
    out = set()
    _walk(ast, lambda a, e: out.add(a.getName()) if a.getType() == libsbml.AST_NAME else None)
    return out


def scan(path):
    """Returns a sorted list of [class, location]."""
    doc = libsbml.readSBMLFromFile(path)
    pr = libsbml.ConversionProperties(); pr.addOption("expandFunctionDefinitions", True); doc.convert(pr)
    m = doc.getModel(); L = m.getLevel(); found = set()
    species = {s.getId(): s for s in m.getListOfSpecies()}
    floating = {k for k, s in species.items() if not s.getBoundaryCondition() and not s.getConstant()}
    params = {p.getId(): p for p in m.getListOfParameters()}
    for i, e in enumerate(m.getListOfEvents()):
        found.add(("G1", f"event {e.getId() if e.isSetId() else '#' + str(i + 1)}"))
    assign, targets = {}, set()
    alg = 0
    for r in m.getListOfRules():
        if r.isRate():
            found.add(("G2", f"rate rule for {r.getVariable()}")); targets.add(r.getVariable())
        elif r.isAlgebraic():
            alg += 1; found.add(("G3", f"algebraic rule {alg}"))
        elif r.isAssignment():
            assign[r.getVariable()] = r.getMath(); targets.add(r.getVariable())
    for e in m.getListOfEvents():
        for a in e.getListOfEventAssignments():
            targets.add(a.getVariable())
    if L >= 3:
        if m.isSetConversionFactor():
            found.add(("G4", f"model conversionFactor {m.getConversionFactor()}"))
        for sid, s in species.items():
            if s.isSetConversionFactor():
                found.add(("G4", f"species {sid} conversionFactor {s.getConversionFactor()}"))
    for v in assign:
        if v in floating:
            found.add(("G5", f"assignment rule for {v}"))
    for c in m.getListOfCompartments():
        if not c.getConstant() or c.getId() in targets:
            found.add(("G7", f"compartment {c.getId()}"))
    changed = set()
    for r in m.getListOfReactions():
        net = {}
        for sign, lst, word in ((-1, r.getListOfReactants(), "reactant"), (1, r.getListOfProducts(), "product")):
            for sr in lst:
                variable = (L < 3 and sr.isSetStoichiometryMath()) or \
                           (L >= 3 and ((sr.isSetId() and sr.getId() in targets) or not sr.getConstant()))
                if variable:
                    found.add(("G6", f"reaction {r.getId()} {word} {sr.getSpecies()}"))
                net[sr.getSpecies()] = net.get(sr.getSpecies(), 0.0) + sign * sr.getStoichiometry()
        changed |= {s for s, v in net.items() if v and s in floating}
    if not changed:
        found.add(("G16", "model"))
    for r in m.getListOfReactions():
        rid = r.getId(); kl = r.getKineticLaw()
        if kl is None or not kl.isSetMath():
            found.add(("G15", f"reaction {rid}")); continue
        lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if L >= 3 else \
              [kl.getParameter(i) for i in range(kl.getNumParameters())]
        local_novalue = {lp.getId() for lp in lps if not lp.isSetValue()}
        local_ids = {lp.getId() for lp in lps}

        def visit(a, inexp, where):
            t = a.getType()
            if t in MATH:
                found.add((MATH[t], where))
            if inexp and t == libsbml.AST_NAME:
                nm = a.getName()
                if nm in local_novalue or (nm not in local_ids and nm in params and not params[nm].isSetValue()):
                    found.add(("G13", f"reaction {rid} exponent {nm}"))
                if nm not in local_ids and nm in changed:
                    found.add(("G14", f"reaction {rid} exponent {nm}"))
        _walk(kl.getMath(), lambda a, e: visit(a, e, f"reaction {rid} kinetic law"))
        seen, todo = set(), [n for n in _names(kl.getMath()) if n in assign and n not in local_ids]
        while todo:                                     # assignment rules the kinetic law uses, transitively
            v = todo.pop(0)
            if v in seen:
                continue
            seen.add(v)
            _walk(assign[v], lambda a, e, v=v: visit(a, False, f"assignment rule for {v} (used by {rid})")
                  if a.getType() in MATH else None)
            todo += [n for n in _names(assign[v]) if n in assign]
    return sorted([list(x) for x in found])


def engine_class(status, reason, table):
    """Class of the engine's skip reason under the predeclared table; None for an analysed file."""
    if status == "ok":
        return None
    return table.get(reason, "not claimed")


def verdict(scanned, eclass, hand=None):
    """A2, section 4. `hand` is the hand-written class list of a fixture (None in the cohort)."""
    sc = {c for c, _ in scanned}
    if eclass is None and not sc:
        return "PASS"
    if eclass == "not claimed":
        return "PARTIAL"
    if eclass is not None and set(eclass.split("|")) & sc:
        return "PASS"
    if hand is None:
        return "UNRESOLVED"
    hc = {c for c, _ in hand}
    engine_agrees_with_hand = (eclass is None and not hc) or (eclass is not None and bool(set(eclass.split("|")) & hc))
    return "FAIL" if (hc == sc and not engine_agrees_with_hand) else "UNRESOLVED"
