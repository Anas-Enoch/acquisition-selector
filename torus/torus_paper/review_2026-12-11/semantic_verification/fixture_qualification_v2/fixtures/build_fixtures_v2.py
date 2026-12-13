#!/usr/bin/env python3
"""Fixture set v2 of the TORUS semantic-verification qualification (amendment A2).

1. Copies every v1 fixture file unchanged, after checking it against the v1 manifest (a89a3791...).
2. Adds: the L1-G scanner fixtures (one per class and level, plus an admissible control), the Michaelis-Menten
   domain-flag model and its Julia source, the mutated Julia sources of mutations 12-15d as files, and a declared
   symbol map for every Julia case.
3. Writes expected_v2.json (v1 expectations with the A2 changes) and mutations_v2.json (required blocks per mutation,
   and the controls of A2).
Every expected value is hand-written here. No TORUS code is used.
usage: build_fixtures_v2.py V1_FIXTURE_DIR OUTDIR"""
import copy, hashlib, json, os, shutil, sys
import libsbml

V1, OUT = sys.argv[1], sys.argv[2]
FILES = os.path.join(OUT, "files"); os.makedirs(FILES, exist_ok=True)
LEVELS = {"L2V4": (2, 4), "L3V1": (3, 1), "L3V2": (3, 2)}

# ------------------------------------------------------------------------------------------ 1. v1 files, unchanged
v1man = {}
for line in open(os.path.join(V1, "FIXTURES.sha256")):
    h, name = line.split(); v1man[name] = h
for name, h in v1man.items():
    src = os.path.join(V1, name)
    if not hashlib.sha256(open(src, "rb").read()).hexdigest() == h:
        sys.exit(f"v1 file changed: {name}")
    if name.startswith("files/") and not name.endswith(("expected.json", "mutations.json")):
        shutil.copyfile(src, os.path.join(FILES, os.path.basename(name)))
EXP = json.load(open(os.path.join(V1, "files", "expected.json")))


# ------------------------------------------------------------------------------------------------ SBML helpers
def check(code, what):
    if code is None or (isinstance(code, int) and not code == libsbml.LIBSBML_OPERATION_SUCCESS):
        raise RuntimeError(f"libsbml failed: {what} ({code})")


def math(s, m=None):
    st = libsbml.L3ParserSettings()
    if m is not None:
        st.setModel(m)
    ast = libsbml.parseL3FormulaWithSettings(s, st)
    if ast is None:
        raise RuntimeError(f"cannot parse {s}: {libsbml.getLastParseL3Error()}")
    return ast


def base(fid, lname, comps, species, params, reactions):
    level, version = LEVELS[lname]
    doc = libsbml.SBMLDocument(level, version); m = doc.createModel(); check(m.setId(fid), "model id")
    for cid, c in comps.items():
        k = m.createCompartment(); check(k.setId(cid), "comp"); k.setConstant(c.get("constant", True))
        check(k.setSpatialDimensions(3), "dim")
        if "size" in c:
            check(k.setSize(c["size"]), "size")
    for sid, s in species.items():
        x = m.createSpecies(); check(x.setId(sid), "species"); check(x.setCompartment(s["comp"]), "comp of species")
        x.setHasOnlySubstanceUnits(bool(s.get("hosu", False))); x.setBoundaryCondition(bool(s.get("boundary", False)))
        x.setConstant(bool(s.get("constant", False))); check(x.setInitialConcentration(s["conc"]), "conc")
    for pid, p in params.items():
        p = p if isinstance(p, dict) else dict(value=p)
        q = m.createParameter(); check(q.setId(pid), "param")
        if p.get("value") is not None:
            check(q.setValue(p["value"]), "value")
        q.setConstant(bool(p.get("constant", True)))
    for rid, r in reactions.items():
        x = m.createReaction(); check(x.setId(rid), "reaction"); x.setReversible(False)
        if level == 3:
            x.setFast(False)
        for key, lst in (("R", x.createReactant), ("P", x.createProduct)):
            for sid, n in r.get(key, {}).items():
                sr = lst(); check(sr.setSpecies(sid), "sref"); check(sr.setStoichiometry(float(n)), "stoich")
                if level == 3:
                    sr.setConstant(True)
        for sid in r.get("M", []):
            mr = x.createModifier(); check(mr.setSpecies(sid), "modifier")
        if r.get("law") is not None:
            kl = x.createKineticLaw(); check(kl.setMath(math(r["law"], m)), "law")
    return doc, m


