"""TORUS cohort wrapper v0.3 — exact numbers and known quantities (owner ruling D2, defects C1 and C2; safeguard S1).

Everything here is pure: no engine, no file of the cohort. Numbers on exact paths are read from the text of the SBML file
and tied to the libSBML tree by position (S1.6). Nothing is read through a double; a double is only compared with.
"""
import math, re
import xml.etree.ElementTree as ET
from fractions import Fraction
import libsbml
import sympy as sp

DEC = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")          # decimal text, with or without an exponent
PLAIN = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)$")                       # mantissa of an e-notation <cn>
INT = re.compile(r"^[+-]?\d+$")
NUMBERS = {libsbml.AST_INTEGER, libsbml.AST_REAL, libsbml.AST_REAL_E, libsbml.AST_RATIONAL}
OPS = {"plus": {libsbml.AST_PLUS}, "minus": {libsbml.AST_MINUS}, "times": {libsbml.AST_TIMES}, "divide": {libsbml.AST_DIVIDE},
       "power": {libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER}}
CONSTANTS = {"pi": libsbml.AST_CONSTANT_PI, "exponentiale": libsbml.AST_CONSTANT_E, "true": libsbml.AST_CONSTANT_TRUE,
             "false": libsbml.AST_CONSTANT_FALSE}
MAX_EXP10 = 4000


