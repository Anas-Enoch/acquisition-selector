"""TORUS semantic verification harness v2, layer 3: the StructuralIdentifiability.jl input files (amendment A2).

Two readings of each file are compared with each other and with TORUS: the source text as read by a new parser
(no TORUS code, no Julia), and the model Julia constructs from the same text, written out by `extract_models.jl` on
the owner's machine. Julia symbols are bound to SBML identifiers only through the declared map of the file."""
import hashlib, json, re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
CALL = "res = assess_identifiability(ode)"
BLOCK = re.compile(r"ode\s*=\s*@ODEmodel\((?:.|\n)*?\n\)")
PINNED_SI = "0.5.34"


def block_text(text):
    m = BLOCK.search(text)
    return m.group(0) if m else None


# ------------------------------------------------------------------------------------------------ parser reading
def written_den(src, syms):
    """Least common multiple of the divisors as written (A2/v0.3 4.4); numeric divisors ignored."""
    e = parse_expr(src, local_dict=syms, evaluate=False)
    D = sp.Integer(1)
    stack = [e]
    while stack:
        x = stack.pop()
        if isinstance(x, sp.Pow) and x.exp.is_number and x.exp < 0 and not x.base.is_number:
            D = sp.lcm(D, sp.expand(sp.Pow(x.base, -x.exp)))
        stack.extend(x.args)
    return D


def parse_jl(text):
    m = re.search(r"ode\s*=\s*@ODEmodel\(\n(.*?)\n\)\n", text, re.S)
    if not m:
        raise ValueError("no @ODEmodel block")
    items = [x.strip() for x in re.split(r",\s*\n", m.group(1)) if x.strip()]
    eqs, outs, order, names = {}, {}, [], set()
    for it in items:
        lhs, rhs = it.split("=", 1)
        lhs = lhs.strip(); rhs = rhs.strip().replace("(t)", "").replace("^", "**")
        names |= set(IDENT.findall(rhs))
        if lhs.endswith("'(t)"):
            eqs[lhs[:-4]] = rhs; order.append(lhs[:-4])
        elif lhs.endswith("(t)"):
            outs[lhs[:-3]] = rhs
        else:
            raise ValueError(f"unreadable left-hand side: {lhs}")
    syms = {n: sp.Symbol(n, positive=True) for n in names | set(eqs)}
    rhs = {k: sp.sympify(v, locals=syms, rational=True) for k, v in eqs.items()}
    y = {k: sp.sympify(v, locals=syms, rational=True) for k, v in outs.items()}
    den = {k: written_den(v, syms) for k, v in eqs.items()}
    calls = [l.strip() for l in text.splitlines() if "assess_" in l]
    return dict(states=order, rhs=rhs, y=y, den=den, symbols=syms, calls=calls, source="parser")


# -------------------------------------------------------------------------------------------- Julia model reading
def _poly(terms, gens):
    out = sp.Integer(0)
    for num, den, ex in terms:
        t = sp.Rational(int(num), int(den))
        for g, e in zip(gens, ex):
            if int(e):
                t *= g ** int(e)
        out += t
    return out


def julia_view(rec):
    strip = lambda s: s[:-3] if s.endswith("(t)") else s
    gens = [sp.Symbol(strip(g), positive=True) for g in rec["generators"]]
    rhs, den, y = {}, {}, {}
    for name, eq in rec["x_equations"].items():
        n, d = _poly(eq["num"], gens), _poly(eq["den"], gens)
        rhs[strip(name)] = n / d; den[strip(name)] = d
    for name, eq in rec["y_equations"].items():
        y[strip(name)] = _poly(eq["num"], gens) / _poly(eq["den"], gens)
    syms = {str(g): g for g in gens}
    return dict(states=[strip(s) for s in rec["states"]], parameters=[strip(p) for p in rec["parameters"]],
                outputs=[strip(o) for o in rec["outputs"]], rhs=rhs, y=y, den=den, symbols=syms, source="julia")


def read_extraction(path):
    env, recs = None, {}
    for line in open(path):
        r = json.loads(line)
        if r.get("record") == "environment":
            env = r
        else:
            recs[r["file"]] = r
    return env, recs


def l3c(rec, env, text):
    """Extraction: a record with status ok, the pinned package version, and the hash of the evaluated block."""
    if rec is None:
        return "PARTIAL", "no extraction record (unexecuted)"
    if not rec.get("status") == "ok":
        return "FAIL", f"extraction error: {rec.get('error', '')[:160]}"
    if env is None or not env.get("StructuralIdentifiability") == PINNED_SI:
        return "PARTIAL", f"StructuralIdentifiability version {None if env is None else env.get('StructuralIdentifiability')}, not {PINNED_SI}"
    b = block_text(text)
    if b is None or not hashlib.sha256(b.encode()).hexdigest() == rec.get("block_sha256"):
        return "FAIL", "the block Julia evaluated is not the block of this file"
    return "PASS", ""


# ------------------------------------------------------------------------------------------------------- binding
def load_map(path):
    return json.load(open(path))