def write(doc, name):
    errs = []
    doc.checkInternalConsistency()
    for i in range(doc.getNumErrors()):
        e = doc.getError(i)
        if e.getSeverity() >= libsbml.LIBSBML_SEV_ERROR:
            errs.append(e.getMessage()[:120])
    open(os.path.join(FILES, name), "w").write(libsbml.writeSBMLToString(doc))
    return errs


# ------------------------------------------------------------------------------------- 2a. L1-G scanner fixtures
C1 = {"c1": dict(size=1.0)}
SA = {"A": dict(comp="c1", conc=1.0)}
R1 = {"r1": dict(R={"A": 1}, law="c1*k1*A")}
G = {}          # fixture id -> dict(levels, build(lname) -> doc, hand=[(class, location)], engine=class or None)


def g(fid, levels, hand, engine, builder):
    G[fid] = dict(levels=list(levels), hand=hand, engine=engine, builder=builder)


def b_event(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": dict(value=0.3, constant=False)}, R1)
    e = m.createEvent(); check(e.setId("e1"), "event id")
    if m.getLevel() == 3:
        e.setUseValuesFromTriggerTime(True)
    t = e.createTrigger(); check(t.setMath(math("time > 1", m)), "trigger")
    if m.getLevel() == 3:
        t.setPersistent(True); t.setInitialValue(False)
    a = e.createEventAssignment(); check(a.setVariable("k1"), "ea"); check(a.setMath(math("0.5", m)), "ea math")
    return doc
g("FG01_event", ("L2V4", "L3V1"), [("G1", "event e1")], "G1", b_event)


def b_rate(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3, "kr": dict(value=1.0, constant=False)}, R1)
    r = m.createRateRule(); check(r.setVariable("kr"), "rr"); check(r.setMath(math("0.1", m)), "rr math")
    return doc
g("FG02_rate_rule", ("L2V4", "L3V1"), [("G2", "rate rule for kr")], "G2|G3", b_rate)


def b_alg(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3, "kx": dict(value=0.3, constant=False)}, R1)
    r = m.createAlgebraicRule(); check(r.setMath(math("kx - k1", m)), "alg math")
    return doc
g("FG03_algebraic_rule", ("L2V4", "L3V1"), [("G3", "algebraic rule 1")], "G2|G3", b_alg)


def b_cf_model(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3, "cf": 2.0}, R1)
    check(m.setConversionFactor("cf"), "model cf")
    return doc
g("FG04a_conversion_factor_model", ("L3V1",), [("G4", "model conversionFactor cf")], "G4", b_cf_model)


def b_cf_species(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3, "cf": 2.0}, R1)
    check(m.getSpecies("A").setConversionFactor("cf"), "species cf")
    return doc
g("FG04b_conversion_factor_species", ("L3V1",), [("G4", "species A conversionFactor cf")], "G4", b_cf_species)


