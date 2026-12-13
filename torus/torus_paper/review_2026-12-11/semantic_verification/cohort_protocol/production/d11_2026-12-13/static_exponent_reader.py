"""static_exponent_reader.py -- D11 D1 supplementary derivation (read-only, static).

Reads an SBML file with libSBML and lists the parameters that occur in the exponent of a power whose base is not a
number, in the kinetic laws of active reactions (reactions that change a non-boundary, non-constant species). It
follows provision K1 of the manuscript ("function definitions are expanded, assignment rules are substituted, and
local parameters are kept distinct from global ones"): function definitions are expanded with libSBML's converter,
assignment-rule variables are followed into their rules, and local parameters are named reactionId::localId.
root(d, x) is read as x^(1/d). It does not call the TORUS engine (no load, no fix_exponents) and evaluates nothing."""
import collections, libsbml
POW = {libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER}

def has_name(ast, assign, seen=()):
    if ast is None: return False
    if ast.getType() == libsbml.AST_NAME:
        n = ast.getName()
        if n in assign and n not in seen: return has_name(assign[n], assign, seen + (n,))
        return True
    if ast.getType() == libsbml.AST_NAME_TIME: return True
    return any(has_name(ast.getChild(i), assign, seen) for i in range(ast.getNumChildren()))

def walk(ast, locals_, rid, assign, in_exp, out, via, seen=()):
    if ast is None: return
    t = ast.getType()
    if t == libsbml.AST_NAME:
        n = ast.getName()
        if locals_ is not None and n in locals_:
            if in_exp: out.setdefault(f"{rid}::{n}", set()).update(via | {"local"})
            return
        if n in assign and n not in seen:
            walk(assign[n], None, rid, assign, in_exp, out, via | {"rule"}, seen + (n,)); return
        if in_exp: out.setdefault(n, set()).update(via)
        return
    if t in POW and ast.getNumChildren() == 2:
        base, ex = ast.getChild(0), ast.getChild(1)
        walk(base, locals_, rid, assign, in_exp, out, via, seen)
        walk(ex, locals_, rid, assign, in_exp or has_name(base, assign), out, via, seen); return
    if t == libsbml.AST_FUNCTION_ROOT and ast.getNumChildren() == 2:
        deg, x = ast.getChild(0), ast.getChild(1)
        walk(deg, locals_, rid, assign, in_exp or has_name(x, assign), out, via | {"root"}, seen)
        walk(x, locals_, rid, assign, in_exp, out, via, seen); return
    for i in range(ast.getNumChildren()):
        walk(ast.getChild(i), locals_, rid, assign, in_exp, out, via, seen)

def raw_harness_names(m):
    """The frozen harness's reading (sv_core._exponent_names): bare names in AST_POWER/AST_FUNCTION_POWER exponents of each raw kinetic law."""
    res = {}
    def w(ast, inexp, acc):
        if ast is None: return
        if ast.getType() == libsbml.AST_NAME and inexp: acc.add(ast.getName())
        power = ast.getType() in POW
        for i in range(ast.getNumChildren()): w(ast.getChild(i), inexp or (power and i == 1), acc)
    for r in m.getListOfReactions():
        acc = set(); kl = r.getKineticLaw()
        if kl is not None and kl.isSetMath(): w(kl.getMath(), False, acc)
        res[r.getId()] = acc
    return res

def static_exponent_set(path, expand=True):
    doc = libsbml.readSBMLFromFile(path); rc = None
    if expand:
        props = libsbml.ConversionProperties(); props.addOption("expandFunctionDefinitions", True); rc = doc.convert(props)
    m = doc.getModel()
    d0 = {s.getId() for s in m.getListOfSpecies() if not s.getBoundaryCondition() and not s.getConstant()}
    assign = {r.getVariable(): r.getMath() for r in m.getListOfRules() if r.isAssignment()}
    out = {}
    for r in m.getListOfReactions():
        st = collections.Counter()
        for sign, lst in ((-1, r.getListOfReactants()), (1, r.getListOfProducts())):
            for sr in lst: st[sr.getSpecies()] += sign * sr.getStoichiometry()
        if not any(abs(st.get(s, 0)) > 0 for s in d0): continue
        kl = r.getKineticLaw()
        if kl is None or not kl.isSetMath(): continue
        lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
              [kl.getParameter(i) for i in range(kl.getNumParameters())]
        walk(kl.getMath(), {lp.getId() for lp in lps}, r.getId(), assign, False, out, frozenset())
    return out, rc

def classify(path, name):
    ex1, _ = static_exponent_set(path, True); ex0, _ = static_exponent_set(path, False)
    raw = raw_harness_names(libsbml.readSBMLFromFile(path).getModel())
    if name not in ex1: return False, ["not an exponent parameter by static reading"]
    mech = []
    if "::" in name:
        rid, lid = name.split("::", 1)
        if lid in raw.get(rid, set()): mech.append("local parameter: bare name in the harness's exponent set; scoped name never matches")
    if name not in ex0: mech.append("exponent visible only after function-definition expansion")
    if "rule" in ex1.get(name, set()): mech.append("exponent reached through an assignment rule")
    if "root" in ex1.get(name, set()): mech.append("exponent through root(degree, x)")
    if not mech: mech.append("exponent in a raw kinetic law of an active reaction (no scope, function or rule step)")
    return True, mech
