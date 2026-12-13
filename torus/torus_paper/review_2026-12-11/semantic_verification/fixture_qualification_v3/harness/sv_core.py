"""TORUS semantic verification harness v3, layer 1 (dynamical semantics). Amendments A2 and A3 govern.

Sides: T (the frozen TORUS engine, imported by hash), R1 (libRoadRunner), R2 (COPASI), H (hand-derived expressions,
fixtures only). The reader `sbml_info` uses libSBML only and no TORUS code; it supplies what is sampled, the reference
sets and the stoichiometry used for scales. Specification: drafts v0.2 and v0.3 with amendment A1.
Nothing here touches a cohort model; paths are given by the caller."""
import hashlib, importlib.util, json, math, os, random, tempfile
from fractions import Fraction
import libsbml, numpy as np, sympy as sp

REL, BAND, MINPTS, SEED = 1e-9, 1e-6, 8, 20261212
AVOGADRO_SCALE = 6.02214179e23           # used only inside the independent term scale U_r


# ----------------------------------------------------------------------------------------------------- utilities
def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_engine(path, sha=None, name="torus_engine_under_test"):
    if sha and not sha_file(path) == sha:
        raise RuntimeError(f"engine hash mismatch: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def close(a, b, scale):
    """Tolerance of v0.3 section 4.2: one scale in the quantity's own units; an all-zero scale demands exact zeros."""
    if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)):
        return None
    if scale == 0:
        return "pass" if a == 0 and b == 0 else "discrepancy"
    d = abs(a - b)
    return "pass" if d <= REL * scale else "band" if d <= BAND * scale else "discrepancy"


# ------------------------------------------------------------------------------- independent reader (libSBML only)
def _names(ast, out):
    if ast is None:
        return out
    if ast.getType() == libsbml.AST_NAME:
        out.add(ast.getName())
    for i in range(ast.getNumChildren()):
        _names(ast.getChild(i), out)
    return out


def _exponent_names(ast, out, inexp=False):
    """Names that occur inside the exponent of a power, by a plain walk of the MathML tree."""
    if ast is None:
        return out
    t = ast.getType()
    if t == libsbml.AST_NAME and inexp:
        out.add(ast.getName())
    power = t in (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER)
    for i in range(ast.getNumChildren()):
        _exponent_names(ast.getChild(i), out, inexp or (power and i == 1))
    return out


def sbml_info(path):
    doc = libsbml.readSBMLFromFile(path); m = doc.getModel()
    info = dict(level=m.getLevel(), version=m.getVersion(), species={}, params={}, comps={}, rules={}, ia={}, reactions={})
    for c in m.getListOfCompartments():
        info["comps"][c.getId()] = dict(size=c.getSize() if c.isSetSize() else None, dim=c.getSpatialDimensions(),
                                        constant=c.getConstant())
    for s in m.getListOfSpecies():
        info["species"][s.getId()] = dict(comp=s.getCompartment(), hosu=s.getHasOnlySubstanceUnits(),
            boundary=s.getBoundaryCondition(), constant=s.getConstant(),
            conc=s.getInitialConcentration() if s.isSetInitialConcentration() else None,
            amount=s.getInitialAmount() if s.isSetInitialAmount() else None)
    for p in m.getListOfParameters():
        info["params"][p.getId()] = dict(value=p.getValue() if p.isSetValue() else None, constant=p.getConstant())
    for r in m.getListOfRules():
        if r.isAssignment():
            info["rules"][r.getVariable()] = dict(formula=libsbml.formulaToL3String(r.getMath()), deps=sorted(_names(r.getMath(), set())))
    for a in m.getListOfInitialAssignments():
        info["ia"][a.getSymbol()] = dict(formula=libsbml.formulaToL3String(a.getMath()), deps=sorted(_names(a.getMath(), set())))
    for r in m.getListOfReactions():
        kl = r.getKineticLaw(); net = {}
        for sign, lst in ((-1, r.getListOfReactants()), (1, r.getListOfProducts())):
            for sr in lst:
                net[sr.getSpecies()] = net.get(sr.getSpecies(), Fraction(0)) + sign * Fraction(str(sr.getStoichiometry()))
        lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
              [kl.getParameter(i) for i in range(kl.getNumParameters())]
        info["reactions"][r.getId()] = dict(net={k: v for k, v in net.items() if v}, locals={lp.getId(): lp.getValue() for lp in lps},
            names=sorted(_names(kl.getMath(), set())), exponent_names=sorted(_exponent_names(kl.getMath(), set())),
            formula=libsbml.formulaToL3String(kl.getMath()))
    info["floating"] = sorted(s for s, v in info["species"].items() if not v["boundary"] and not v["constant"])
    return info


