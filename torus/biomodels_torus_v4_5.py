#!/usr/bin/env python3
"""
biomodels_torus_v4_5.py (v4.5) — scaling-torus symmetries and symmetry-breaking measurement selection on curated SBML models.

v4.5 implements corrective amendment CA-1 v1.0 (11 December 2026). Every v4.4 field keeps its v4.4 meaning. Added:
  - a stoichiometry guard, the worker's first action on a file: exact net coefficients (attribute decimals of the
    raw XML, summed as fractions) against the float sums of the v4.4 path, for every (reaction, species) pair; the
    parent stores the result in torus_guard.jsonl before it lets the worker go on, and merges it into the final
    record whatever the status (guard_status: completed / incomplete / not_completed);
  - a 60 s preflight limit from launch to acknowledgement; the 240 s limit charges elapsed time from launch minus
    the interval from the start of the comparison to the acknowledgement (time.monotonic_ns);
  - steady regime: the set B of stoichiometrically blocked reactions, from the exact matrix, and the
    concentration-plus-flux quantities on the pool without B, in new fields with the suffix _excl_blocked.
Known incompleteness (CA-1, section 2, item 5): B does not contain every flux that vanishes at every steady state.

Per model:
  1. Parse (libsbml AST -> sympy, no string parsing): species, reactions, kinetic laws, global/local parameters,
     compartments, assignment rules (substituted), function definitions (expanded). Skipped with a reason:
     events, rate/algebraic rules, assignment rules on dynamic species, variable compartments, conversion
     factors, variable stoichiometry, piecewise/relational/delay math.
  2. Homogeneity (dimensional analysis): every sum must be weight-homogeneous, arguments of transcendental
     functions must have weight 0, numeric exponents multiply weights. Exponent parameters (Hill coefficients)
     are fixed at their model values; (v4.4) a species that a reaction changes may not appear in an
     exponent. This yields, for each reaction r, its weight c_r as a linear form in the
     symbol weights, plus linear homogeneity constraints. Sufficient for v_r(lambda^w .) = lambda^{c_r} v_r(.).
  3. Scaling-torus Lie algebra g (abelian), compartment volumes and time units KNOWN (weight 0):
       dynamic : w(x_i) = c_r          for every reaction r with net stoichiometry N_ir != 0
       steady  : s_i    = c_r          (s_i free: each steady-state equation may rescale)
     Unknowns: weights of every parameter, boundary species and dynamic species appearing in the model.
  4. Measurement matroid (Theorem A): absolute concentration of species i -> functional w(x_i); measured
     flux of reaction r -> functional c_r; relative intensity -> no functional (Corollary A').
  5. Two independent checks of g:
       (a) numeric Lie algebra: the infinitesimal symmetry condition sum_j w_j x_j d f_i/d x_j = s_i f_i is
           imposed at random points (exact symbolic derivatives, numeric evaluation of the model ODE right-hand
           side f); its numeric null space H must equal g (dimension and subspace);
       (b) dynamic mode, model's own parameter values: simulate the model and the lambda^w-transformed model
           (random w in g, lambda = e^0.3) and require x_i(t; transformed) = lambda^{w_i} x_i(t). Negative
           control: a random direction outside g must violate the identity.
     Plus a parse check: each kinetic law at the model's values, ours vs libsbml's own evaluator.

Usage
  python3 biomodels_torus.py --download --ids 1-100 --cache biomodels_cache --out torus_out
  python3 biomodels_torus.py --sbml a.xml b.xml --out torus_out [--jobs 2] [--resume]
  (--source ebi | mirror | both; mirror = github.com/sys-bio/temp-biomodels 'final' curated SBML)
"""
import argparse, hashlib, itertools, json, math, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
import numpy as np
import sympy as sp

try:
    import libsbml
except ImportError:
    sys.exit("pip install python-libsbml")

TIME = sp.Symbol("time_t", positive=True)
EBI = "https://www.ebi.ac.uk/biomodels"
MIRROR = "https://raw.githubusercontent.com/sys-bio/temp-biomodels/main/final"
RANK_TOL = 1e-8
BIG_EXPR = 1000           # rate laws with more operations use complex-step derivatives in the numeric check
PASS_TRAJ = 1e-5          # trajectory identity: max relative error
CONTROL_MIN = 1e-3        # negative control must exceed this
VERSION = "4.5"
PREFLIGHT_S = 60          # v4.5 (CA-1, item 1b): launch to acknowledgement
TEST_HOOK = os.environ.get("TORUS_TEST_HOOK", "")   # tests only: hang_before_guard | stop_after_ack | withhold_ack


class Unsupported(Exception):
    pass


# ---------------------------------------------------------------- download
def _get(url, timeout=60):
    return urllib.request.urlopen(url, timeout=timeout).read()


def _svd(A, compute_uv=True):
    """v4.3: numpy's gesdd can fail to converge (seen with macOS Accelerate); fall back to LAPACK gesvd."""
    try:
        return np.linalg.svd(A, compute_uv=compute_uv)
    except np.linalg.LinAlgError:
        import scipy.linalg as sl
        return sl.svd(A, compute_uv=compute_uv, lapack_driver="gesvd")


def download(ids, cache, source="both"):
    cache.mkdir(parents=True, exist_ok=True)
    prov_f = cache / "provenance.json"
    prov = json.loads(prov_f.read_text()) if prov_f.exists() else {}
    paths = []
    for mid in ids:
        f = cache / f"{mid}.xml"
        if f.exists() and f.stat().st_size > 500:
            paths.append(f); continue
        urls = []
        if source in ("ebi", "both"):
            urls.append(f"{EBI}/model/download/{mid}?filename={mid}_url.xml")
        if source in ("mirror", "both"):
            urls.append(f"{MIRROR}/{mid}/{mid}_url.xml")
        got = None
        for u in urls:
            try:
                body = _get(u)
                if b"<sbml" in body[:3000]:
                    got = (u, body); break
            except Exception:
                continue
        if got is None and source in ("ebi", "both"):         # v4.3: non-standard EBI file name: ask the files API
            try:
                meta = json.loads(_get(f"{EBI}/model/files/{mid}?format=json", timeout=30))
                for item in meta.get("main", []):
                    name = item.get("name", "")
                    if name.lower().endswith(".xml"):
                        u = f"{EBI}/model/download/{mid}?filename={urllib.parse.quote(name)}"; body = _get(u)
                        if b"<sbml" in body[:3000]:
                            got = (u, body); break
            except Exception:
                pass
        if got is None and source in ("mirror", "both"):     # non-standard file name: read the COMBINE manifest
            try:
                man = _get(f"{MIRROR}/{mid}/manifest.xml").decode("utf-8", "replace")
                ents = re.findall(r'location="(?:\./)?([^"]+)"\s+format="([^"]+)"(?:\s+master="(\w+)")?', man)
                ents.sort(key=lambda e: e[2] != "true")          # master file first
                for loc, fmt, _master in ents:
                    if "sbml" in fmt.lower():
                        u = f"{MIRROR}/{mid}/{loc}"; body = _get(u)
                        if b"<sbml" in body[:3000]:
                            got = (u, body); break
            except Exception:
                pass
        if got is None:
            print(f"  [download] {mid}: no SBML retrieved", flush=True); continue
        f.write_bytes(got[1]); paths.append(f)
        prov[mid] = dict(url=got[0], sha256=hashlib.sha256(got[1]).hexdigest(), bytes=len(got[1]))
        time.sleep(0.2)
    prov_f.write_text(json.dumps(prov, indent=1))
    return paths


# ---------------------------------------------------------------- libsbml AST -> sympy
def _unary():
    m = {}
    for name, fn in (("EXP", sp.exp), ("LN", sp.log), ("ABS", sp.Abs), ("SIN", sp.sin), ("COS", sp.cos),
                     ("TAN", sp.tan), ("SINH", sp.sinh), ("COSH", sp.cosh), ("TANH", sp.tanh), ("ARCSIN", sp.asin),
                     ("ARCCOS", sp.acos), ("ARCTAN", sp.atan), ("ARCSINH", sp.asinh), ("ARCCOSH", sp.acosh),
                     ("ARCTANH", sp.atanh), ("SEC", sp.sec), ("CSC", sp.csc), ("COT", sp.cot)):
        m[getattr(libsbml, f"AST_FUNCTION_{name}")] = fn
    return m