def b_rule_dyn(fid, lname):
    doc, m = base(fid, lname, C1, {"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=2.0)}, {"k1": 0.3}, R1)
    r = m.createAssignmentRule(); check(r.setVariable("B"), "rule"); check(r.setMath(math("2*A", m)), "rule math")
    return doc
g("FG05_rule_on_dynamic_species", ("L2V4", "L3V1"), [("G5", "assignment rule for B")], "G5", b_rule_dyn)


def b_stoich(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3}, R1)
    sr = m.getReaction("r1").getReactant(0)
    if m.getLevel() == 2:
        sm = sr.createStoichiometryMath(); check(sm.setMath(math("2", m)), "stoichiometryMath")
    else:
        check(sr.setId("sr1"), "sref id"); sr.setConstant(False)
        r = m.createAssignmentRule(); check(r.setVariable("sr1"), "rule"); check(r.setMath(math("2", m)), "rule math")
    return doc
g("FG06_variable_stoichiometry", ("L2V4", "L3V1"), [("G6", "reaction r1 reactant A")], "G6", b_stoich)


def b_comp(fid, lname):
    doc, m = base(fid, lname, {"c1": dict(size=1.0, constant=False)}, SA, {"k1": 0.3}, R1)
    r = m.createAssignmentRule(); check(r.setVariable("c1"), "rule"); check(r.setMath(math("2", m)), "rule math")
    return doc
g("FG07_variable_compartment", ("L2V4", "L3V1"), [("G7", "compartment c1")], "G7", b_comp)


def b_law(law, extra_params=None, levels_note=None):
    def f(fid, lname):
        p = {"k1": 0.3, "k2": 0.7}; p.update(extra_params or {})
        doc, m = base(fid, lname, C1, SA, p, {"r1": dict(R={"A": 1}, law=law)})
        return doc
    return f
g("FG08_piecewise", ("L2V4", "L3V1"), [("G8", "reaction r1 kinetic law")], "G8", b_law("c1*piecewise(k1, A > 1, k2)*A"))


def b_pw_rule(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3, "k2": 0.7, "kp": dict(value=0.3, constant=False)},
                  {"r1": dict(R={"A": 1}, law="c1*kp*A")})
    r = m.createAssignmentRule(); check(r.setVariable("kp"), "rule"); check(r.setMath(math("piecewise(k1, A > 1, k2)", m)), "rule math")
    return doc
g("FG08b_piecewise_in_rule", ("L2V4", "L3V1"), [("G8", "assignment rule for kp (used by r1)")], "G8", b_pw_rule)
g("FG09_delay", ("L2V4", "L3V1"), [("G9", "reaction r1 kinetic law")], "G9", b_law("c1*k1*delay(A, 1)"))
g("FG10_floor", ("L2V4", "L3V1"), [("G10", "reaction r1 kinetic law")], "G10", b_law("c1*k1*floor(A)"))
g("FG11_ceiling", ("L2V4", "L3V1"), [("G11", "reaction r1 kinetic law")], "G11", b_law("c1*k1*ceiling(A)"))
def b_rateof(fid, lname):
    doc, m = base(fid, lname, C1, {"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=2.0)}, {"k1": 0.3, "k2": 0.7},
                  {"r1": dict(R={"A": 1}, M=["B"], law="c1*k1*A + k2*rateOf(B)"), "r2": dict(P={"B": 1}, law="c1*k2")})
    return doc
g("FG12_rateOf", ("L3V2",), [("G12", "reaction r1 kinetic law")], "G12", b_rateof)


def b_symexp(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"Vm": 1.5, "K": 0.8, "n": dict(value=None)},
                  {"r1": dict(R={"A": 1}, law="c1*Vm*A^n/(K^n + A^n)")})
    return doc
g("FG13_symbolic_exponent", ("L2V4", "L3V1"), [("G13", "reaction r1 exponent n")], "G13", b_symexp)