def model_value(info, name):
    """Model value of a sampled symbol in the quantity TORUS uses: concentration, or amount for hasOnlySubstanceUnits."""
    if name in info["species"]:
        s = info["species"][name]; V = info["comps"][s["comp"]]["size"]
        if s["hosu"]:
            return s["amount"] if s["amount"] is not None else (s["conc"] * V if s["conc"] is not None and V else None)
        return s["conc"] if s["conc"] is not None else (s["amount"] / V if s["amount"] is not None and V else None)
    if name in info["params"]:
        return info["params"][name]["value"]
    if "::" in name:
        rid, lid = name.split("::"); return info["reactions"][rid]["locals"][lid]
    return None


def sampled_symbols(info, fixed, with_locals=False):
    out = [s for s in info["species"] if s not in info["rules"]]
    out += [p for p in info["params"] if p not in info["rules"] and p not in fixed]
    if with_locals:
        out += [f"{rid}::{lid}" for rid, r in info["reactions"].items() for lid in r["locals"]]
    return out


def points(tag, info, names, n_each=4, targeted=(), times=(0.0,)):
    """12 positive points in three families, then the targeted points; deterministic in the file tag and SEED."""
    rng = random.Random(int(hashlib.sha256(f"{tag}|{SEED}".encode()).hexdigest(), 16))
    base = {n: model_value(info, n) for n in names}
    pts = []
    for fam in ("unit", "model", "wide"):
        for _ in range(n_each):
            p = {}
            for n in names:
                b = abs(base[n]) if (base[n] is not None and math.isfinite(base[n]) and not base[n] == 0) else 1.0
                p[n] = math.exp(rng.uniform(-1, 1)) if fam == "unit" else b * math.exp(rng.uniform(-1, 1)) if fam == "model" \
                    else math.exp(rng.uniform(-3, 3))
            pts.append((fam, p))
    for k, t in enumerate(targeted):
        p = {n: (base[n] if base[n] is not None else 1.0) for n in names}; p.update({a: b for a, b in t.items() if a in p})
        pts.append((f"targeted{k}", p))
    return [(fam, p, t) for fam, p in pts for t in times]


# ------------------------------------------------------------------------------------------------------- side T
class _FlipHosu:
    def __init__(self, s): self._s = s
    def getHasOnlySubstanceUnits(self): return not self._s.getHasOnlySubstanceUnits()
    def __getattr__(self, a): return getattr(self._s, a)