UNARY = _unary()


def ast2sym(node, resolve, fdefs, depth=0):
    if depth > 200:
        raise Unsupported("expression too deep")
    T = node.getType()
    if T == libsbml.AST_INTEGER:
        return sp.Integer(node.getInteger())
    if T in (libsbml.AST_REAL, libsbml.AST_REAL_E):
        v = node.getReal()
        if not math.isfinite(v):
            raise Unsupported("non-finite constant")
        return sp.Integer(int(v)) if float(v).is_integer() and abs(v) < 1e15 else sp.Float(v)
    if T == libsbml.AST_RATIONAL:
        return sp.Rational(node.getNumerator(), node.getDenominator())
    if T == libsbml.AST_NAME:
        return resolve(node.getName())
    if T == libsbml.AST_NAME_TIME:
        return TIME
    if T == libsbml.AST_NAME_AVOGADRO:
        return sp.Float(6.02214179e23)
    if T == libsbml.AST_CONSTANT_E:
        return sp.E
    if T == libsbml.AST_CONSTANT_PI:
        return sp.pi
    if T == libsbml.AST_FUNCTION:
        name = node.getName()
        if name not in fdefs:
            raise Unsupported(f"unknown function {name}")
        fd = fdefs[name]
        args = [ast2sym(node.getChild(i), resolve, fdefs, depth + 1) for i in range(node.getNumChildren())]
        bound = {fd.getArgument(i).getName(): args[i] for i in range(fd.getNumArguments())}
        return ast2sym(fd.getBody(), lambda n: bound[n] if n in bound else resolve(n), fdefs, depth + 1)
    known = {libsbml.AST_PLUS, libsbml.AST_MINUS, libsbml.AST_TIMES, libsbml.AST_DIVIDE, libsbml.AST_POWER,
             libsbml.AST_FUNCTION_POWER, libsbml.AST_FUNCTION_LOG, libsbml.AST_FUNCTION_ROOT,
             libsbml.AST_FUNCTION_MAX, libsbml.AST_FUNCTION_MIN} | set(UNARY)
    if T not in known:
        raise Unsupported(f"MathML construct {libsbml.ASTNode.getName(node) or T}")
    c = [ast2sym(node.getChild(i), resolve, fdefs, depth + 1) for i in range(node.getNumChildren())]
    if T == libsbml.AST_PLUS:
        return sp.Add(*c)
    if T == libsbml.AST_MINUS:
        return -c[0] if len(c) == 1 else c[0] - c[1]
    if T == libsbml.AST_TIMES:
        return sp.Mul(*c)
    if T == libsbml.AST_DIVIDE:
        return c[0] / c[1]
    if T in (libsbml.AST_POWER, libsbml.AST_FUNCTION_POWER):
        return c[0] ** c[1]
    if T == libsbml.AST_FUNCTION_LOG:
        return sp.log(c[1], c[0]) if len(c) == 2 else sp.log(c[0], 10)
    if T == libsbml.AST_FUNCTION_ROOT:
        return c[1] ** (1 / c[0]) if len(c) == 2 else sp.sqrt(c[0])
    if T == libsbml.AST_FUNCTION_MAX:
        return sp.Max(*c)
    if T == libsbml.AST_FUNCTION_MIN:
        return sp.Min(*c)
    return UNARY[T](c[0])


# ---------------------------------------------------------------- SBML -> symbolic model
def load(path):
    doc = libsbml.readSBMLFromFile(str(path))
    if doc.getModel() is None or doc.getNumErrors(libsbml.LIBSBML_SEV_FATAL):
        raise Unsupported("unreadable SBML")
    for conv in ("expandFunctionDefinitions", "expandInitialAssignments"):
        props = libsbml.ConversionProperties(); props.addOption(conv, True); doc.convert(props)
    m = doc.getModel()
    if m.getNumEvents():
        raise Unsupported("events")
    if any(r.isRate() or r.isAlgebraic() for r in m.getListOfRules()):
        raise Unsupported("rate/algebraic rules")
    species = {s.getId(): s for s in m.getListOfSpecies()}
    comps = {c.getId(): c for c in m.getListOfCompartments()}
    params = {p.getId(): p for p in m.getListOfParameters()}
    fdefs = {f.getId(): f for f in m.getListOfFunctionDefinitions()}
    rids = {r.getId() for r in m.getListOfReactions()}
    srids = {sr.getId() for r in m.getListOfReactions() for sr in list(r.getListOfReactants()) + list(r.getListOfProducts())
             if sr.isSetId()}
    if (m.getLevel() >= 3 and m.isSetConversionFactor()) or any(
            m.getLevel() >= 3 and s.isSetConversionFactor() for s in species.values()):
        raise Unsupported("conversion factors")
    assign = {r.getVariable(): r.getMath() for r in m.getListOfRules() if r.isAssignment()}
    if any(v in species and not species[v].getBoundaryCondition() for v in assign):
        raise Unsupported("assignment rule on a dynamic species")
    if any(v in srids for v in assign):
        raise Unsupported("variable stoichiometry")
    if any(v in comps for v in assign) or any(not c.getConstant() for c in comps.values()):
        raise Unsupported("variable compartment")

    sym = {}
    def S(name):
        if name not in sym:
            sym[name] = sp.Symbol(f"v{len(sym)}", positive=True)
        return sym[name]

    values = {}
    for cid, c in comps.items():
        values[cid] = c.getSize() if c.isSetSize() and math.isfinite(c.getSize()) else 1.0
    for sid, s in species.items():
        V = values.get(s.getCompartment(), 1.0) or 1.0
        hosu = s.getHasOnlySubstanceUnits()
        if s.isSetInitialConcentration():
            v = s.getInitialConcentration() * (V if hosu else 1.0)
        elif s.isSetInitialAmount():
            v = s.getInitialAmount() / (1.0 if hosu else V)
        else:
            v = float("nan")
        values[sid] = v
    for pid, p in params.items():
        values[pid] = p.getValue() if p.isSetValue() else float("nan")

    cache = {}
    def resolve_global(name, stack=()):
        if name in assign:
            if name in stack:
                raise Unsupported("cyclic assignment rules")
            if name not in cache:
                cache[name] = ast2sym(assign[name], lambda n: resolve_global(n, stack + (name,)), fdefs)
            return cache[name]
        if name in rids:
            raise Unsupported("reaction id used in math")
        if name in srids:
            raise Unsupported("species-reference id used in math")
        return S(name)

    rxns = []
    for r in m.getListOfReactions():
        kl = r.getKineticLaw()
        if kl is None or not kl.isSetMath():
            raise Unsupported("reaction without kinetic law")
        local = {}
        lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
              [kl.getParameter(i) for i in range(kl.getNumParameters())]
        for lp in lps:
            key = f"{r.getId()}::{lp.getId()}"; local[lp.getId()] = key
            values[key] = lp.getValue() if lp.isSetValue() else float("nan")
        expr = ast2sym(kl.getMath(), lambda n: S(local[n]) if n in local else resolve_global(n), fdefs)
        stoich = {}
        for sign, lst in ((-1, r.getListOfReactants()), (1, r.getListOfProducts())):
            for sr in lst:
                if m.getLevel() < 3 and sr.isSetStoichiometryMath():
                    raise Unsupported("variable stoichiometry")
                st = sr.getStoichiometry()
                if not math.isfinite(st):
                    raise Unsupported("unset stoichiometry")
                stoich[sr.getSpecies()] = stoich.get(sr.getSpecies(), 0.0) + sign * st
        rxns.append(dict(id=r.getId(), expr=expr, stoich=stoich, math=kl.getMath(), local=local))
    used = set().union(*[r['expr'].free_symbols for r in rxns]) if rxns else set()
    names = {v: k for k, v in sym.items()}
    dyn = [s for s in species if not species[s].getBoundaryCondition() and not species[s].getConstant()
           and ((s in sym and sym[s] in used) or any(abs(r['stoich'].get(s, 0)) > 0 for r in rxns))]
    for s in dyn:
        S(s)
    names = {v: k for k, v in sym.items()}
    kinds = {k: ("species" if k in dyn else "boundary" if k in species else "compartment" if k in comps else
                 "local" if "::" in k else "parameter") for k in sym}
    return dict(name=m.getName() or m.getId(), level=m.getLevel(), species=species, dyn=dyn, comps=comps,
                rxns=rxns, sym=sym, names=names, kinds=kinds, values=values, doc=doc, model=m)