def binding(view, MAP, torus_syms, torus_states):
    """L3-B under A2, section 6. torus_syms: SBML identifiers in TORUS's system (states and parameters)."""
    S = set(view["rhs"]) | {str(x) for e in list(view["rhs"].values()) + list(view["y"].values()) for x in e.free_symbols}
    pairs = [(sid, j, role) for role in ("states", "parameters", "gains") for sid, j in MAP[role]]
    declared = {j for _, j, _ in pairs}
    issues = []
    for role in ("states", "parameters", "gains"):
        js = [j for _, j in MAP[role]]; ss = [s for s, _ in MAP[role]]
        if not len(js) == len(set(js)) or not len(ss) == len(set(ss)):
            issues.append(f"binding defect: map for {role} is not one to one")
    if len({j for _, j, _ in pairs}) < len(pairs):
        issues.append("binding defect: a Julia symbol is declared twice")
    unmapped = sorted(S - declared)
    for sid, j, role in pairs:
        if role == "gains":
            continue
        if sid in torus_syms and j not in S:
            issues.append(f"{sid} is in TORUS's system but {j} is not in the file")
        if j in S and sid not in torus_syms:
            issues.append(f"{j} is in the file but {sid} is not in TORUS's system")
    if [x for x in issues if x.startswith("binding defect")] or [x for x in issues if " is in " in x]:
        return "FAIL", issues, unmapped
    if unmapped:
        return "PARTIAL", issues, unmapped
    undeclared = sorted(set(torus_syms) - {s for s, _, r in pairs if not r == "gains"})
    if undeclared:
        return "FAIL", [f"{u} is in TORUS's system and has no declared symbol" for u in undeclared], unmapped
    return "PASS", issues, unmapped


def forward(MAP):
    """SBML -> Julia, or None if it is not one to one on states and parameters."""
    f = {}
    for role in ("states", "parameters"):
        for sid, j in MAP[role]:
            if sid in f and not f[sid] == j:
                return None
            f[sid] = j
    return f if len(set(f.values())) == len(f) else None


# ------------------------------------------------------------------------------------------------- TORUS system
def torus_exact_rhs(E, md, info):
    """TORUS's right-hand side per state, sum of N_ir v_r over V_i, exact rationals, compartment sizes inlined, in
    SBML identifiers (local parameters as rid::lid)."""
    ren = {s: sp.Symbol(n, positive=True) for s, n in md["names"].items()}
    comp = {sp.Symbol(c, positive=True): sp.Rational(str(v["size"])) for c, v in info["comps"].items() if v["size"] is not None}
    out = {}
    for sid in md["dyn"]:
        sp_ = md["species"][sid]
        V = sp.Integer(1) if sp_.getHasOnlySubstanceUnits() else sp.Rational(str(md["values"][sp_.getCompartment()]))
        tot = sp.Integer(0)
        for r in md["rxns"]:
            n = r["stoich"].get(sid, 0)
            if n:
                tot += sp.Rational(str(n)) * sp.nsimplify(r["expr"], rational=True)
        out[sid] = (tot.xreplace(ren) / V).xreplace(comp)
    return out


def to_julia(trhs, fwd):
    """TORUS system in Julia names; None if a TORUS symbol has no declared Julia symbol."""
    sub, out = {}, {}
    for sid, e in trhs.items():
        for x in e.free_symbols:
            if str(x) not in fwd:
                return None
            sub[x] = sp.Symbol(fwd[str(x)], positive=True)
        if sid not in fwd:
            return None
        out[fwd[sid]] = e.xreplace(sub)
    return out


def rational_equal(a, b):
    return sp.cancel(sp.together(a - b)) == 0


def den_of(e):
    return sp.fraction(sp.together(e))[1]


def domain_flag(da, db):
    q = sp.cancel(da / db)
    return None if q.is_number else str(sp.factor(q))


def compare(view, target, target_den=None):
    """Equal as rational functions, state by state, with the domain flag of v0.3 4.4."""
    if not sorted(view["rhs"]) == sorted(target):
        return "FAIL", dict(reason=f"states {sorted(view['rhs'])} against {sorted(target)}"), {}
    flags, bad = {}, []
    for k, e in target.items():
        if not rational_equal(view["rhs"][k], e):
            bad.append(k); continue
        f = domain_flag(view["den"][k], target_den[k] if target_den else den_of(e))
        if f:
            flags[k] = f
    return ("FAIL" if bad else "PASS"), dict(unequal=bad), flags


# -------------------------------------------------------------------------------------------------------- outputs
def check_outputs(view, MAP, scenario, panel=()):
    """L3-G: one output per state; absolute outputs are the state; relative outputs are the state times the gain declared
    for that state; gains distinct and absent from the right-hand sides."""
    st = {j: s for s, j in MAP["states"]}; gain = {s: j for s, j in MAP["gains"]}
    probs, seen = [], []
    rhs_syms = {str(x) for e in view["rhs"].values() for x in e.free_symbols}
    for name, e in view["y"].items():
        xs = [str(x) for x in e.free_symbols if str(x) in st]
        if not len(xs) == 1:
            probs.append(f"{name}: not one state"); continue
        sid = st[xs[0]]; seen.append(sid); x = sp.Symbol(xs[0], positive=True)
        if scenario == "S_abs" or (scenario == "S_panel" and sid in panel):
            if not sp.simplify(e - x) == 0:
                probs.append(f"{name}: expected the absolute output of {sid}, found {e}")
        else:
            g = gain.get(sid)
            if g is None or not sp.simplify(e - sp.Symbol(g, positive=True) * x) == 0:
                probs.append(f"{name}: expected {sid} times its declared gain {g}, found {e}")
            elif g in rhs_syms:
                probs.append(f"gain {g} occurs in a right-hand side")
    if not sorted(seen) == sorted(st.values()):
        probs.append(f"outputs cover {sorted(seen)}, states are {sorted(st.values())}")
    return probs


def comparator_roles(view, MAP):
    """Role of each SBML identifier on the comparator side, through the declared map."""
    S = {str(x) for e in view["rhs"].values() for x in e.free_symbols} | set(view["rhs"])
    roles = {}
    for sid, j in MAP["states"]:
        roles[sid] = "state" if j in view["rhs"] else "absent"
    for sid, j in MAP["parameters"]:
        roles[sid] = "unknown parameter" if j in S else "absent"
    return roles