class TSide:
    """The engine's own load(), fix_exponents() and ode_matrix(). `mut` names a deliberate corruption (mutation tests)."""
    def __init__(self, E, path, mut=None, inj=None):
        self.E, self.mut, self.inj = E, mut, dict(inj or {})
        md = E.load(path); E.fix_exponents(md); self.md = md
        for r in md["rxns"]:                    # A2 controls that change side T's expression (both precisions)
            if self.inj.get("zero_rate") == r["id"]:
                r["expr"] = sp.Integer(0)
            if self.inj.get("scale_expr", (None,))[0] == r["id"]:
                r["expr"] = r["expr"] * (1 + sp.Rational(str(self.inj["scale_expr"][1])))
        if mut == "boundary_dynamic":
            md["dyn"] = md["dyn"] + [s for s, sp_ in md["species"].items() if sp_.getBoundaryCondition()][:1]
        if mut == "stoich_sign":
            r = md["rxns"][0]; k = next(iter(r["stoich"])); r["stoich"][k] = -r["stoich"][k]
        if mut == "flip_hosu":
            md["species"] = {k: _FlipHosu(v) for k, v in md["species"].items()}
        self.assign = {r.getVariable(): r.getMath() for r in md["model"].getListOfRules() if r.isAssignment()}
        self._f = {}

    def _val(self, name, cfg):
        if self.mut == "swap_local_global":
            if "::" in name:
                name = name.split("::")[1]
            else:
                loc = [k for k in self.md["values"] if k.endswith("::" + name)]
                name = loc[0] if loc else name
        if name in cfg:
            return cfg[name]
        v = self.md["values"].get(name)
        return float(v) if v is not None else float("nan")

    def _eval(self, expr, cfg, t, prec=None):
        syms = sorted(expr.free_symbols, key=str)
        vals = [(0.0 if self.mut == "time_frozen" else t) if s == self.E.TIME else self._val(self.md["names"][s], cfg) for s in syms]
        if prec:
            return float(expr.evalf(prec, subs=dict(zip(syms, [sp.Float(repr(v), prec) for v in vals]))))
        key = (expr, tuple(syms))
        if key not in self._f:
            self._f[key] = sp.lambdify(syms, expr, modules=["math"])
        try:
            return float(self._f[key](*vals))
        except (ZeroDivisionError, ValueError, OverflowError, TypeError):
            return float("nan")

    def rates(self, cfg, t, prec=None):
        out = {r["id"]: self._eval(r["expr"], cfg, t, prec) for r in self.md["rxns"]}
        bd = self.inj.get("band_double")          # A2 control C-B1: double-precision result only
        if bd and prec is None and bd[0] in out:
            out[bd[0]] = out[bd[0]] * (1 + bd[1])
        return out

    def rate_scales(self, cfg, t):
        f = self.inj.get("inflate_Tr", 1.0)
        return {r["id"]: f * sum(abs(self._eval(term, cfg, t)) for term in sp.Add.make_args(r["expr"])) for r in self.md["rxns"]}

    def ddt(self, rates):
        try:
            A = self.E.ode_matrix(self.md, self.md["dyn"], unit_volumes=(self.mut == "unit_volumes"))
        except ZeroDivisionError:
            return None
        v = np.array([rates[r["id"]] for r in self.md["rxns"]])
        return dict(zip(self.md["dyn"], (A @ v).tolist()))

    def rule_values(self, cfg, t, targets=(), prec=None):
        """Value of every assignment-rule target as the engine's converter and substitution give it (harness glue
        around the engine's ast2sym; the engine itself keeps no symbol for a substituted target)."""
        E, md, cache = self.E, self.md, {}
        def res(n):
            if n in self.assign:
                if n not in cache:
                    cache[n] = E.ast2sym(self.assign[n], res, {})
                return cache[n]
            if n not in md["sym"]:
                md["sym"][n] = sp.Symbol(f"x_{n}", positive=True); md["names"][md["sym"][n]] = n
            return md["sym"][n]
        c = {} if self.mut == "stale_rules" else cfg      # mutation 8: targets evaluated once, at the model's own values
        out = {n: self._eval(res(n), c, t, prec) for n in self.assign}
        for n in targets:                    # a rule target of the file that this side holds as an ordinary symbol
            if n not in out:
                out[n] = self._val(n, c)
        return out


# ------------------------------------------------------------------------------------------------------ side R1
class RoadRunnerSide:
    name = "R1"

    def __init__(self, path, info):
        import roadrunner
        roadrunner.Logger.setLevel(roadrunner.Logger.LOG_FATAL)
        self.rr = roadrunner.RoadRunner(path); self.info = info

    def _key(self, n):
        return n if (n not in self.info["species"] or self.info["species"][n]["hosu"]) else f"[{n}]"

    def set(self, cfg, t):
        for n, v in cfg.items():
            if "::" not in n:
                self.rr.setValue(self._key(n), float(v))
        self.rr.model.setTime(float(t))

    def read(self, names):
        out = {n: self.rr.getValue(self._key(n)) for n in names if "::" not in n}
        out["time"] = self.rr.model.getTime(); return out

    def rates(self):
        return {r: self.rr.getValue(r) for r in self.rr.model.getReactionIds()}

    def ddt(self, states):
        return {s: self.rr.getValue((s if self.info["species"][s]["hosu"] else f"[{s}]") + "'") for s in states}

    def value(self, n):
        return self.rr.getValue(self._key(n))

    def comp(self, c):
        return self.rr.getValue(c)

    def sets(self):
        return dict(floating=sorted(self.rr.model.getFloatingSpeciesIds()), boundary=sorted(self.rr.model.getBoundarySpeciesIds()))