def fix_exponents(md):
    """(v4.1) Drop inactive reactions, i.e. those that change no non-boundary, non-constant species: they do not enter
    the ODE. Then substitute model values for exponent parameters (Hill coefficients are dimensionless numbers).
    (v4.4) A species that an active reaction changes is a state, not a constant: if one appears in an exponent the
    model is not supported (v4.3 froze it at its initial value in every rate law)."""
    d0 = {sid for sid, sp_ in md['species'].items() if not sp_.getBoundaryCondition() and not sp_.getConstant()}
    active = [r for r in md['rxns'] if any(abs(r['stoich'].get(sid, 0)) > 0 for sid in d0)]
    md['n_inactive_reactions'] = len(md['rxns']) - len(active)
    md['rxns'] = active
    if not active:
        raise Unsupported("no active reactions")
    used_now = set().union(*[r['expr'].free_symbols for r in active])
    md['dyn'] = [sid for sid in md['dyn'] if md['sym'][sid] in used_now or any(abs(r['stoich'].get(sid, 0)) > 0 for r in active)]
    if not md['dyn']:
        raise Unsupported("no dynamic species")
    ex = set()
    for r in md['rxns']:
        for p in r['expr'].atoms(sp.Pow):
            if not p.base.is_number:
                ex |= {s for s in p.exp.free_symbols if s != TIME}
    changing = {md['sym'][sid] for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in md['rxns'])}
    if ex & changing:
        raise Unsupported("dynamic species in an exponent")
    subs = {}
    for s in ex:
        nm = md['names'].get(s)
        v = md['values'].get(nm, float("nan")) if nm else float("nan")
        if not math.isfinite(v):
            raise Unsupported("symbolic exponent without value")
        subs[s] = sp.nsimplify(v, rational=True) if abs(v) < 1e6 else sp.Float(v)
    if subs:
        for r in md['rxns']:
            r['expr'] = r['expr'].xreplace(subs)
    md['fixed_exponent_params'] = sorted(md['names'][s] for s in subs)
    md['used'] = set().union(*[r['expr'].free_symbols for r in md['rxns']]) - {TIME} if md['rxns'] else set()


# ---------------------------------------------------------------- homogeneity (dimensional analysis)
def weight(expr, W, cons):
    """Weight of expr as a linear form in the symbol weights; appends homogeneity constraints (each == 0)."""
    if expr.is_number:
        return sp.Integer(0)
    if expr.is_Symbol:
        return W[expr]
    if expr.is_Add or isinstance(expr, (sp.Max, sp.Min)):
        ws = [weight(t, W, cons) for t in expr.args]
        cons.extend(sp.expand(w - ws[0]) for w in ws[1:])
        return ws[0]
    if expr.is_Mul:
        return sp.Add(*[weight(f, W, cons) for f in expr.args])
    if expr.is_Pow:
        b, e = expr.args
        if e.is_number:
            return sp.nsimplify(e, rational=True) * weight(b, W, cons) if e.is_Float else e * weight(b, W, cons)
        if b.is_number:                       # a ** f(x): exponent must be dimensionless
            cons.append(weight(e, W, cons)); return sp.Integer(0)
        raise Unsupported("symbolic exponent")
    if isinstance(expr, sp.Abs):
        return weight(expr.args[0], W, cons)
    if isinstance(expr, sp.Function):         # exp, log, trig, hyperbolic ...: dimensionless arguments
        for a in expr.args:
            cons.append(weight(a, W, cons))
        return sp.Integer(0)
    raise Unsupported(f"construct {type(expr).__name__}")


def nullspace(A, tol=RANK_TOL):
    if A.shape[0] == 0:
        return np.eye(A.shape[1]), dict(gap=None)
    if A.shape[0] > A.shape[1]:              # v3.3: reduce tall matrices by QR (same singular values, no m x m U)
        A = np.linalg.qr(A, mode="r")
    U, s, Vt = _svd(A)
    smax = float(s.max()) if s.size else 0.0
    if smax == 0.0:
        return np.eye(A.shape[1]), dict(smallest_kept=None, largest_dropped=0.0)
    r = int((s > tol * max(1.0, smax)).sum())     # v4.2: same absolute floor as nrank (tiny rows are not constraints)
    kept = float(s[r - 1] / smax) if r else None
    dropped = float(s[r] / smax) if r < s.size else 0.0
    return Vt[r:].T, dict(smallest_kept=kept, largest_dropped=dropped)


def algebra(md, mode):
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk_syms = [s for s in used if md['kinds'][md['names'][s]] != "compartment"]
    unk_syms += [x for x in states if x not in unk_syms]
    wv = {s: sp.Symbol(f"w_{s}") for s in unk_syms}
    W = dict(wv); W[TIME] = sp.Integer(0)
    for s in used:
        if s not in W:
            W[s] = sp.Integer(0)              # compartments: known volumes
    cons, rw = [], []
    for r in md['rxns']:
        rw.append(sp.expand(weight(r['expr'], W, cons)))
    touched = [sid for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in md['rxns'])]
    svars = {sid: sp.Symbol(f"s_{i}") for i, sid in enumerate(touched)} if mode == "steady" else {}
    for r, c_r in zip(md['rxns'], rw):
        for sid, n in r['stoich'].items():
            if sid in md['dyn'] and n != 0:
                lhs = wv[md['sym'][sid]] if mode == "dynamic" else svars[sid]
                cons.append(sp.expand(lhs - c_r))
    unknowns = [wv[s] for s in unk_syms] + list(svars.values())
    idx = {u: i for i, u in enumerate(unknowns)}
    cons = [c for c in cons if c != 0]
    A = np.zeros((len(cons), len(unknowns)))
    for k, c in enumerate(cons):
        for term, coef in c.as_coefficients_dict().items():
            if term in idx:
                A[k, idx[term]] += float(coef)
            elif term != 1 or float(coef) != 0:
                raise Unsupported("non-linear weight constraint")
    G, info = nullspace(A)
    return dict(G=G, unknowns=unknowns, unk_syms=unk_syms, idx=idx, wv=wv, rw=rw, svars=svars, touched=touched,
                n_constraints=len(cons), gap=info)


def linrow(expr, alg):
    r = np.zeros(len(alg['unknowns']))
    for term, coef in sp.expand(expr).as_coefficients_dict().items():
        if term in alg['idx']:
            r[alg['idx'][term]] += float(coef)
    return r


def nrank(M, tol=RANK_TOL):
    if M.size == 0:
        return 0
    s = _svd(M, compute_uv=False)
    return int((s > tol * max(1.0, s.max())).sum())


def candidates(md, alg):
    G = alg['G']
    conc = {f"[{sid}]": linrow(alg['wv'][md['sym'][sid]], alg) @ G for sid in md['dyn']}
    flux = {f"v({r['id']})": linrow(c, alg) @ G for r, c in zip(md['rxns'], alg['rw'])}
    return conc, flux


def param_rows(md, alg):
    return [alg['idx'][alg['wv'][s]] for s in alg['unk_syms']
            if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]


def residual_param_dim(G, rows, prow):
    if G.shape[1] == 0:
        return 0
    if rows:
        N, _ = nullspace(np.vstack(rows))
        Gs = G @ N
    else:
        Gs = G
    return nrank(Gs[prow, :]) if Gs.shape[1] and prow else 0


def greedy_rank(cands, B):
    chosen, rows = [], []
    for _ in range(B):
        cur = nrank(np.vstack(rows)) if rows else 0
        nxt = next((k for k, v in cands.items() if k not in chosen and nrank(np.vstack(rows + [v])) > cur), None)
        if nxt is None:
            break
        chosen.append(nxt); rows.append(cands[nxt])
    return chosen, (nrank(np.vstack(rows)) if rows else 0)