def b_dynexp(fid, lname):
    doc, m = base(fid, lname, C1, {"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=2.0)}, {"k1": 0.3, "k2": 0.7},
                  {"r1": dict(R={"A": 1}, M=["B"], law="c1*k1*A^B"), "r2": dict(P={"B": 1}, law="c1*k2")})
    return doc
g("FG14_dynamic_species_in_exponent", ("L2V4", "L3V1"), [("G14", "reaction r1 exponent B")], "G14", b_dynexp)


def b_nolaw(fid, lname):
    doc, m = base(fid, lname, C1, SA, {"k1": 0.3}, {"r1": dict(R={"A": 1}, law="c1*k1*A"), "r2": dict(P={"A": 1}, law=None)})
    return doc
g("FG15_reaction_without_law", ("L2V4", "L3V1"), [("G15", "reaction r2")], "G15", b_nolaw)


def b_noactive(fid, lname):
    doc, m = base(fid, lname, C1, {"Bd1": dict(comp="c1", conc=1.0, boundary=True), "Bd2": dict(comp="c1", conc=0.1, boundary=True)},
                  {"k1": 0.3}, {"r1": dict(R={"Bd1": 1}, P={"Bd2": 1}, law="c1*k1*Bd1")})
    return doc
g("FG16_no_active_reaction", ("L2V4", "L3V1"), [("G16", "model")], "G16", b_noactive)


def b_control(fid, lname):
    doc, m = base(fid, lname, C1, {"A": dict(comp="c1", conc=1.0), "Bd": dict(comp="c1", conc=0.8, boundary=True)},
                  {"k1": 0.3, "k2": 0.6, "Vm": 1.5, "K": 0.8, "n": 2.0, "kc": dict(value=0.6, constant=False)},
                  {})
    f = m.createFunctionDefinition(); check(f.setId("hill"), "fd id")
    check(f.setMath(math("lambda(x, v, k, h, v*x^h/(k^h + x^h))", m)), "fd math")
    r = m.createAssignmentRule(); check(r.setVariable("kc"), "rule"); check(r.setMath(math("2*k1", m)), "rule math")
    r = m.createAssignmentRule(); check(r.setVariable("Bd"), "rule"); check(r.setMath(math("2*k1", m)), "rule math")
    ia = m.createInitialAssignment(); check(ia.setSymbol("k2"), "ia"); check(ia.setMath(math("2*k1", m)), "ia math")
    for rid, spec in (("r1", dict(R={"A": 1}, law="c1*hill(A, Vm, K, n)")), ("r2", dict(R={"Bd": 1}, P={"A": 1}, law="c1*kc*Bd")),
                      ("r3", dict(R={"A": 1}, law="c1*k2*A"))):
        x = m.createReaction(); check(x.setId(rid), "reaction"); x.setReversible(False)
        if m.getLevel() == 3:
            x.setFast(False)
        for key, lst in (("R", x.createReactant), ("P", x.createProduct)):
            for sid, nn in spec.get(key, {}).items():
                sr = lst(); sr.setSpecies(sid); sr.setStoichiometry(float(nn))
                if m.getLevel() == 3:
                    sr.setConstant(True)
        kl = x.createKineticLaw(); check(kl.setMath(math(spec["law"], m)), "law")
    return doc
g("FG00_admissible_control", ("L2V4", "L3V1"), [], None, b_control)

l1g, build_errors = {}, {}
for fid, s in G.items():
    for lname in s["levels"]:
        name = f"{fid}_{lname}.xml"
        errs = write(s["builder"](fid, lname), name)
        if errs:
            build_errors[name] = errs
    l1g[fid] = dict(levels=s["levels"], hand=[list(x) for x in s["hand"]], engine_class=s["engine"],
                    expected_verdict="PASS")
ENGINE_REASON_CLASS = {
    "events": "G1", "rate/algebraic rules": "G2|G3", "conversion factors": "G4",
    "assignment rule on a dynamic species": "G5", "variable stoichiometry": "G6", "variable compartment": "G7",
    "MathML construct piecewise": "G8", "MathML construct delay": "G9", "MathML construct floor": "G10",
    "MathML construct ceiling": "G11", "MathML construct ceil": "G11", "MathML construct rateOf": "G12",
    "symbolic exponent without value": "G13", "dynamic species in an exponent": "G14",
    "reaction without kinetic law": "G15", "no active reactions": "G16"}

# --------------------------------------------------------------------------- 2b. domain-flag model (layer 1 and 3)
F11 = dict(comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0)}, params={"k0": 0.4, "Vm": 1.5, "K": 0.8},
           reactions={"r0": dict(P={"A": 1}, law="c1*k0"), "r1": dict(R={"A": 1}, law="c1*Vm*A/(K + A)")})