# ------------------------------------------------------------------------------------------------------ side R2
class CopasiSide:
    name = "R2"

    def __init__(self, path, info, relaxed=True):
        import COPASI
        self.C = COPASI; self.info = info
        self.dm = COPASI.CRootContainer.addDatamodel()
        if not self.dm.importSBML(path):
            raise RuntimeError("COPASI could not import the file")
        self.mod = self.dm.getModel(); self.q = self.mod.getQuantity2NumberFactor()
        self.mets = {m.getSBMLId(): m for m in self.mod.getMetabolites()}
        self.vals = {v.getSBMLId(): v for v in self.mod.getModelValues()}
        self.comps = {c.getSBMLId(): c for c in self.mod.getCompartments()}
        self.rx = {r.getSBMLId(): r for r in self.mod.getReactions()}
        self.dropped_initial_expressions = []
        if relaxed:   # a relaxed configuration sets targets independently: the initial expression must not overwrite them
            for k, o in list(self.vals.items()) + list(self.mets.items()):
                if o.getInitialExpression():
                    self.dropped_initial_expressions.append(k); o.setInitialExpression("")

    def _vol(self, sid):
        return self.comps[self.info["species"][sid]["comp"]].getInitialValue()

    def set(self, cfg, t):
        ch = self.C.ObjectStdVector()
        for n, v in cfg.items():
            if n in self.mets:
                amount = float(v) if self.info["species"][n]["hosu"] else float(v) * self._vol(n)
                self.mets[n].setInitialValue(amount * self.q); ch.push_back(self.mets[n].getInitialValueReference())
            elif n in self.vals:
                self.vals[n].setInitialValue(float(v)); ch.push_back(self.vals[n].getInitialValueReference())
        self.mod.setInitialTime(float(t)); self.mod.updateInitialValues(ch); self.mod.applyInitialValues()

    def value(self, n):
        if n in self.mets:
            return self.mets[n].getValue() / self.q if self.info["species"][n]["hosu"] else self.mets[n].getConcentration()
        return self.vals[n].getValue()

    def comp(self, c):
        return self.comps[c].getInitialValue()

    def initialise(self):
        """Constrained configurations: evaluate the file's initial expressions and move to the initial state."""
        self.mod.updateInitialValues(self.C.CCore.Framework_Concentration); self.mod.applyInitialValues()

    def read(self, names):
        out = {n: self.value(n) for n in names if "::" not in n}; out["time"] = self.mod.getTime(); return out

    perturb = None                               # A2 control C-O1b: (reaction, relative factor) on R2's reported rate

    def rates(self):
        out = {k: r.getFlux() for k, r in self.rx.items()}
        if self.perturb and self.perturb[0] in out:
            out[self.perturb[0]] = out[self.perturb[0]] * (1 + self.perturb[1])
        return out

    def ddt(self, states):
        return {s: (self.mets[s].getRate() / self.q if self.info["species"][s]["hosu"] else self.mets[s].getConcentrationRate())
                for s in states}

    def sets(self):
        st = {k: m.getStatus() for k, m in self.mets.items()}
        return dict(floating=sorted(k for k, s in st.items() if s in (2, 3)), boundary=sorted(k for k, s in st.items() if s not in (2, 3)))


# ------------------------------------------------------------------------------------- side H (fixtures only)
def hand(expected, cfg, t, info):
    ns = {k.replace("::", "__"): v for k, v in cfg.items()}
    ns.update({c: v["size"] for c, v in info["comps"].items() if v["size"] is not None}); ns["time"] = t
    ns.update({f: getattr(math, f) for f in ("sin", "exp", "log")}); ns.update(abs=abs, max=max, min=min)
    for p, v in info["params"].items():
        ns.setdefault(p, v["value"])
    for rid, r in info["reactions"].items():
        for lid, v in r["locals"].items():
            ns.setdefault(f"{rid}__{lid}", v)
    rules = {k: eval(v, {"__builtins__": {}}, ns) for k, v in expected.get("rule_values", {}).items()}
    rates = {k: eval(v, {"__builtins__": {}}, ns) for k, v in expected["rates"].items()}
    ns2 = dict(ns); ns2.update(rates)
    ddt = {k: (None if v is None else eval(v, {"__builtins__": {}}, ns2)) for k, v in expected["ddt"].items()}
    return rules, rates, ddt


# -------------------------------------------------------------------------------------------- derived file copies
def copy_with(path, outdir, tag, edit):
    doc = libsbml.readSBMLFromFile(path); edit(doc.getModel(), doc)
    out = os.path.join(outdir, f"{tag}_{os.path.basename(path)}")
    libsbml.writeSBMLToFile(doc, out); return out


def promote_locals(path, outdir):
    def edit(m, doc):
        pr = libsbml.ConversionProperties(); pr.addOption("promoteLocalParameters", True)
        if not doc.convert(pr) == libsbml.LIBSBML_OPERATION_SUCCESS:
            raise RuntimeError("promotion failed")
    return copy_with(path, outdir, "promoted", edit)


def valid_compartments(info):
    """Compartments that pass P3 may perturb (v0.2 part II): constant, size set and positive, nonzero dimension, no rule or
    initial assignment on them."""
    return [c for c, v in info["comps"].items() if v["constant"] and v["size"] is not None and v["size"] > 0
            and not v["dim"] == 0 and c not in info["rules"] and c not in info["ia"]]


