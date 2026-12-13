"""TORUS semantic verification harness, layer 3: the StructuralIdentifiability.jl input files.

A new parser of the `@ODEmodel` block (no TORUS code, no Julia). It reads the source text; it does not show what the
tool constructs from it. That is block L3-C, done by the Julia script `extract_models.jl` on the owner's machine."""
import re
import sympy as sp

IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
CALL = "res = assess_identifiability(ode)"


def parse_jl(text):
    m = re.search(r"ode\s*=\s*@ODEmodel\(\n(.*?)\n\)\n", text, re.S)
    if not m:
        raise ValueError("no @ODEmodel block")
    body = m.group(1)
    items = [x.strip() for x in re.split(r",\s*\n", body) if x.strip()]
    eqs, outs, order = {}, {}, []
    names = set()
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
    f = {k: sp.sympify(v, locals=syms, rational=True) for k, v in eqs.items()}
    y = {k: sp.sympify(v, locals=syms, rational=True) for k, v in outs.items()}
    calls = [l.strip() for l in text.splitlines() if "assess_" in l]
    return dict(states=order, rhs=f, outputs=y, symbols=syms, calls=calls)


def julia_names(info, md):
    """Julia symbol -> SBML identifier, rebuilt from the documented naming rule. Collisions are returned, not resolved."""
    cand = {}
    def add(j, sid, kind):
        cand.setdefault(j, []).append((sid, kind))
    for s in info["species"]:
        add("x_" + s, s, "state"); add("c_" + s, s, "gain"); add("p_" + s, s, "parameter")
    for p in info["params"]:
        add("p_" + p, p, "parameter")
    for rid, r in info["reactions"].items():
        for lid in r["locals"]:
            add(f"p_{rid}__{lid}", f"{rid}::{lid}", "parameter")
    return cand


def comparator_roles(parsed, info, md):
    cand = julia_names(info, md)
    roles, unmapped, collisions = {}, [], []
    used = set().union(*[e.free_symbols for e in parsed["rhs"].values()]) | set().union(*[e.free_symbols for e in parsed["outputs"].values()])
    for s in sorted({str(x) for x in used} | set(parsed["states"])):
        c = [x for x in cand.get(s, []) if (s.startswith("x_") and x[1] == "state") or (s.startswith("c_") and x[1] == "gain")
             or (s.startswith("p_") and x[1] == "parameter")]
        if len(c) == 0:
            unmapped.append(s)
        elif len(c) > 1:
            collisions.append(s)
        else:
            sid, kind = c[0]
            if kind == "state":
                roles[sid] = "state"
            elif kind == "parameter":
                roles[sid] = "unknown parameter"
            else:
                roles.setdefault("__gains__", {})[sid] = s
    for c in info["comps"]:
        roles.setdefault(c, "inlined number")
    return roles, unmapped, collisions


def torus_exact_rhs(E, md, info):
    """TORUS's right-hand side per state with exact rationals and Julia names: sum of N_ir v_r over V_i, sizes inlined."""
    ren = {}
    for s, n in md["names"].items():
        ren[s] = sp.Symbol(("x_" if n in md["dyn"] else "p_") + n.replace("::", "__"), positive=True)
    comp = {md["sym"][c]: sp.Rational(str(v["size"])) for c, v in info["comps"].items() if c in md["sym"] and v["size"] is not None}
    out = {}
    for sid in md["dyn"]:
        sp_ = md["species"][sid]
        V = sp.Integer(1) if sp_.getHasOnlySubstanceUnits() else sp.Rational(str(md["values"][sp_.getCompartment()]))
        tot = sp.Integer(0)
        for r in md["rxns"]:
            n = r["stoich"].get(sid, 0)
            if n:
                tot += sp.Rational(str(n)) * sp.nsimplify(r["expr"], rational=True)
        out["x_" + sid] = (tot / V).xreplace(comp).xreplace(ren)
    return out


def rational_equal(a, b):
    return sp.cancel(sp.together(a - b)) == 0


def domain_factor(a, b):
    """v0.3 section 4.4: None if the denominators as written agree up to a constant, else the cancelled factor."""
    da, db = sp.fraction(sp.together(a))[1], sp.fraction(sp.together(b))[1]
    q = sp.cancel(da / db)
    return None if q.is_number else str(sp.factor(q))


def hand_rhs(je):
    """Hand-derived right-hand sides of the Julia fixtures (expected.json) with the comparator's symbol names."""
    loc = {s: sp.Symbol("x_" + s, positive=True) for s in je["states"]}
    loc.update({p.replace("::", "__"): sp.Symbol("p_" + p.replace("::", "__"), positive=True) for p in je["parameters"]})
    loc.update({c: sp.Rational(v) for c, v in je["known"].items()})
    return {"x_" + s: sp.sympify(e, locals=loc, rational=True) for s, e in je["rhs"].items()}


def check_outputs(parsed, scenario, states, panel=()):
    """L3-G: one output per prescribed species; absolute outputs with no gain; relative outputs each with its own gain."""
    probs, seen_states, gains = [], [], []
    for name, e in parsed["outputs"].items():
        fs = {str(s) for s in e.free_symbols}
        xs = sorted(s for s in fs if s.startswith("x_")); cs = sorted(s for s in fs if s.startswith("c_"))
        if not len(xs) == 1:
            probs.append(f"{name}: not one state"); continue
        sid = xs[0][2:]; seen_states.append(sid)
        want_abs = scenario == "S_abs" or (scenario == "S_panel" and sid in panel)
        x = parsed["symbols"][xs[0]]
        if want_abs:
            if not e == x:
                probs.append(f"{name}: expected absolute output of {sid}, found {e}")
        else:
            if not (len(cs) == 1 and cs[0] == "c_" + sid and sp.simplify(e - parsed["symbols"][cs[0]] * x) == 0):
                probs.append(f"{name}: expected relative output of {sid} with its own gain, found {e}")
            gains += cs
    if not sorted(seen_states) == sorted(states):
        probs.append(f"outputs cover {sorted(seen_states)}, states are {sorted(states)}")
    if not len(gains) == len(set(gains)):
        probs.append("a gain is shared between outputs")
    rhs_syms = {str(s) for e in parsed["rhs"].values() for s in e.free_symbols}
    if any(g in rhs_syms for g in gains):
        probs.append("a gain occurs in a right-hand side")
    return probs