for lname in ("L2V4", "L3V1"):
    doc, m = base("F11_mm_cancel", lname, **F11)
    errs = write(doc, f"F11_mm_cancel_{lname}.xml")
    if errs:
        build_errors[f"F11_mm_cancel_{lname}.xml"] = errs
EXP["fixtures"]["F11_mm_cancel"] = dict(
    levels=["L2V4", "L3V1"], params=F11["params"], comps=F11["comps"], species=F11["species"], rules={}, ia={}, locals={},
    fixed=[], targeted=[{"A": 0.0}], times=[0.0],
    expected=dict(states=["A"], removed=[], rates={"r0": "c1*k0", "r1": "c1*Vm*A/(K+A)"}, ddt={"A": "(r0-r1)/c1"}))

# ----------------------------------------------------------------------------------------- 2c. Julia sources
SRC = {fn: open(os.path.join(V1, "files", fn)).read() for fn in ("FX1_S_abs.jl", "FX1_S_rel.jl", "FX1_S_panel.jl", "FX2_S_abs.jl")}
TAIL = "t0 = time()\nres = assess_identifiability(ode)\n"
NEW = {
 "FX3_S_abs.jl": "ode = @ODEmodel(\n    x_A'(t) = p_k0 - p_Vm*x_A(t)*(x_A(t) + 1)/((p_K + x_A(t))*(x_A(t) + 1)),\n    y1(t) = x_A(t)\n)\n" + TAIL,
}


def mutate(src, old, new):
    assert src.count(old) >= 1, old
    return src.replace(old, new)


A = SRC["FX1_S_abs.jl"]; R = SRC["FX1_S_rel.jl"]
NEW["FX1_S_abs_m12.jl"] = mutate(A, "res = assess_identifiability(ode)", "res = assess_identifiability(ode, known_ic = [x_A])")
NEW["FX1_S_rel_m13.jl"] = mutate(R, "y2(t) = c_B * x_B(t)", "y2(t) = c_A * x_B(t)")
NEW["FX1_S_abs_m14.jl"] = mutate(A, "y1(t) = x_A(t)", "y1(t) = c_A * x_A(t)")
NEW["FX1_S_abs_m15a.jl"] = mutate(A, "x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t)", "x_B'(t) = 2*p_k2*x_A(t)/5 - p_k1*x_B(t)")
NEW["FX1_S_abs_m15b.jl"] = mutate(A, "p_k2", "p_k1")
NEW["FX1_S_abs_m15c.jl"] = mutate(A, "p_k3", "11/10")
m15d = A
for old, new in (("p_k1", "p_alpha"), ("p_k2", "p_beta"), ("p_k3", "p_gamma"), ("x_A", "x_U"), ("x_B", "x_W")):
    m15d = m15d.replace(old, new)
NEW["FX1_S_abs_m15d.jl"] = m15d
for fn, text in NEW.items():
    open(os.path.join(FILES, fn), "w").write(text)


def mp(states, params, gains=()):
    return dict(states=[list(x) for x in states], parameters=[list(x) for x in params], gains=[list(x) for x in gains])