def param_selection(G, cands, prow, floor, budget):
    """Parameter-only objective (Proposition B). Myopic greedy (largest drop; rank-gain fallback when no single
    measurement lowers the parameter symmetry) vs brute-force minimum size reaching the floor."""
    chosen, rows, stalled = [], [], False
    cur = residual_param_dim(G, [], prow)
    while cur > floor and len(chosen) < len(cands):
        best, bestd = None, cur
        for k, v in cands.items():
            if k not in chosen:
                d = residual_param_dim(G, rows + [v], prow)
                if d < bestd:
                    best, bestd = k, d
        if best is None:
            stalled = True
            base_r = nrank(np.vstack(rows)) if rows else 0
            best = next((k for k, v in cands.items() if k not in chosen and nrank(np.vstack(rows + [v])) > base_r), None)
            if best is None:
                break
            bestd = residual_param_dim(G, rows + [cands[best]], prow)
        chosen.append(best); rows.append(cands[best]); cur = bestd
    gsize = len(chosen)
    keys, evals, min_size, min_set = list(cands), 0, None, None
    for B in range(0, gsize + 1):
        n = math.comb(len(keys), B)
        if evals + n > budget:
            break
        hit = None
        for Sset in itertools.combinations(keys, B):
            evals += 1
            if residual_param_dim(G, [cands[k] for k in Sset], prow) <= floor:
                hit = Sset; break
        if hit is not None:
            min_size, min_set = B, list(hit); break
    return dict(greedy_size=gsize, greedy_set=chosen, greedy_stalled=stalled, min_size=min_size, min_set=min_set)


# ---------------------------------------------------------------- independent checks
def ode_matrix(md, rows_species, unit_volumes=False):
    A = np.zeros((len(rows_species), len(md['rxns'])))
    for j, r in enumerate(md['rxns']):
        for i, sid in enumerate(rows_species):
            n = r['stoich'].get(sid, 0.0)
            if n:
                sp_ = md['species'][sid]
                V = 1.0 if (unit_volumes or sp_.getHasOnlySubstanceUnits()) else md['values'][sp_.getCompartment()]
                A[i, j] = n / V
    return A