def _loc(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _frac(text, pattern):
    if not isinstance(text, str):
        return None
    s = text.strip()
    if not pattern.match(s):
        return None
    m = re.search(r"[eE]([+-]?\d+)$", s)
    if m and abs(int(m.group(1))) > MAX_EXP10:
        return None
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None


def _Q(fr):
    return None if fr is None else sp.Rational(fr.numerator, fr.denominator)


def _F(q):
    return Fraction(int(q.p), int(q.q))


# ------------------------------------------------------------------------------------------------ reading a literal
def literal_value(source, kind, text):
    """Exact value of a numerical literal as written, or None when it has none (rule C2.2 and C2.4).
    source "cn": kind real | integer | rational | e-notation (text: a string, or the two strings around <sep/>);
    source "attribute": kind double (the text of a size or value attribute)."""
    if source == "attribute":
        return _Q(_frac(text, DEC)) if kind == "double" else None
    if not source == "cn":
        return None
    if kind == "real":
        return _Q(_frac(text, DEC))
    if kind == "integer":
        return _Q(_frac(text, INT))
    if kind in ("rational", "e-notation") and isinstance(text, (list, tuple)) and len(text) == 2:
        if kind == "rational":
            a, b = _frac(text[0], INT), _frac(text[1], INT)
            return None if (a is None or b is None or b == 0) else _Q(a / b)
        m, e = _frac(text[0], PLAIN), _frac(text[1], INT)
        if m is None or e is None or abs(e) > MAX_EXP10:
            return None
        return _Q(m * Fraction(10) ** int(e))
    return None


# ----------------------------------------------------------------------------------------------------------- guards
def guard_double(exact, libsbml_double):
    """Consistency check only: the exact value, rounded to a double, is the double libSBML holds."""
    try:
        f = float(_F(sp.Rational(exact)))
    except (OverflowError, TypeError, ValueError):
        return "unavailable"
    ok = isinstance(libsbml_double, float) and math.isfinite(libsbml_double) and f == libsbml_double
    return "consistent" if ok else "unavailable"


def guard_count(cn_elements, numeric_nodes):
    """Consistency check only: as many <cn> elements as numeric nodes that come from one."""
    return "consistent" if cn_elements == numeric_nodes else "unavailable"


def engine_effective_exponent(v):
    """The exponent both frozen engines put in place of a parameter whose value is the double v (fix_exponents):
    sympy.nsimplify(v, rational=True) when |v| < 10^6; otherwise the engine keeps a floating-point number: None."""
    if not isinstance(v, float) or not math.isfinite(v) or not abs(v) < 1e6:
        return None
    r = sp.nsimplify(v, rational=True)
    return r if r.is_Rational else None


def guard_exponent(assigned, engine_value):
    """S1.4: the exact value of a fixed exponent equals the engine's effective exponent as rational numbers."""
    try:
        eff = engine_effective_exponent(float(engine_value))
        a = None if assigned is None else sp.Rational(assigned)
    except (TypeError, ValueError):
        return "fallback"
    return "consistent" if (eff is not None and a is not None and a == eff) else "fallback"


def known_value(kind, text, libsbml_double=None, engine_exponent=None, rule_defined=False):
    """Exact value of a known quantity that no initial assignment targets, from the text of its attribute.
    Returns (value, None) or (None, "rule" | "exact value" | "exponent"). A quantity a rule defines has no attribute value
    the wrapper may use (addendum A1 to S1)."""
    if rule_defined:
        return None, "rule"
    q = literal_value("attribute", "double", text)
    if q is None or (libsbml_double is not None and not guard_double(q, libsbml_double) == "consistent"):
        return None, "exact value"
    if kind == "exponent" and not (engine_exponent is not None and q == engine_exponent):
        return None, "exponent"
    return q, None


def aux_class(name, parameters, rules, targets, known):
    """S1.3: "free" only for a global parameter that no rule and no initial assignment targets and that is not a known
    quantity (a compartment, or a parameter TORUS fixes because it stands in an exponent)."""
    free = name in parameters and name not in rules and name not in targets and name not in known
    return "free" if free else "unresolved"


# --------------------------------------------------------------------------------------------- structural pairing
class NoCorrespondence(Exception):
    pass


def _cn_value(el, node):
    """(exact value or None) of a <cn> element against the numeric node at the same position."""
    kind = (el.attrib.get("type") or "real").strip()
    kids = list(el)
    seps = [k for k in kids if _loc(k.tag) == "sep"]
    t = node.getType()
    if kind in ("rational", "e-notation"):
        if not (len(kids) == 1 and len(seps) == 1):
            return None
        text = [el.text or "", seps[0].tail or ""]
    else:
        if kids:
            return None
        text = el.text
    q = literal_value("cn", kind, text)
    if q is None:
        return None
    if kind == "integer":
        ok = t == libsbml.AST_INTEGER and node.getInteger() == int(q)
    elif kind == "rational":
        ok = t == libsbml.AST_RATIONAL and node.getNumerator() == int(text[0]) and node.getDenominator() == int(text[1])
    elif kind == "real":
        ok = t == libsbml.AST_REAL and guard_double(q, node.getReal()) == "consistent"
    elif kind == "e-notation":
        ok = (t == libsbml.AST_REAL_E and node.getExponent() == int(text[1])
              and guard_double(_Q(_frac(text[0], PLAIN)), node.getMantissa()) == "consistent")
    else:
        ok = False
    return q if ok else None


def _descend(el, node, path, st):
    tag, t, n = _loc(el.tag), node.getType(), node.getNumChildren()
    if tag == "semantics":
        kids = list(el)
        if not kids:
            raise NoCorrespondence("empty semantics")
        return _descend(kids[0], node, path, st)
    if tag == "cn":
        if n or t not in NUMBERS:
            raise NoCorrespondence(f"literal against a node that is not numeric at {path}")
        st["cn"] += 1; st["numeric"] += 1
        q = _cn_value(el, node)
        if q is None:
            st["missing"].append(path)
        else:
            st["leaves"][path] = q
        return
    if tag == "ci":
        if n or not t == libsbml.AST_NAME or not node.getName() == (el.text or "").strip():
            raise NoCorrespondence(f"name at {path}")
        return
    if tag == "csymbol":
        if n or t not in (libsbml.AST_NAME_TIME, libsbml.AST_NAME_AVOGADRO):
            raise NoCorrespondence(f"csymbol at {path}")
        return
    if tag in CONSTANTS:
        if n or not t == CONSTANTS[tag]:
            raise NoCorrespondence(f"constant at {path}")
        return
    if tag in ("notanumber", "infinity"):
        if n or not t == libsbml.AST_REAL:
            raise NoCorrespondence(f"{tag} at {path}")
        st["missing"].append(path)                        # a numeric node without an exact value
        return
    if not tag == "apply":
        raise NoCorrespondence(f"element <{tag}> is not handled")
    kids = list(el)
    if not kids:
        raise NoCorrespondence("empty apply")
    op, opn = kids[0], _loc(kids[0].tag)
    quals = {_loc(k.tag): k for k in kids[1:] if _loc(k.tag) in ("degree", "logbase")}
    args = [k for k in kids[1:] if _loc(k.tag) not in ("degree", "logbase")]
    if any(_loc(k.tag) == "bvar" for k in args):
        raise NoCorrespondence("bound variable")
    if opn == "ci":                                       # call of a function definition
        if not t == libsbml.AST_FUNCTION or not node.getName() == (op.text or "").strip() or not n == len(args):
            raise NoCorrespondence(f"function call at {path}")
    elif opn in ("root", "log"):
        want, qual, implied = ((libsbml.AST_FUNCTION_ROOT, "degree", 2) if opn == "root" else (libsbml.AST_FUNCTION_LOG, "logbase", 10))
        if not t == want or not n == 2 or not len(args) == 1:
            raise NoCorrespondence(f"{opn} at {path}")
        if qual in quals:
            qk = list(quals[qual])
            if not len(qk) == 1:
                raise NoCorrespondence(f"{qual} at {path}")
            _descend(qk[0], node.getChild(0), path + (0,), st)
        else:
            c = node.getChild(0)
            if not c.getType() == libsbml.AST_INTEGER or not c.getInteger() == implied:
                raise NoCorrespondence(f"implied {qual} at {path}")
            st["leaves"][path + (0,)] = sp.Integer(implied); st["numeric"] += 1; st["implied"] += 1
        return _descend(args[0], node.getChild(1), path + (1,), st)
    elif opn in OPS:
        if t not in OPS[opn]:
            raise NoCorrespondence(f"operator <{opn}/> against another node at {path}")
        if opn in ("plus", "times") and len(args) > 2:    # libSBML nests a sum or product of several terms to the left
            cur, cpath = node, path
            for k in range(len(args) - 1, 1, -1):
                if cur.getType() not in OPS[opn] or not cur.getNumChildren() == 2:
                    raise NoCorrespondence(f"nesting of <{opn}/> at {cpath}")
                _descend(args[k], cur.getChild(1), cpath + (1,), st)
                cur, cpath = cur.getChild(0), cpath + (0,)
            if cur.getType() not in OPS[opn] or not cur.getNumChildren() == 2:
                raise NoCorrespondence(f"nesting of <{opn}/> at {cpath}")
            _descend(args[0], cur.getChild(0), cpath + (0,), st)
            return _descend(args[1], cur.getChild(1), cpath + (1,), st)
        if not n == len(args):
            raise NoCorrespondence(f"arity of <{opn}/> at {path}")
    else:                                                 # any other operator: same name, same arity
        if not node.getName() == opn or not n == len(args) or t in NUMBERS or t == libsbml.AST_NAME:
            raise NoCorrespondence(f"operator <{opn}/> at {path}")
    for i, a in enumerate(args):
        _descend(a, node.getChild(i), path + (i,), st)


def _count_numeric(node):
    return (1 if node.getType() in NUMBERS else 0) + sum(_count_numeric(node.getChild(i)) for i in range(node.getNumChildren()))


def _count_cn(el):
    if _loc(el.tag) in ("annotation", "annotation-xml"):
        return 0
    return (1 if _loc(el.tag) == "cn" else 0) + sum(_count_cn(k) for k in el)


def pair(math, ast):
    """S1.6: descend the <math> element and the libSBML tree in parallel. Returns dict(outcome, leaves, reason) with
    outcome "paired" (leaves: path in the tree -> exact rational, for every numeric node), "no correspondence" (shape,
    operator or name differ) or "unavailable" (a literal has no exact value, or is not the number libSBML holds there)."""
    if isinstance(math, str):
        try:
            math = ET.fromstring(math)
        except ET.ParseError as e:
            return dict(outcome="no correspondence", leaves={}, reason=f"XML: {e}")
    kids = list(math) if math is not None else []
    if ast is None or math is None or not _loc(math.tag) == "math" or not len(kids) == 1:
        return dict(outcome="no correspondence", leaves={}, reason="no tree, or <math> without exactly one child")
    st = dict(leaves={}, missing=[], cn=0, numeric=0, implied=0)
    try:
        _descend(kids[0], ast, (), st)
    except NoCorrespondence as e:
        return dict(outcome="no correspondence", leaves={}, reason=str(e))
    total = _count_numeric(ast)
    if st["missing"]:
        return dict(outcome="unavailable", leaves=st["leaves"], reason=f"no exact value at {st['missing'][:3]}")
    if not (guard_count(_count_cn(kids[0]), st["cn"]) == "consistent" and guard_count(st["cn"], total - st["implied"]) == "consistent"
            and len(st["leaves"]) == total):
        return dict(outcome="unavailable", leaves=st["leaves"], reason="count of literals and numeric nodes")
    return dict(outcome="paired", leaves=st["leaves"], reason=None)


def numeric_paths(node, path=()):
    """Paths of the numeric nodes of a tree, in pre-order."""
    if node.getType() in NUMBERS:
        return [path]
    out = []
    for i in range(node.getNumChildren()):
        out += numeric_paths(node.getChild(i), path + (i,))
    return out


# ------------------------------------------------------------------------------------- expression with exact numbers
ORDER_TRAP = re.compile(r"(?<![A-Za-z0-9_])(root|log)\s*\(")       # libSBML: root(n, x), log(b, x); sympy reads the arguments the other way


def build(node, leaves, loc, prefix=()):
    """S1.5: the sympy expression of the subtree `node` (absolute path `prefix`), every numeric leaf replaced by its exact
    rational BEFORE the expression is formed. Returns None when a leaf has no exact rational, when a floating-point
    number is found in the result, or when the text holds a form sympy does not read as libSBML means it (addendum A1 to
    S1: a root that is not printed as sqrt, a logarithm with a written base that is not printed as log10).
    The text is the one libSBML prints, as in v0.2, with a name in place of each number."""
    lits, kept = {}, [0]
    if any(str(k).startswith("_lit") for k in loc):
        return None
    copy = node.deepCopy()

    def repl(c, path, keep=None):
        if c.getType() in NUMBERS:
            v = leaves.get(path)
            if not isinstance(v, sp.Rational):
                raise NoCorrespondence("leaf without exact rational")
            if keep is not None and c.getType() == libsbml.AST_INTEGER and v == keep:
                kept[0] += 1                              # the integer degree 2 or base 10: libSBML prints sqrt(x) or log10(x), as in v0.2
                return
            name = "_lit" + "_".join(str(i) for i in path)
            lits[name] = v
            c.setType(libsbml.AST_NAME); c.setName(name)
            return
        special = {libsbml.AST_FUNCTION_ROOT: 2, libsbml.AST_FUNCTION_LOG: 10}.get(c.getType())
        for i in range(c.getNumChildren()):
            repl(c.getChild(i), path + (i,), special if i == 0 else None)

    try:
        repl(copy, tuple(prefix))
    except NoCorrespondence:
        return None
    if not _count_numeric(copy) == kept[0]:
        return None
    text = libsbml.formulaToL3String(copy)
    if ORDER_TRAP.search(text):
        return None
    e = sp.sympify(text.replace("^", "**"), locals={**loc, **lits})
    if not isinstance(e, sp.Basic) or e.atoms(sp.Float) or any(isinstance(a, float) for a in lits.values()):
        return None
    return e


def floats_in(obj):
    """Places of a JSON-like record that hold a floating-point number: a Python float, or a string sympy reads with one."""
    found = []

    def go(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                go(v, f"{path}/{k}")
        elif isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                go(v, f"{path}/{i}")
        elif isinstance(o, float):
            found.append((path, repr(o)))
        elif isinstance(o, str):
            if re.search(r"(?<![A-Za-z_0-9])\d+\.\d|(?<![A-Za-z_0-9.])\d+[eE][+-]?\d", o):
                found.append((path, o[:120]))
    go(obj, "")
    return found


# ------------------------------------------------------------------------------- assignments that target a known quantity
def decide_known_targets(targets, written, unread, exprs, dens, kinds, known_values, engine_exponents, sym):
    """S1.1 and S1.2. For each known quantity in `targets`: ("value-set", value) | ("dependency", None) | ("empty", None) |
    ("fallback", None).
    written: target of an initial assignment -> names written in its tree; unread: target -> True when its tree holds a node
    the walker does not read; exprs: target -> exact expression; dens: target -> exact expressions of its written
    denominators; kinds: known quantity -> "compartment" | "exponent"; known_values: known quantity that no assignment
    targets -> exact value or None; engine_exponents: fixed exponent -> the engine's effective exponent or None."""
    memo = {}

    def ev(t, stack):
        if t in memo:
            return memo[t]
        if t in stack:
            return ("fallback", None)
        rep, dep, fb = {}, False, False
        for m in sorted(written[t]):
            if m not in sym:
                dep = True; continue
            if m in written:
                r = ev(m, stack | {t})
                if r[0] == "dependency":
                    dep = True
                elif not r[0] == "value-set":
                    fb = True
                else:
                    rep[sym[m]] = r[1]
            elif m in known_values:
                if known_values[m] is None:
                    fb = True
                else:
                    rep[sym[m]] = known_values[m]
            else:
                dep = True
        if dep:
            res = ("dependency", None)
        elif fb or exprs.get(t) is None or any(d is None for d in dens.get(t, [])):
            res = ("fallback", None)
        else:
            dv = [sp.cancel(sp.together(d.xreplace(rep))) for d in dens.get(t, [])]
            if any(d == 0 for d in dv):
                res = ("empty", None)
            elif unread.get(t) or any(not (d.is_Rational is True) for d in dv):
                res = ("fallback", None)
            else:
                val = sp.cancel(sp.together(exprs[t].xreplace(rep)))
                if not (val.is_Rational is True):
                    res = ("fallback", None)
                elif kinds.get(t) == "compartment" and not val > 0:
                    res = ("fallback", None)
                elif kinds.get(t) == "exponent" and not (engine_exponents.get(t) is not None and val == engine_exponents[t]):
                    res = ("fallback", None)
                else:
                    res = ("value-set", val)
        if not stack:
            memo[t] = res
        return res

    return {t: ev(t, frozenset()) for t in targets}