FX1S = [("A", "x_A"), ("B", "x_B")]; FX1P = [("k1", "p_k1"), ("k2", "p_k2"), ("k3", "p_k3")]
MAPS = {
 "FX1_S_abs.map.json": mp(FX1S, FX1P), "FX1_S_rel.map.json": mp(FX1S, FX1P, [("A", "c_A"), ("B", "c_B")]),
 "FX1_S_panel.map.json": mp(FX1S, FX1P, [("B", "c_B")]),
 "FX2_S_abs.map.json": mp(FX1S, [("k", "p_k"), ("r1::k", "p_r1__k")]),
 "FX3_S_abs.map.json": mp([("A", "x_A")], [("k0", "p_k0"), ("Vm", "p_Vm"), ("K", "p_K")]),
 "FX1_S_abs_m15d.map.json": mp([("A", "x_U"), ("B", "x_W")], [("k1", "p_alpha"), ("k2", "p_beta"), ("k3", "p_gamma")]),
 "FX1_S_abs_m15e.map.json": mp(FX1S, [("k1", "p_k1"), ("k2", "p_k1"), ("k3", "p_k3")]),
 "FX1_S_abs_m15f.map.json": mp(FX1S, [("k1", "p_k1"), ("k2", "p_k2")]),
}
for fn, m_ in MAPS.items():
    json.dump(m_, open(os.path.join(FILES, fn), "w"), indent=1, sort_keys=True)