def numeric_algebra(md, alg, mode, rng):
    """Independent numeric Lie algebra. The infinitesimal scaling condition sum_j w_j x_j df_i/dx_j = s_i f_i (exact
    symbolic derivatives of the model ODE right-hand side f, evaluated numerically) is imposed at random points from
    three families (v3): unit scale e^U(-1,1), model scale (model value x e^U(-1,1)) and wide scale e^U(-3,3).
    Exact symmetries satisfy it at every point; directions that are only near-null at one scale are removed by the
    others. Every basis vector of g and every numeric direction outside g is then tested by a finite transformation
    (lambda = e^0.3) at 5 points per family."""
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    args = [TIME] + used
    flat, where, big = [], [], []
    for j, r in enumerate(md['rxns']):
        flat.append(r['expr']); where.append((j, None))
        syms_j = [s for s in r['expr'].free_symbols if s in alg['wv']]
        if sp.count_ops(r['expr']) <= BIG_EXPR:
            for s in syms_j:
                flat.append(s * sp.diff(r['expr'], s)); where.append((j, s))
        else:                                 # v4.1: 5-point log-space differences for very large rate laws (Abs-safe)
            big.append((j, sp.lambdify(args, r['expr'], modules="numpy", cse=True), [args.index(s) for s in syms_j], syms_j))
    F = sp.lambdify(args, flat, modules="numpy", cse=True)
    R = sp.lambdify(args, [r['expr'] for r in md['rxns']], modules="numpy", cse=True)
    touched = alg['touched']
    Amat = ode_matrix(md, touched, unit_volumes=True)
    ncol = len(alg['unknowns'])
    npts = min(400, int(math.ceil(3 * ncol / max(1, len(touched)))) + 10)
    npts = max(1, min(npts, 20000 // max(1, 3 * len(touched))))     # v3.3: cap stacked rows at about 20,000
    families = [(np.ones(len(args)), 1.0), (model_scale(md, used), 1.0), (np.ones(len(args)), 3.0)]

    def draw(center, spread):
        for _try in range(20):
            vals = center * np.exp(rng.uniform(-spread, spread, size=len(args)))
            with np.errstate(all="ignore"):
                out = np.array(F(*vals), dtype=float)
                extra = []
                for j, fj, idxs, syms_j in big:
                    for k, s in zip(idxs, syms_j):
                        fv = []
                        for m_ in (2, 1, -1, -2):               # 5-point stencil in log space, h = 1e-3
                            z = vals.copy(); z[k] *= math.exp(m_ * 1e-3); fv.append(float(fj(*z)))
                        extra.append((j, s, (-fv[0] + 8 * fv[1] - 8 * fv[2] + fv[3]) / (12e-3)))
            if np.all(np.isfinite(out)) and all(math.isfinite(e[2]) for e in extra):
                return vals, (out, extra)
        return None, None

    rows = []
    for center, spread in families:
        for _ in range(npts):
            vals, out = draw(center, spread)
            if vals is None:
                break
            out, extra = out
            v = np.zeros(len(md['rxns'])); E = np.zeros((len(md['rxns']), ncol))
            for val, (j, s) in zip(out, where):
                if s is None:
                    v[j] = val
                else:
                    E[j, alg['idx'][alg['wv'][s]]] += val
            for j, s, val in extra:
                E[j, alg['idx'][alg['wv'][s]]] += val
            f = Amat @ v; Ef = Amat @ E
            for i, sid in enumerate(touched):
                row = Ef[i].copy()
                col = alg['idx'][alg['wv'][md['sym'][sid]]] if mode == "dynamic" else alg['idx'][alg['svars'][sid]]
                row[col] -= f[i]
                nr = np.linalg.norm(row)
                if nr > 0:
                    rows.append(row / nr)
    if not rows and ncol:
        return dict(status="evaluation failed")
    A = np.vstack(rows) if rows else np.zeros((0, ncol))
    H, info = nullspace(A, tol=1e-7)
    G = alg['G']
    lam = math.exp(0.3)
    test_pts = []
    for center, spread in families:
        for _ in range(5):
            vals, _o = draw(center, spread)
            if vals is not None:
                test_pts.append(vals)

    def finite_residual(u):
        wa = np.array([0.0] + [u[alg['idx'][alg['wv'][x]]] if x in alg['wv'] else 0.0 for x in used])
        si = np.array([u[alg['idx'][alg['wv'][md['sym'][sid]]]] if mode == "dynamic" else u[alg['idx'][alg['svars'][sid]]]
                       for sid in touched])
        worst = 0.0
        for vals in test_pts:
            with np.errstate(all="ignore"):
                v0 = np.array(R(*vals), dtype=float); v1 = np.array(R(*(vals * lam ** wa)), dtype=float)
            mag = np.abs(Amat) @ np.abs(v0) + 1e-300
            res = np.abs(Amat @ v1 - lam ** si * (Amat @ v0)) / mag
            worst = max(worst, float(np.nanmax(res)) if res.size else 0.0)
        return worst

    g_res = max((finite_residual(G[:, k] / max(np.abs(G[:, k]).max(), 1e-12)) for k in range(G.shape[1])), default=0.0)
    g_in_H = nrank(np.hstack([H, G]), 1e-6) == H.shape[1] if G.shape[1] else True
    match = H.shape[1] == G.shape[1] and g_in_H
    extra_exact = extra_not = 0
    if not match:
        P = np.eye(G.shape[0]) - (G @ np.linalg.pinv(G) if G.shape[1] else 0)
        u_, sv, _ = _svd(P @ H)
        for k in range(int((sv > 1e-6).sum())):
            u = u_[:, k] / max(np.abs(u_[:, k]).max(), 1e-12)
            if finite_residual(u) < 1e-8:
                extra_exact += 1
            else:
                extra_not += 1
    return dict(status="ok", numeric_dim=int(H.shape[1]), symbolic_dim=int(G.shape[1]), subspace_match=bool(match),
                g_subset_of_numeric=bool(g_in_H), g_finite_max_residual=g_res, g_finite_ok=bool(g_res < 1e-8),
                extra_exact=extra_exact, extra_not_symmetry=extra_not, points=npts, gap=info)


def model_scale(md, used):
    c = [1.0]
    for s in used:
        v = md['values'].get(md['names'][s], float("nan"))
        c.append(abs(v) if (math.isfinite(v) and v != 0) else 1.0)
    return np.array(c)


def parse_check(md, rng, npts=3):
    """v2 (A3): each kinetic law's libsbml AST, with assignment rules inlined and every name replaced by a number,
    evaluated by libsbml's own evaluator at random model-scaled points, vs our sympy expression at the same point.
    Self-contained: libsbml's model-value mapping (which reads hasOnlySubstanceUnits species as 0) is not used."""
    m = md['model']
    rules = {r.getVariable(): r.getMath() for r in m.getListOfRules() if r.isAssignment()}
    fixed = set(md['fixed_exponent_params'])
    worst, n = 0.0, 0
    for _ in range(npts):
        point = {}
        for name, v in md['values'].items():
            base = abs(v) if (isinstance(v, float) and math.isfinite(v) and v != 0) else 1.0
            point[name] = md['values'][name] if name in fixed else base * math.exp(rng.uniform(-1, 1))
        for r in md['rxns']:
            ast = r['math'].deepCopy()
            for lid, key in r['local'].items():          # v4.1: locals first, so rules keep global scope
                node = libsbml.ASTNode(libsbml.AST_REAL); node.setValue(float(point[key])); ast.replaceArgument(lid, node)
            for _depth in range(50):
                names = set()
                stack = [ast]
                while stack:
                    nd = stack.pop()
                    if nd.getType() == libsbml.AST_NAME:
                        names.add(nd.getName())
                    stack.extend(nd.getChild(i) for i in range(nd.getNumChildren()))
                inl = [x for x in names if x in rules]
                if not inl:
                    break
                for x in inl:
                    ast.replaceArgument(x, rules[x])
            for x in names:
                key = x
                if key in point:
                    node = libsbml.ASTNode(libsbml.AST_REAL); node.setValue(float(point[key])); ast.replaceArgument(x, node)
            try:
                ref = libsbml.SBMLTransforms.evaluateASTNode(ast, m)
            except Exception:
                continue
            subs = {sy: point.get(md['names'][sy], float("nan")) for sy in r['expr'].free_symbols if sy != TIME}
            subs[TIME] = 0.0
            if not all(math.isfinite(x) for x in subs.values()) or not math.isfinite(ref):
                continue
            try:                              # v3.1: double-precision evaluation (sympy evalf can stall)
                with np.errstate(all="ignore"):
                    ours = float(sp.lambdify(list(subs), r['expr'], modules="numpy")(*subs.values()))
            except Exception:
                continue
            if not math.isfinite(ours):
                continue
            n += 1
            worst = max(worst, abs(ours - ref) / max(abs(ref), abs(ours), 1e-300))
    return dict(status="ok" if n else "not comparable", compared=n, max_rel_err=worst)


def trajectory_check(md, alg, rng, T=10.0):
    from scipy.integrate import solve_ivp
    G = alg['G']
    if G.shape[1] == 0:
        return dict(status="no symmetry")
    dyn = md['dyn']; vals = md['values']
    pars = [s for s in sorted(md['used'], key=lambda s: int(str(s)[1:])) if md['names'][s] not in dyn]
    if any(not math.isfinite(vals.get(md['names'][s], float("nan"))) for s in pars) or \
            any(not math.isfinite(vals.get(s, float("nan"))) for s in dyn):
        return dict(status="missing values")
    xs = [md['sym'][s] for s in dyn]
    F = sp.lambdify([TIME] + xs + pars, [r['expr'] for r in md['rxns']], modules="numpy")
    Amat = ode_matrix(md, dyn)
    x0 = np.array([vals[s] for s in dyn], float); p0 = np.array([vals[md['names'][s]] for s in pars], float)
    tt = np.linspace(0, T, 41)

    atol0 = 1e-12 * max(1e-12, float(np.abs(x0).max()) if x0.size else 1.0)
    lam = math.exp(0.3)

    def sim(x, p, wx=None):
        def f(t, y):
            return Amat @ np.asarray(F(t, *y, *p), dtype=float)
        atol = atol0 * (lam ** wx if wx is not None else np.ones(len(x)))   # equivariant tolerances
        try:
            with np.errstate(all="ignore"):
                sol = solve_ivp(f, (0, T), x, t_eval=tt, method=method[0], rtol=1e-10, atol=atol)
        except Exception:
            return None
        return sol.y if sol.success and sol.y.shape[1] == len(tt) and np.all(np.isfinite(sol.y)) else None

    method = ["Radau"]                       # v2 (A2): LSODA's Adams/BDF switching is not scale-equivariant

    def wcol(w, s):
        return w[alg['idx'][alg['wv'][s]]] if s in alg['wv'] else 0.0

    def err_for(w):
        wx = np.array([wcol(w, x) for x in xs]); wp = np.array([wcol(w, p) for p in pars])
        y = sim(x0 * lam ** wx, p0 * lam ** wp, wx)
        if y is None:
            return None
        pred = base * (lam ** wx)[:, None]
        scale = (np.abs(pred) + 1e-8 * np.abs(pred).max(axis=1, keepdims=True)
                 + 100 * (atol0 * lam ** wx)[:, None] + 1e-300)        # v3 (A4): floor at 100 x solver atol
        return float(np.max(np.abs(y - pred) / scale))

    base = sim(x0, p0)
    if base is None:
        method[0] = "LSODA"; base = sim(x0, p0)
    if base is None:
        return dict(status="simulation failed")
    w = G @ rng.normal(size=G.shape[1]); w /= max(np.abs(w).max(), 1e-12)
    e = err_for(w)
    if e is None:
        return dict(status="simulation failed")
    # negative control: random direction orthogonal to g
    P = np.eye(G.shape[0]) - G @ np.linalg.pinv(G)
    wc = P @ rng.normal(size=G.shape[0]); wc /= max(np.abs(wc).max(), 1e-12)
    ec = err_for(wc)
    return dict(status="ok", max_rel_err=e, passed=bool(e < PASS_TRAJ), control_err=ec,
                control_ok=None if ec is None else bool(ec > CONTROL_MIN), integrator=method[0])


# ---------------------------------------------------------------- v4.5 (CA-1): exact stoichiometry, guard, blocked reactions
def _lname(el):
    return el.tag.rsplit("}", 1)[-1]


def exact_references(path):
    """Raw XML, no libSBML: for every reaction, its species references with the stoichiometry attribute as written.
    Also the ids that an initial assignment or a rule targets."""
    root = ET.parse(str(path)).getroot()
    try:
        level = int(root.get("level", "0"))
    except ValueError:
        level = 0
    model = next((c for c in root if _lname(c) == "model"), None)
    reactions, targeted = [], {}
    if model is None:
        return level, reactions, targeted
    for lst in model:
        if _lname(lst) == "listOfInitialAssignments":
            for ia in lst:
                if ia.get("symbol"):
                    targeted[ia.get("symbol")] = "initial assignment"
    for lst in model:
        if _lname(lst) == "listOfRules":
            for ru in lst:
                if ru.get("variable"):
                    targeted.setdefault(ru.get("variable"), "rule")
    for lst in model:
        if _lname(lst) != "listOfReactions":
            continue
        for rx in lst:
            if _lname(rx) != "reaction":
                continue
            refs = []
            for sub in rx:
                sign = {"listOfReactants": -1, "listOfProducts": 1}.get(_lname(sub))
                if sign is None:
                    continue
                for sr in sub:
                    if _lname(sr) == "speciesReference" and sr.get("species") is not None:
                        refs.append(dict(species=sr.get("species"), sign=sign, text=sr.get("stoichiometry"), id=sr.get("id"),
                                         math=any(_lname(c) == "stoichiometryMath" for c in sr)))
            reactions.append((rx.get("id"), refs))
    return level, reactions, targeted


def _exact_coefficient(ref, level, targeted):
    """The attribute decimal as an exact fraction, or (None, reason) when the attribute is not the coefficient."""
    if ref["id"] is not None and ref["id"] in targeted:
        return None, targeted[ref["id"]]
    if ref["math"]:
        return None, "stoichiometryMath"
    if ref["text"] is None:
        return (Fraction(1), None) if level < 3 else (None, "unset")
    try:
        return Fraction(ref["text"].strip()), None
    except (ValueError, ZeroDivisionError):
        return None, "not a finite decimal"


def float_references(path):
    """libSBML's values as the v4.4 path reads them (same two conversions, reactants then products)."""
    doc = libsbml.readSBMLFromFile(str(path))
    if doc.getModel() is None or doc.getNumErrors(libsbml.LIBSBML_SEV_FATAL):
        return None
    for conv in ("expandFunctionDefinitions", "expandInitialAssignments"):
        props = libsbml.ConversionProperties(); props.addOption(conv, True); doc.convert(props)
    m = doc.getModel()
    out = {}
    for r in m.getListOfReactions():
        refs = []
        for sign, lst in ((-1, r.getListOfReactants()), (1, r.getListOfProducts())):
            for sr in lst:
                st = sr.getStoichiometry()
                bad = "stoichiometryMath" if (m.getLevel() < 3 and sr.isSetStoichiometryMath()) else \
                      (None if math.isfinite(st) else "unset")
                refs.append((sr.getSpecies(), sign, st, bad))
        out[r.getId()] = refs
    return out


def stoich_guard(path):
    """CA-1 item 1b. For every reaction and every species it references: the exact net coefficient against the float
    sum of the v4.4 path. Draws no random numbers. Returns (guard record, exact net coefficients of the compared pairs)."""
    level, reactions, targeted = exact_references(path)
    flo = float_references(path)
    ezfn, fzen, unc, net, pairs = [], [], [], {}, 0
    for rid, refs in reactions:
        net[rid] = {}
        for sid in dict.fromkeys(x["species"] for x in refs):
            pairs += 1
            reason, exact = None, Fraction(0)
            for x in refs:
                if x["species"] == sid:
                    c, why = _exact_coefficient(x, level, targeted)
                    if why:
                        reason = why; break
                    exact += x["sign"] * c
            fl = None
            if flo is None:
                reason = reason or "libSBML returned no model"
            elif rid not in flo:
                reason = reason or "reaction not found by libSBML"
            else:
                fs = [f for f in flo[rid] if f[0] == sid]
                if len(fs) != sum(1 for x in refs if x["species"] == sid):
                    reason = reason or "reference lists differ"
                else:
                    acc = None
                    for _s, sign, st, bad in fs:                 # legacy order and legacy start value
                        if bad:
                            reason = reason or bad; break
                        acc = (0.0 if acc is None else acc) + sign * st
                    fl = acc
            if reason:
                unc.append(dict(reaction=rid, species=sid, reason=reason)); continue
            net[rid][sid] = exact
            if exact == 0 and fl != 0.0:
                ezfn.append(dict(reaction=rid, species=sid, exact=str(exact), float=repr(fl)))
            if exact != 0 and fl == 0.0:
                fzen.append(dict(reaction=rid, species=sid, exact=str(exact), float=repr(fl)))
    g = dict(guard_status="incomplete" if unc else "completed", exact_zero_float_nonzero=ezfn,
             float_zero_exact_nonzero=fzen, guard_uncomparable=unc, guard_pairs=pairs)
    return g, dict(net=net, ok=not unc)


def blocked_reactions(md, net):
    """CA-1 item 1. Reactions r with v_r = 0 for every v in ker N_exact. Rows: species that are neither boundary nor
    constant and have a nonzero exact net coefficient in at least one reaction. Columns: reactions with a nonzero exact
    net coefficient on at least one such species. Exact rational arithmetic (SymPy). r is blocked iff the unit vector
    e_r lies in the row space, i.e. iff r is a pivot column of the reduced row echelon form whose pivot row has no
    other entry."""
    d0 = {sid for sid, sp_ in md['species'].items() if not sp_.getBoundaryCondition() and not sp_.getConstant()}
    cols = [rid for rid, cs in net.items() if any(c != 0 and sid in d0 for sid, c in cs.items())]
    rows = [sid for sid in md['species'] if sid in d0 and any(net[rid].get(sid, 0) != 0 for rid in cols)]
    if not cols or not rows:
        return []
    M = sp.Matrix(len(rows), len(cols), lambda i, j: sp.Rational(net[cols[j]].get(rows[i], Fraction(0)).numerator,
                                                                  net[cols[j]].get(rows[i], Fraction(0)).denominator))
    R, pivots = M.rref()
    return [cols[pj] for i, pj in enumerate(pivots) if sum(1 for j in range(len(cols)) if R[i, j] != 0) == 1]


# ---------------------------------------------------------------- one model
def analyze(path, rng, budget=20000, exact=None):
    md = load(path); fix_exponents(md)
    if exact is None:                                 # direct call, outside the worker
        exact = stoich_guard(path)[1]
    exact_ok, exact_error, blocked = bool(exact and exact['ok']), None, None
    if exact_ok:
        try:
            blocked = blocked_reactions(md, exact['net'])
        except Exception as e:                        # recorded; the v4.4 fields are computed as before
            exact_ok, exact_error = False, f"{type(e).__name__}: {e}"[:200]
    out = dict(file=Path(path).name, name=md['name'], sbml_level=md['level'], n_species=len(md['dyn']),
               n_reactions=len(md['rxns']), n_parameters=sum(1 for s in md['used'] if md['kinds'][md['names'][s]] in
                                                            ("parameter", "local")),
               n_boundary=sum(1 for s in md['used'] if md['kinds'][md['names'][s]] == "boundary"),
               fixed_exponent_params=md['fixed_exponent_params'], n_inactive_reactions=md['n_inactive_reactions'],
               uses_time=any(TIME in r['expr'].free_symbols for r in md['rxns']))
    out['parse_check'] = parse_check(md, rng)
    for mode in ("dynamic", "steady"):
        alg = algebra(md, mode); G = alg['G']; prow = param_rows(md, alg)
        conc, flux = candidates(md, alg)
        both = {**conc, **flux}
        dimg = G.shape[1]; pdim = nrank(G[prow, :]) if (dimg and prow) else 0
        rank_conc = nrank(np.vstack(list(conc.values()))) if conc else 0
        rank_both = nrank(np.vstack(list(both.values()))) if both else 0
        floor_conc = residual_param_dim(G, list(conc.values()), prow)
        floor_both = residual_param_dim(G, list(both.values()), prow)
        rec = dict(dim_g=dimg, param_acting_dim=pdim, n_constraints=alg['n_constraints'], gap=alg['gap'],
                   rank_abs_conc=rank_conc, rank_conc_and_flux=rank_both,
                   param_dim_after_all_abs_conc=floor_conc, param_dim_after_all_conc_and_flux=floor_both)
        abs_panel, _ = greedy_rank(conc, rank_conc)
        rec['abs_panel_theoremA'] = abs_panel
        checks = []
        for B in range(1, min(rank_conc, 4) + 1):
            if math.comb(len(conc), B) > budget:
                break
            _, gr = greedy_rank(conc, B)
            checks.append(gr == max(nrank(np.vstack([conc[c] for c in Sset])) for Sset in itertools.combinations(conc, B)))
        rec['greedy_eq_bruteforce'] = all(checks) if checks else None
        rec['greedy_checks'] = len(checks)
        if pdim > floor_conc:
            rec['param_selection_conc'] = param_selection(G, conc, prow, floor_conc, budget)
        if pdim > floor_both:
            rec['param_selection_conc_flux'] = param_selection(G, both, prow, floor_both, budget)
        syn = None
        if dimg and pdim and len(both) <= 60:
            single = {k: residual_param_dim(G, [v], prow) for k, v in both.items()}
            syn = sum(1 for a, b in itertools.combinations(both, 2)
                      if single[a] == pdim and single[b] == pdim and residual_param_dim(G, [both[a], both[b]], prow) < pdim)
        rec['synergy_pairs'] = syn
        if mode == "steady" and exact_ok:           # v4.5 (CA-1 item 2): the flux candidates are the reactions not in B
            bset = set(blocked)
            flux_x = {k: v for (k, v), r in zip(flux.items(), md['rxns']) if r['id'] not in bset}
            both_x = {**conc, **flux_x}
            floor_x = residual_param_dim(G, list(both_x.values()), prow)
            rec['rank_conc_and_flux_excl_blocked'] = nrank(np.vstack(list(both_x.values()))) if both_x else 0
            rec['param_dim_after_all_conc_and_flux_excl_blocked'] = floor_x
            if pdim > floor_x:
                rec['param_selection_conc_flux_excl_blocked'] = param_selection(G, both_x, prow, floor_x, budget)
            syn_x = None
            if dimg and pdim and len(both_x) <= 60:
                single = {k: residual_param_dim(G, [v], prow) for k, v in both_x.items()}
                syn_x = sum(1 for a, b in itertools.combinations(both_x, 2)
                            if single[a] == pdim and single[b] == pdim and residual_param_dim(G, [both_x[a], both_x[b]], prow) < pdim)
            rec['synergy_pairs_excl_blocked'] = syn_x
        rec['numeric_check'] = numeric_algebra(md, alg, mode, rng) if dimg or alg['unknowns'] else dict(status="empty")
        if mode == "dynamic":
            rec['trajectory_check'] = trajectory_check(md, alg, rng)
        out[mode] = rec
    out['exact_stoichiometry_unsupported'] = not exact_ok
    if exact_error:
        out['exact_stoichiometry_error'] = exact_error
    if exact_ok:
        out['blocked_reactions'] = blocked
    return out


def parse_ids(spec):
    ids = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-"); ids += [f"BIOMD{int(i):010d}" for i in range(int(a), int(b) + 1)]
        elif part:
            ids.append(part if part.startswith("BIOMD") else f"BIOMD{int(part):010d}")
    return ids


def _dflt(o):
    return o.item() if hasattr(o, "item") else str(o)


def _worker(path, seed, q, ack):
    """One model in its own process (v4): a crash, hang or memory blow-up in libsbml/LAPACK cannot take the run down.
    v4.5: the guard is the first action on the file; its result goes to the parent as a separate first message and the
    worker waits for the acknowledgement before any support check."""
    p = Path(path)
    if TEST_HOOK == "hang_before_guard":
        time.sleep(10 ** 6)
    t_cmp = time.monotonic_ns()
    exact = dict(net={}, ok=False)                    # a failed comparison leaves the v4.4 analysis untouched
    try:
        g, exact = stoich_guard(p)
    except Exception as e:
        g = dict(guard_error=f"{type(e).__name__}: {e}"[:200])
    g['t_compare_start_ns'] = t_cmp
    q.put(dict(type="guard", guard=json.loads(json.dumps(g, default=_dflt))))
    ack.wait()
    if TEST_HOOK == "stop_after_ack":
        time.sleep(10 ** 6)
    rng = np.random.default_rng([seed, int(hashlib.sha256(p.name.encode()).hexdigest()[:8], 16)])
    try:
        r = analyze(p, rng, exact=exact); r['status'] = "ok"
    except Unsupported as e:
        r = dict(file=p.name, status="skipped", reason=str(e))
    except Exception as e:
        r = dict(file=p.name, status="error", reason=f"{type(e).__name__}: {e}"[:200])
    q.put(dict(type="result", record=json.loads(json.dumps(r, default=_dflt))))


def summarize(results):
    ok = [r for r in results if r['status'] == "ok"]

    def share(f):
        v = [f(r) for r in ok]; v = [x for x in v if x is not None]
        return dict(share=round(float(np.mean(v)), 3), n=len(v)) if v else dict(share=None, n=0)

    def get(r, *ks):
        for k in ks:
            if r is None or k not in r:
                return None
            r = r[k]
        return r

    s = dict(models=len(results), analysed=len(ok),
             not_analysed={k: sum(1 for r in results if r['status'] != "ok" and r.get('reason') == k)
                           for k in sorted({r.get('reason') for r in results if r['status'] != "ok"} - {None})})
    for mode in ("dynamic", "steady"):
        s[mode] = dict(
            median_dim_g=float(np.median([r[mode]['dim_g'] for r in ok])) if ok else None,
            relative_data_leave_param_symmetry=share(lambda r: r[mode]['param_acting_dim'] > 0),
            all_abs_conc_leave_param_symmetry=share(lambda r: r[mode]['param_dim_after_all_abs_conc'] > 0),
            conc_and_flux_leave_param_symmetry=share(lambda r: r[mode]['param_dim_after_all_conc_and_flux'] > 0),
            flux_needed=share(lambda r: (r[mode]['param_dim_after_all_abs_conc'] > 0
                                         and r[mode]['param_dim_after_all_conc_and_flux'] < r[mode]['param_dim_after_all_abs_conc'])),
            median_abs_conc_needed=float(np.median([r[mode]['rank_abs_conc'] for r in ok])) if ok else None,
            median_species=float(np.median([r['n_species'] for r in ok])) if ok else None,
            greedy_eq_bruteforce=share(lambda r: r[mode]['greedy_eq_bruteforce']),
            has_synergy_pair=share(lambda r: None if r[mode]['synergy_pairs'] is None else r[mode]['synergy_pairs'] > 0),
            param_greedy_stalls_conc=share(lambda r: get(r, mode, 'param_selection_conc', 'greedy_stalled')),
            param_greedy_suboptimal_conc=share(lambda r: None if get(r, mode, 'param_selection_conc', 'min_size') is None else
                                               r[mode]['param_selection_conc']['greedy_size'] > r[mode]['param_selection_conc']['min_size']),
            param_greedy_suboptimal_conc_flux=share(lambda r: None if get(r, mode, 'param_selection_conc_flux', 'min_size') is None else
                                                    r[mode]['param_selection_conc_flux']['greedy_size'] > r[mode]['param_selection_conc_flux']['min_size']),
            numeric_check_match=share(lambda r: r[mode]['numeric_check'].get('subspace_match')),
            numeric_check_validated=share(lambda r: None if r[mode]['numeric_check'].get('status') != "ok" else
                                          (r[mode]['numeric_check']['g_subset_of_numeric']
                                           and r[mode]['numeric_check']['g_finite_ok']
                                           and r[mode]['numeric_check']['extra_exact'] == 0)),
            g_finite_max_residual=max((r[mode]['numeric_check'].get('g_finite_max_residual', 0.0) for r in ok), default=None),
            numeric_extra_dirs_not_symmetries=int(sum(r[mode]['numeric_check'].get('extra_not_symmetry', 0) for r in ok)),
            numeric_extra_dirs_exact_missed=int(sum(r[mode]['numeric_check'].get('extra_exact', 0) for r in ok)),
            numeric_dims_differ=[r['file'] for r in ok if r[mode]['numeric_check'].get('status') == "ok"
                                 and not r[mode]['numeric_check']['subspace_match']])
    tv = [r['dynamic']['trajectory_check'] for r in ok if r['dynamic']['trajectory_check'].get('status') == "ok"]
    s['trajectory'] = dict(n=len(tv), statuses={k: sum(1 for r in ok if r['dynamic']['trajectory_check'].get('status') == k)
                                                for k in sorted({r['dynamic']['trajectory_check'].get('status') for r in ok})},
                           pass_rate=round(float(np.mean([v['passed'] for v in tv])), 3) if tv else None,
                           max_rel_err=max((v['max_rel_err'] for v in tv), default=None),
                           control_ok_rate=round(float(np.mean([v['control_ok'] for v in tv if v['control_ok'] is not None])), 3)
                           if any(v['control_ok'] is not None for v in tv) else None,
                           failures=[r['file'] for r in ok if r['dynamic']['trajectory_check'].get('passed') is False])
    pc = [r['parse_check'] for r in ok if r['parse_check'].get('status') == "ok"]
    s['parse_check'] = dict(n=len(pc), max_rel_err=max((p['max_rel_err'] for p in pc), default=None),
                            over_1e_6=[r['file'] for r in ok if r['parse_check'].get('status') == "ok"
                                       and r['parse_check']['max_rel_err'] > 1e-6])
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true"); ap.add_argument("--ids", default="1-100")
    ap.add_argument("--source", default="both", choices=["ebi", "mirror", "both"])
    ap.add_argument("--cache", default="biomodels_cache"); ap.add_argument("--sbml", nargs="*", default=[])
    ap.add_argument("--out", default="torus_out"); ap.add_argument("--seed", type=int, default=20261011)
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--jobs", type=int, default=1, help="models analysed in parallel (one process each)")
    a = ap.parse_args()
    paths = [Path(p) for p in a.sbml]
    if a.download:
        paths += download(parse_ids(a.ids), Path(a.cache), a.source)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    code_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    results = []
    jl = out / "torus_results.jsonl"                 # v3.3: incremental, crash-safe; --resume skips done files
    done = {}
    if a.resume and jl.exists():
        for line in jl.read_text().splitlines():
            if line.strip():
                rec = json.loads(line); done[rec['file']] = rec
    import multiprocessing as mp, queue as _queue
    ctx = mp.get_context("fork" if sys.platform.startswith("linux") else "spawn")
    pending = [p for p in paths if p.name not in done]
    results = [done[p.name] for p in paths if p.name in done]
    active = []                                        # one dict per running worker
    gl = out / "torus_guard.jsonl"                     # v4.5: guard results, stored before the worker may go on
    if TEST_HOOK:
        print(f"TEST HOOK ACTIVE: {TEST_HOOK} -- not a production run", flush=True)

    def guard_fields(e, phase, died=None):
        """The stored guard result, or an explicit not_completed outcome (CA-1 item 1b, outcome)."""
        g = e['guard']
        times = dict(launch=e['t_launch'], compare_start=None if g is None else g.get('t_compare_start_ns'), ack=e['t_ack'],
                     ordered=e.get('clock_ordered'))
        if g is None:
            why = died if died else "preflight time limit reached with no stored result"
            return dict(guard_status="not_completed", guard_reason=why, guard_phase=phase, guard_times_ns=times)
        if 'guard_error' in g:
            return dict(guard_status="not_completed", guard_reason="error: " + g['guard_error'], guard_phase="comparison",
                        guard_times_ns=times)
        return dict(guard_status=g['guard_status'], exact_zero_float_nonzero=g['exact_zero_float_nonzero'],
                    float_zero_exact_nonzero=g['float_zero_exact_nonzero'], guard_uncomparable=g['guard_uncomparable'],
                    guard_pairs=g['guard_pairs'], guard_times_ns=times)

    def finish(r, p, t0):
        if TEST_HOOK:
            r['test_hook'] = TEST_HOOK
        r['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        r['seconds'] = round(time.time() - t0, 1); results.append(r)
        with jl.open("a") as fh:
            fh.write(json.dumps(r) + "\n")
        if r['status'] == "ok":
            d = r['dynamic']; tc = d['trajectory_check']
            msg = (f"dyn: dim g {d['dim_g']}, param {d['param_acting_dim']}, after abs conc {d['param_dim_after_all_abs_conc']}"
                   f" | steady: param {r['steady']['param_acting_dim']}, after conc {r['steady']['param_dim_after_all_abs_conc']},"
                   f" +flux {r['steady']['param_dim_after_all_conc_and_flux']} | numeric match "
                   f"{d['numeric_check'].get('subspace_match')}/{r['steady']['numeric_check'].get('subspace_match')}"
                   f" missed {d['numeric_check'].get('extra_exact')}/{r['steady']['numeric_check'].get('extra_exact')}"
                   f" | traj {tc.get('status')}{'' if tc.get('passed') is None else (' PASS' if tc['passed'] else ' FAIL')}")
        else:
            msg = r.get('reason')
        print(f"[{len(results)}/{len(paths)}] {p.name} {r['status']} ({r['seconds']}s): {msg}", flush=True)

    while pending or active:
        while pending and len(active) < a.jobs:
            p = pending.pop(0); q = ctx.Queue(); ack = ctx.Event()
            proc = ctx.Process(target=_worker, args=(str(p), a.seed, q, ack), daemon=True)
            t_launch = time.monotonic_ns(); proc.start()
            active.append(dict(proc=proc, q=q, ack=ack, p=p, t0=time.time(), t_launch=t_launch, guard=None, t_ack=None))
        still = []
        for e in active:
            proc, q, p, t0 = e['proc'], e['q'], e['p'], e['t0']

            def store_guard(msg):
                """Append the guard result, flush it to disk, and only then acknowledge."""
                e['guard'] = msg['guard']
                with gl.open("a") as fh:
                    fh.write(json.dumps(dict(file=p.name, **msg['guard'])) + "\n"); fh.flush(); os.fsync(fh.fileno())
                if TEST_HOOK != "withhold_ack":
                    e['t_ack'] = time.monotonic_ns(); e['ack'].set()
                    t_cmp = msg['guard'].get('t_compare_start_ns')
                    ordered = t_cmp is not None and e['t_launch'] <= t_cmp <= e['t_ack']
                    e['refund_ns'] = e['t_ack'] - t_cmp if ordered else 0      # launch <= comparison start <= acknowledgement
                    e['clock_ordered'] = ordered

            def phase():
                return "analysis" if e['t_ack'] is not None else "preflight"

            try:
                msg = q.get(timeout=0.05)
            except _queue.Empty:
                msg = None
            if msg is not None and msg['type'] == "guard":
                store_guard(msg); still.append(e); continue
            if msg is not None:
                proc.join(10)
                if proc.is_alive():
                    proc.kill()
                r = msg['record']; r.update(guard_fields(e, phase())); finish(r, p, t0)
            elif not proc.is_alive():
                r = None
                for _ in range(2):                             # a guard message and a result may both be waiting
                    try:
                        msg = q.get(timeout=1.0)
                    except _queue.Empty:
                        break
                    if msg['type'] == "guard":
                        e['guard'] = msg['guard']
                        with gl.open("a") as fh:
                            fh.write(json.dumps(dict(file=p.name, **msg['guard'])) + "\n"); fh.flush(); os.fsync(fh.fileno())
                    else:
                        r = msg['record']; break
                if r is None:
                    r = dict(file=p.name, status="crash", reason=f"worker died (exit code {proc.exitcode})")
                r.update(guard_fields(e, phase(), died=f"worker died (exit code {proc.exitcode})")); finish(r, p, t0)
            elif e['t_ack'] is None and time.monotonic_ns() - e['t_launch'] > PREFLIGHT_S * 10 ** 9:
                proc.kill(); proc.join()
                r = dict(file=p.name, status="timeout", reason=f"preflight timeout {PREFLIGHT_S}s", timeout_phase="preflight")
                r.update(guard_fields(e, "preflight")); finish(r, p, t0)
            elif e['t_ack'] is not None and (time.monotonic_ns() - e['t_launch']) - e['refund_ns'] > a.timeout * 10 ** 9:
                proc.kill(); proc.join()
                r = dict(file=p.name, status="timeout", reason=f"timeout {a.timeout}s", timeout_phase="analysis")
                r.update(guard_fields(e, "analysis")); finish(r, p, t0)
            else:
                still.append(e)
        active = still
        time.sleep(0.05)
    order = {p.name: i for i, p in enumerate(paths)}
    results.sort(key=lambda r: order.get(r['file'], 1 << 30))
    (out / "torus_results.json").write_text(json.dumps(results, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    summ = summarize(results); summ['code_sha256'] = code_sha; summ['seed'] = a.seed
    summ['engine_version'] = VERSION; summ['test_hook'] = TEST_HOOK or None
    summ['guard'] = dict(
        status={k: sum(1 for r in results if r.get('guard_status') == k) for k in ("completed", "incomplete", "not_completed")},
        records_without_guard_status=sum(1 for r in results if 'guard_status' not in r),
        files_with_guard_entries=[r['file'] for r in results
                                  if r.get('exact_zero_float_nonzero') or r.get('float_zero_exact_nonzero')],
        exact_stoichiometry_unsupported=[r['file'] for r in results if r.get('exact_stoichiometry_unsupported')])
    (out / "torus_summary.json").write_text(json.dumps(summ, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(summ, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