def deriv_scales(info, kept, states, rate_abs, refs=()):
    """Scale of each derivative in its own units (v0.3 section 4.2): sum over kept reactions of |n| |v| / V, with V = 1 for
    amount species. Where the file sets no size, the size a reference engine holds is used for the scale only."""
    out = {}
    for s in states:
        sp_ = info["species"][s]; V = 1.0 if sp_["hosu"] else info["comps"][sp_["comp"]]["size"]
        if V is None:
            held = [R.comp(sp_["comp"]) for R in refs]
            V = held[0] if held and all(h == held[0] for h in held) else float("nan")
        tot = 0.0
        for r in kept:
            n = float(info["reactions"][r]["net"].get(s, 0))
            if n:
                tot += abs(n) * abs(rate_abs.get(r, float("nan"))) / V if V else float("nan")
        out[s] = tot
    return out


# ------------------------------------------------------------------------- independent term scale U_r (A2, sect. 1)
class TermScale:
    """Absolute expansion of each SBML kinetic law, from the SBML file alone (A3, section 1.2): libSBML only, no TORUS
    code, no value from any evaluator. Assignment-rule targets are evaluated from their own SBML expressions and
    compartment sizes are taken from the file."""
    _F1 = {}

    def __init__(self, path, info):
        doc = libsbml.readSBMLFromFile(path)
        pr = libsbml.ConversionProperties(); pr.addOption("expandFunctionDefinitions", True); doc.convert(pr)
        m = doc.getModel(); self.info = info; self.laws = {}; self.rules = []
        for r in m.getListOfRules():
            if r.isAssignment() and r.isSetMath():
                self.rules.append((r.getVariable(), r.getMath().deepCopy()))
        for r in m.getListOfReactions():
            kl = r.getKineticLaw()
            if kl is not None and kl.isSetMath():
                self.laws[r.getId()] = kl.getMath().deepCopy()
        if not TermScale._F1:
            for nm, fn in (("EXP", math.exp), ("LN", math.log), ("ABS", abs), ("SIN", math.sin), ("COS", math.cos),
                           ("TAN", math.tan), ("SINH", math.sinh), ("COSH", math.cosh), ("TANH", math.tanh),
                           ("FLOOR", math.floor), ("CEILING", math.ceil)):
                TermScale._F1[getattr(libsbml, f"AST_FUNCTION_{nm}")] = fn

    def _v(self, n, env, rid):
        T = n.getType(); c = [n.getChild(i) for i in range(n.getNumChildren())]
        if T == libsbml.AST_INTEGER:
            return float(n.getInteger())
        if T in (libsbml.AST_REAL, libsbml.AST_REAL_E):
            return n.getReal()
        if T == libsbml.AST_RATIONAL:
            return n.getNumerator() / n.getDenominator()
        if T == libsbml.AST_NAME:
            nm = n.getName(); k = f"{rid}::{nm}"
            return env[k] if k in env else env[nm]
        if T == libsbml.AST_NAME_TIME:
            return env["__time__"]
        if T == libsbml.AST_NAME_AVOGADRO:
            return AVOGADRO_SCALE
        if T == libsbml.AST_CONSTANT_E:
            return math.e
        if T == libsbml.AST_CONSTANT_PI:
            return math.pi
        v = [self._v(x, env, rid) for x in c]
        if T == libsbml.AST_PLUS:
            return sum(v)
        if T == libsbml.AST_MINUS:
            return -v[0] if len(v) == 1 else v[0] - v[1]
        if T == libsbml.AST_TIMES:
            out = 1.0
            for x in v:
                out *= x
            return out
        if T == libsbml.AST_DIVIDE:
            return v[0] / v[1]
        if T in (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER):
            return v[0] ** v[1]
        if T == libsbml.AST_FUNCTION_ROOT:
            return v[1] ** (1 / v[0]) if len(v) == 2 else math.sqrt(v[0])
        if T == libsbml.AST_FUNCTION_LOG:
            return math.log(v[1], v[0]) if len(v) == 2 else math.log10(v[0])
        if T == libsbml.AST_FUNCTION_MAX:
            return max(v)
        if T == libsbml.AST_FUNCTION_MIN:
            return min(v)
        if T in TermScale._F1:
            return TermScale._F1[T](v[0])
        raise ValueError(f"construct {n.getName() or T}")

    def _s(self, n, env, rid):
        T = n.getType(); c = [n.getChild(i) for i in range(n.getNumChildren())]
        if T in (libsbml.AST_PLUS, libsbml.AST_MINUS):
            return sum(self._s(x, env, rid) for x in c)
        if T == libsbml.AST_TIMES:
            out = 1.0
            for x in c:
                out *= self._s(x, env, rid)
            return out
        if T == libsbml.AST_DIVIDE:
            return self._s(c[0], env, rid) / abs(self._v(c[1], env, rid))
        if T in (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER):
            e = self._v(c[1], env, rid)
            if float(e).is_integer() and e >= 1:
                return self._s(c[0], env, rid) ** int(e)
        return abs(self._v(n, env, rid))

    def scales(self, cfg, t):
        """U_r for every reaction; None where it cannot be formed."""
        env = {}
        for sid in self.info["species"]:
            env[sid] = cfg[sid] if sid in cfg else model_value(self.info, sid)
        for pid, p in self.info["params"].items():
            env[pid] = cfg.get(pid, p["value"])
        for rid, r in self.info["reactions"].items():
            for lid, v in r["locals"].items():
                env[f"{rid}::{lid}"] = cfg.get(f"{rid}::{lid}", v)
        for c, v in self.info["comps"].items():
            if v["size"] is not None:
                env[c] = v["size"]
        env["__time__"] = t
        todo = list(self.rules)                       # assignment rules in dependency order, by repeated passes
        for _ in range(len(todo) + 1):
            left = []
            for v, m_ in todo:
                try:
                    env[v] = float(self._v(m_, env, ""))
                except Exception:
                    left.append((v, m_))
            if len(left) == len(todo):
                break
            todo = left
        for v, _ in todo:
            env.pop(v, None)
        out = {}
        for rid, law in self.laws.items():
            try:
                out[rid] = float(self._s(law, env, rid))
                if not math.isfinite(out[rid]):
                    out[rid] = None
            except Exception:
                out[rid] = None
        return out