PASS_ALL = {b: "PASS" for b in ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H")}
CASES = {   # every Julia case: source file, declared map, intended source for L3-A, model, scenario
 "FX1_S_abs": dict(file="FX1_S_abs.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs", expect=PASS_ALL),
 "FX1_S_rel": dict(file="FX1_S_rel.jl", map="FX1_S_rel.map.json", intended="FX1_S_rel.jl", model="F01_assembly_volume", scenario="S_rel", expect=PASS_ALL),
 "FX1_S_panel": dict(file="FX1_S_panel.jl", map="FX1_S_panel.map.json", intended="FX1_S_panel.jl", model="F01_assembly_volume", scenario="S_panel", panel=["A"], expect=PASS_ALL),
 "FX2_S_abs": dict(file="FX2_S_abs.jl", map="FX2_S_abs.map.json", intended="FX2_S_abs.jl", model="F08_local_shadow", scenario="S_abs", expect=PASS_ALL),
 "FX3_S_abs": dict(file="FX3_S_abs.jl", map="FX3_S_abs.map.json", intended="FX3_S_abs.jl", model="F11_mm_cancel", scenario="S_abs",
                   expect=PASS_ALL, domain_flags={"E-parser": {"x_A": "x_A + 1"}, "L3-D": {"x_A": "x_A + 1"}, "L3-E": {}}),
 "m12": dict(file="FX1_S_abs_m12.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m13": dict(file="FX1_S_rel_m13.jl", map="FX1_S_rel.map.json", intended="FX1_S_rel.jl", model="F01_assembly_volume", scenario="S_rel"),
 "m14": dict(file="FX1_S_abs_m14.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15a": dict(file="FX1_S_abs_m15a.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15b": dict(file="FX1_S_abs_m15b.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15c": dict(file="FX1_S_abs_m15c.jl", map="FX1_S_abs.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15d": dict(file="FX1_S_abs_m15d.jl", map="FX1_S_abs_m15d.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15e": dict(file="FX1_S_abs.jl", map="FX1_S_abs_m15e.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
 "m15f": dict(file="FX1_S_abs.jl", map="FX1_S_abs_m15f.map.json", intended="FX1_S_abs.jl", model="F01_assembly_volume", scenario="S_abs"),
}
JE = EXP["julia_expected"]
JE["FX3"] = dict(model="F11_mm_cancel", states=["A"], parameters=["k0", "Vm", "K"], rhs={"A": "((c1*k0) - (c1*Vm*A/(K+A)))/c1"}, known={"c1": "2"})

# ------------------------------------------------------------------------------- 2d. expectations changed by A2
X = EXP["fixtures"]
X["F03c_zero_size"]["expected"].update(
    blocks={"L1-A": "PARTIAL", "L1-C": "PARTIAL", "L1-D": "PARTIAL"},
    coverage=dict(readback_failed={"R1": 12, "R2": 12}, comparisons_formed={"L1-C": {"T~H": 12}, "L1-D": {}}),
    note_A2="Neither reference can hold a concentration in a compartment of size zero. Expected PARTIAL in L1-A, L1-C "
            "and L1-D at both levels, with the loss of coverage reported.")
ANALYTIC = {"FBD_basis": 1, "FIA1_sum": 1, "FIA2_certificate": 0, "FIA3_state": 0, "FIA4_chain_mixed": 1,
            "FIA5_value_setting": 1, "FIA5z_value_zero": 1, "FIA6_nonrational": 0, "FIA7_chain_elimination": 1}
for fid, a in ANALYTIC.items():
    X[fid]["expected"]["l2c"]["analytic_dimension"] = a
X["FIA6_nonrational"]["expected"]["l2c"]["analytic_argument"] = (
    "tangency to p2 = exp(p1) requires w2*p2 = exp(p1)*w1*p1, i.e. w2 = w1*p1 for every p1 > 0, hence w1 = w2 = 0")
X["FIA6_nonrational"]["expected"]["l2c"]["numerical_observation"] = "50-digit evaluation; never called an exact witness"
X["FIA5_value_setting"]["expected"]["l2c"]["variant_b"]["analytic_dimension"] = 0
ABSENT = {
 "F03b_zero_dimensional": {"c1": dict(absent=True, provision="K5", verdict="CONFORMING")},
 "F10_inactive_exponent": {n: dict(absent=True, provision="K3", verdict="CONFORMING") for n in ("Bd1", "Bd2", "k3")},
 "FIA4_chain_mixed": {"q": dict(absent=True, provision=None, verdict="UNDOCUMENTED")},
 "FIA7_chain_elimination": {"q": dict(absent=True, provision=None, verdict="UNDOCUMENTED")},
}
for fid, rows in ABSENT.items():
    man = X[fid]["expected"].setdefault("manifest", {})
    for n, r in rows.items():
        man.setdefault(n, {}).update(r)

json.dump(dict(fixtures=X, julia_cases=CASES, julia_expected=JE, l1g=l1g, engine_reason_class=ENGINE_REASON_CLASS),
          open(os.path.join(FILES, "expected_v2.json"), "w"), indent=1, sort_keys=True)

# --------------------------------------------------------------------------------------- 3. mutations and controls
M = lambda n, what, fixture, req, **kw: dict(n=n, what=what, fixture=fixture, required=req, **kw)
MUT = [
 M("1", "volume factor dropped on side T", "F01_assembly_volume", {"L1-D": "FAIL"}),
 M("2", "hasOnlySubstanceUnits flipped on side T", "F02_amount_species", {"L1-D": "FAIL"}),
 M("3", "boundary species made dynamic on side T", "F05_boundary_constant", {"L1-E": "FAIL"}),
 M("4", "assignment rule left unsubstituted on side T", "F06_assignment_rules", {"L1-B": "FAIL", "L1-C": "FAIL"}),
 M("5", "local and global parameter swapped on side T", "F08_local_shadow", {"L1-C": "FAIL"}),
 M("6", "stoichiometric sign flipped on side T", "F01_assembly_volume", {"L1-D": "FAIL"}),
 M("7", "time frozen at 0 on side T", "F09_time", {"L1-C": "FAIL"}),
 M("8", "stale assignment-rule value after a dependency changes, side T", "F06_assignment_rules", {"L1-B": "FAIL"}),
 M("9", "known compartment size made an unknown on side T", "F01_assembly_volume", {"manifest:c1": "INCONSISTENT"}),
 M("10", "unknown parameter fixed at its value on side T", "F01_assembly_volume", {"manifest:k1": "INCONSISTENT"}),
 M("11", "initial-assignment dependency removed from the SBML-side record", "FIA2_certificate", {"manifest:p2": "differs from the expected row"}),
 M("12", "initial condition declared known in the call line", "m12", {"L3-C": "PASS", "L3-H": "FAIL"}),
 M("13", "two independent output gains shared", "m13", {"L3-C": "PASS", "L3-G": "FAIL"}),
 M("14", "absolute output made relative", "m14", {"L3-C": "PASS", "L3-G": "FAIL"}),
 M("15a", "two parameters exchanged in one equation of the Julia source", "m15a",
   {"L3-A": "FAIL", "L3-C": "PASS", "L3-D": "PASS", "L3-E": "FAIL", "L3-F": "FAIL"}),
 M("15b", "two SBML identifiers written as one Julia symbol in the source", "m15b",
   {"L3-B": "FAIL", "L3-C": "PASS", "L3-D": "PASS", "L3-E": "FAIL", "manifest:k2": "INCONSISTENT"}),
 M("15c", "a parameter replaced by its numerical value in the Julia source", "m15c",
   {"L3-B": "FAIL", "L3-C": "PASS", "L3-D": "PASS", "L3-E": "FAIL", "manifest:k3": "INCONSISTENT"}),
 M("15d", "control: every symbol renamed one to one, with a declared map", "m15d",
   {"L3-A": "FAIL", "L3-B": "PASS", "L3-C": "PASS", "L3-D": "PASS", "L3-E": "PASS", "L3-F": "PASS", "L3-G": "PASS",
    "L3-H": "PASS", "manifest:any": "no INCONSISTENT"}),
 M("15e", "declared map sends two SBML parameters to one Julia symbol", "m15e", {"L3-B": "FAIL"}),
 M("15f", "a Julia symbol of the source missing from the declared map", "m15f", {"L3-B": "PARTIAL", "L3-E": "PARTIAL", "L3-F": "PARTIAL"}),
 M("16", "L2-C computed vector by vector", "FBD_basis", {"L2-C invariance": "invariance check fails"}),
 M("17", "side T reads the event fixture with its events removed", "FG01_event", {"L1-G": "FAIL"}),
]
CTRL = [
 M("C-O1a", "side T's rate of r1 forced to 0; references agree", "F01_assembly_volume",
   {"L1-C": "FAIL", "R1-R2 (L1-C)": "agree", "invariance of R1-R2": "unchanged"}),
 M("C-O1b", "R2's rate of r1 x (1 + 1e-4); T_r x 1e12", "F01_assembly_volume",
   {"L1-C": "UNRESOLVED", "R1-R2 (L1-C)": "disagree", "invariance of R1-R2": "unchanged"}),
 M("C-O1c", "limitation: side T's rate of r1 x (1 + 1e-4); T_r x 1e12", "F01_assembly_volume",
   {"L1-C": "PASS", "invariance of R1-R2": "unchanged"}),
 M("C-B1", "side T's double-precision rate of r1 x (1 + 5e-8); 50-digit evaluation untouched", "F01_assembly_volume",
   {"L1-C": "PASS", "L1-D": "PASS", "rounding labels in L1-C": ">= 1", "rounding labels in L1-D": ">= 1"}),
 M("C-B2", "side T's expression for r1 x (1 + 5e-8)", "F01_assembly_volume", {"L1-C": "FAIL", "L1-D": "FAIL"}),
 M("C-D1", "cancelled common factor in the Julia source", "FX3_S_abs",
   {"E-parser flag": "x_A + 1", "L3-D flag": "x_A + 1", "L3-E flag": "none"}),
]
json.dump(dict(mutations=MUT, controls=CTRL), open(os.path.join(FILES, "mutations_v2.json"), "w"), indent=1)
json.dump(build_errors, open(os.path.join(OUT, "build_errors.json"), "w"), indent=1)
print(len(os.listdir(FILES)), "files;", len(G), "L1-G fixtures;", len(NEW), "new Julia sources;", len(MAPS), "maps;",
      len(MUT), "mutations;", len(CTRL), "controls; build errors:", build_errors)