# ------------------------------------------------------------------------------------------------- layer 1 run
def _subverdict(c):
    formed = c["ok"] + c["band"] + c["bad"]
    return "not formed" if formed == 0 else ("agree" if c["band"] + c["bad"] == 0 else "disagree")


def run_layer1(E, path, workdir, expected=None, fixed=(), targeted=(), times=(0.0,), mut=None, t_path=None, with_locals=False,
               tag=None, xreader=None, inj=None, r2_perturb=None):
    """Blocks L1-A to L1-F for one file, under the tolerance rules of amendment A2. `inj` and `r2_perturb` are the
    harness-level injections of the A2 controls; `mut` the side-T mutations."""
    tag = tag or os.path.basename(path)
    info = sbml_info(path)
    out = dict(file=os.path.basename(path), blocks={}, notes=[], sides={})
    refs = {}
    for cls in (RoadRunnerSide, CopasiSide):
        try:
            refs[cls.name] = cls(path, info)
        except Exception as e:
            out["sides"][cls.name] = f"rejected: {type(e).__name__}: {str(e)[:160]}"
    if r2_perturb and "R2" in refs:
        refs["R2"].perturb = r2_perturb
    try:
        T = TSide(E, t_path or path, mut=mut, inj=inj)
    except Exception as e:
        out["sides"]["T"] = f"rejected: {type(e).__name__}: {str(e)[:160]}"
        out["blocks"] = {b: "PARTIAL" for b in ("L1-A", "L1-B", "L1-C", "L1-D", "L1-E", "L1-F")}
        return out
    md = T.md
    try:
        TS = TermScale(path, info)
    except Exception as e:
        TS = None; out["notes"].append(f"term scale unavailable: {type(e).__name__}")
    fixed = list(fixed) or list(md.get("fixed_exponent_params", []))
    names = sampled_symbols(info, fixed, with_locals)
    pts = points(tag, info, names, targeted=targeted, times=times)
    kept = [r["id"] for r in md["rxns"]]; states = list(md["dyn"])
    # ---- L1-E sets, L1-F removed reactions (exact)
    e_fail = [s for s in states if s not in info["floating"]]
    used_names = set().union(*[set(info["reactions"][r]["names"]) for r in kept]) if kept else set()
    missing = [s for s in info["floating"] if s not in states and (s in used_names or any(s in info["reactions"][r]["net"] for r in kept))]
    ref_sets = {k: r.sets() for k, r in refs.items()}
    ref_bad = {k: v for k, v in ref_sets.items() if not set(v["floating"]) == set(info["floating"]) - set(info["rules"])}
    out["blocks"]["L1-E"] = "FAIL" if (e_fail or missing) else "PASS"
    out["sets"] = dict(T_states=states, reader_floating=info["floating"], T_not_floating=e_fail, floating_missing_in_T=missing,
                       reference_sets=ref_sets, reference_floating_differs_from_reader=sorted(ref_bad))
    removed = [r for r in info["reactions"] if r not in kept]; out["removed_reactions"] = removed
    try:
        lvl, xsp, xrx = xreader.read_model(open(path, "rb").read())
        free = {s for s, f in xsp if f}; xnet = {r: {s: v for s, v in n.items() if v} for r, n in xrx}
        f_bad = [r for r in removed if any(s in free for s in xnet[r])]
        out["blocks"]["L1-F"] = "FAIL" if f_bad else "PASS"; out["L1-F reader"] = "X"
        out["reader_X_equals_libsbml_reader"] = free == set(info["floating"]) and \
            all(xnet[r] == info["reactions"][r]["net"] for r in info["reactions"])
    except Exception as e:
        out["blocks"]["L1-F"] = "PARTIAL"; out["notes"].append(f"reader X: {type(e).__name__}: {str(e)[:100]}")
    # ---- numerical blocks
    PAIRS = ("T~R1", "T~R2", "R1~R2", "T~H", "R1~H", "R2~H")
    stat = {b: {k: dict(ok=0, band=0, bad=0, skipped=0) for k in PAIRS} for b in ("L1-B", "L1-C", "L1-D")}
    rounding = {b: 0 for b in stat}
    kap = {b: {k: dict(max_kappa=None, term_scale_only=0) for k in PAIRS} for b in ("L1-C", "L1-D")}
    tr_over_u = 0.0
    readback = {k: dict(ok=0, mismatch=0) for k in refs}; held = {}
    worst, examples, finite_pts, u_missing = {}, [], {k: 0 for k in refs}, set()
    for fam, cfg, t in pts:
        vals = {}
        for k, R in refs.items():
            try:
                R.set(cfg, t); got = R.read(names)
            except Exception as e:
                readback[k]["mismatch"] += 1; out["notes"].append(f"{k} could not set a configuration: {type(e).__name__}: {str(e)[:100]}"); continue
            okc = all(got[n] == cfg[n] or abs(got[n] - cfg[n]) <= 1e-15 * abs(cfg[n]) for n in names if "::" not in n) and got["time"] == t
            for c, v in info["comps"].items():
                h = R.comp(c); held.setdefault(k, {})[c] = h
                okc = okc and (v["size"] is None or h == v["size"] or abs(h - v["size"]) <= 1e-15 * abs(v["size"]))
            if not okc:
                readback[k]["mismatch"] += 1; continue
            readback[k]["ok"] += 1
            try:
                vals[k] = dict(rates=R.rates(), ddt=R.ddt(states), rules={n: R.value(n) for n in info["rules"]})
            except Exception as e:
                out["notes"].append(f"{k} could not evaluate: {type(e).__name__}: {str(e)[:100]}")
        tr = T.rates(cfg, t); tsc = T.rate_scales(cfg, t); td = T.ddt(tr); trl = T.rule_values(cfg, t, list(info["rules"]))
        vals["T"] = dict(rates=tr, ddt=td, rules=trl)
        if expected:
            try:
                hr, hrt, hd = hand(expected, cfg, t, info); vals["H"] = dict(rates=hrt, ddt=hd, rules=hr)
            except Exception as e:
                out["notes"].append(f"H could not evaluate at a point: {type(e).__name__}: {str(e)[:80]}")
        for k in refs:
            if k in vals and all(math.isfinite(x) for x in vals[k]["rates"].values()):
                finite_pts[k] += 1
        U = TS.scales(cfg, t) if TS is not None else {}
        u_missing |= {r for r in kept if U.get(r) is None}
        for r in kept:                              # side T's own term scale: diagnostic only (A3, 1.1)
            if U.get(r):
                tr_over_u = max(tr_over_u, tsc[r] / U[r])
        refrates = vals.get("R1", vals.get("R2", vals.get("H", vals["T"])))["rates"]
        dscale = deriv_scales(info, kept, states, refrates, list(refs.values()))
        hp = {}
        def high(key):                         # side T at 50 digits, computed once per point (A2, section 2)
            if key not in hp:
                r50 = T.rates(cfg, t, prec=50)
                hp["rates"] = r50; hp["ddt"] = T.ddt(r50); hp["rules"] = T.rule_values(cfg, t, list(info["rules"]), prec=50)
            return hp[key]
        for a, b in (("T", "R1"), ("T", "R2"), ("R1", "R2"), ("T", "H"), ("R1", "H"), ("R2", "H")):
            if a not in vals or b not in vals:
                continue
            pair = f"{a}~{b}"
            for block, key, items in (("L1-C", "rates", kept), ("L1-D", "ddt", states), ("L1-B", "rules", list(info["rules"]))):
                if vals[a][key] is None or vals[b][key] is None:
                    stat[block][pair]["skipped"] += len(items); continue
                for it in items:
                    x, y = vals[a][key].get(it), vals[b][key].get(it)
                    if x is None or y is None or not (math.isfinite(x) and math.isfinite(y)):
                        stat[block][pair]["skipped"] += 1; continue
                    m_ = max(abs(x), abs(y))
                    base = U.get(it) if key == "rates" else (dscale[it] if key == "ddt" else None)
                    if key == "rates":
                        sc = max(U.get(it) or 0.0, m_)         # A3, 1.1: the same scale for every pair
                    elif key == "ddt":
                        sc = dscale[it]
                    else:
                        sc = m_
                    c = close(x, y, sc); xv = x
                    if c == "band" and a == "T":
                        xv = high(key)[it]
                        c = "pass" if close(xv, y, sc) == "pass" else "discrepancy"
                        if c == "pass":
                            rounding[block] += 1
                    if block in kap and base and m_ > 0 and base == base:   # A3, 1.3: recorded, not thresholded
                        kk = kap[block][pair]; k_ = float(base) / m_
                        kk["max_kappa"] = k_ if kk["max_kappa"] is None else max(kk["max_kappa"], k_)
                        if c == "pass" and abs(float(xv) - y) > REL * m_:
                            kk["term_scale_only"] += 1
                    slot = {"pass": "ok", "band": "band", "discrepancy": "bad", None: "skipped"}[c]
                    stat[block][pair][slot] += 1
                    if c in ("band", "discrepancy"):
                        rel = abs(x - y) / sc if sc else float("inf")
                        if rel > worst.get((block, pair), 0):
                            worst[(block, pair)] = rel
                        if len(examples) < 12:
                            examples.append(dict(block=block, pair=pair, item=it, family=fam, t=t, a=x, b=y, scale=sc))
    out["readback"], out["finite_points"], out["n_points"] = readback, finite_pts, len(pts)
    out["compartment_sizes_held"] = held
    out["stat"] = stat; out["worst_relative"] = {f"{b}|{p}": v for (b, p), v in worst.items()}; out["examples"] = examples
    out["rounding_labels"] = rounding
    out["cancellation"] = {b: {p: v for p, v in d.items() if v["max_kappa"] is not None} for b, d in kap.items()}
    out["T_r_over_U_r_max"] = tr_over_u
    out["term_scale_unavailable"] = sorted(u_missing)
    out["R1-R2"] = {b: _subverdict(stat[b]["R1~R2"]) for b in stat}
    out["comparisons_formed"] = {b: {p: v["ok"] + v["band"] + v["bad"] for p, v in d.items() if v["ok"] + v["band"] + v["bad"]} for b, d in stat.items()}
    out["readback_failed"] = {k: v["mismatch"] for k, v in readback.items()}
    out["blocks"]["L1-A"] = "PASS" if (len(refs) == 2 and all(v["mismatch"] == 0 and v["ok"] == len(pts) for v in readback.values())) else "PARTIAL"
    for block in ("L1-B", "L1-C", "L1-D"):
        s_ = stat[block]
        if block == "L1-B" and not info["rules"]:
            out["blocks"][block] = "NOT APPLICABLE"; continue
        t_bad = s_["T~R1"]["bad"] + s_["T~R1"]["band"], s_["T~R2"]["bad"] + s_["T~R2"]["band"]
        rr_bad = s_["R1~R2"]["bad"] + s_["R1~R2"]["band"]
        covered = len(refs) == 2 and all(finite_pts[k] >= MINPTS for k in refs) and s_["T~R1"]["ok"] + t_bad[0] > 0 and s_["T~R2"]["ok"] + t_bad[1] > 0 \
            and s_["T~R1"]["skipped"] == 0 and s_["T~R2"]["skipped"] == 0 and readback.get("R1", {}).get("mismatch", 1) == 0 \
            and readback.get("R2", {}).get("mismatch", 1) == 0
        if t_bad[0] and t_bad[1] and not rr_bad:
            v = "FAIL"
        elif t_bad[0] or t_bad[1] or rr_bad:
            v = "UNRESOLVED"
        elif not covered:
            v = "PARTIAL"
        else:
            v = "PASS"
        out["blocks"][block] = v
    if expected:
        out["hand_disagreements"] = {b: {p: stat[b][p]["bad"] + stat[b][p]["band"] for p in ("T~H", "R1~H", "R2~H")} for b in stat}
    out["dropped_initial_expressions_R2"] = refs["R2"].dropped_initial_expressions if "R2" in refs else None
    return out
