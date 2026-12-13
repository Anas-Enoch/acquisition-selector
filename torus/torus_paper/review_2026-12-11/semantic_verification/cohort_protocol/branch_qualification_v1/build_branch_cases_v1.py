#!/usr/bin/env python3
"""build_branch_cases_v1.py — writes the sixteen targeted cases of the branch qualification (owner directive of 2026-12-12,
"Final Targeted Branch Qualification"), each at SBML Level 2 Version 4 and Level 3 Version 1.

It uses libSBML only. It loads no TORUS engine, no reference simulator, no part of the frozen harness and no wrapper.
The functions `check`, `math` and `build` are those of build_acceptance_cases_v1.py; `build` has one addition, function
definitions (needed by case B2b). The bases MOD, ONE and MOD3 are copied unchanged from that file.

usage:  python3 build_branch_cases_v1.py OUT_DIR
"""
import json, os, sys
import libsbml

OUT = sys.argv[1]
LEVELS = {"L2V4": (2, 4), "L3V1": (3, 1)}
C1 = {"c1": dict(size=1.0)}

MOD = dict(  # dx1/dt = p1 - k1*x1, dx2/dt = p2 - k2*x2   (as in fixture set v3)
    comps=C1, species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0)},
    params={"p1": 0.3, "k1": 0.5, "p2": 0.6, "k2": 0.7},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1"),
               "r3": dict(P={"x2": 1}, law="c1*p2"), "r4": dict(R={"x2": 1}, law="c1*k2*x2")})
ONE = dict(  # dx1/dt = p1 - k1*x1   (as in fixture set v3)
    comps=C1, species={"x1": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "k1": 0.5},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1")})
MOD3 = dict(  # three independent modules
    comps=C1, species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0), "x3": dict(comp="c1", conc=1.5)},
    params={"p1": 0.3, "k1": 0.5, "p2": 0.6, "k2": 0.7, "p3": 0.4, "k3": 0.9},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1"),
               "r3": dict(P={"x2": 1}, law="c1*p2"), "r4": dict(R={"x2": 1}, law="c1*k2*x2"),
               "r5": dict(P={"x3": 1}, law="c1*p3"), "r6": dict(R={"x3": 1}, law="c1*k3*x3")})
EXP1 = dict(  # dx/dt = -p1*p2*x
    comps=C1, species={"x": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "p2": 0.6},
    reactions={"r1": dict(R={"x": 1}, law="c1*p1*p2*x")})
EXP2 = dict(  # dx1/dt = -p1*p2*x1, dx2/dt = -p3*p4*x2
    comps=C1, species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0)},
    params={"p1": 0.3, "p2": 0.6, "p3": 0.4, "p4": 0.8},
    reactions={"r1": dict(R={"x1": 1}, law="c1*p1*p2*x1"), "r2": dict(R={"x2": 1}, law="c1*p3*p4*x2")})
LOC = dict(  # dx_i/dt = k - d_i*x_i for i = 1, 2, 3; in r1 and r2 the symbol k is a reaction-local parameter, in r3 it is the global k
    comps=C1, species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0), "x3": dict(comp="c1", conc=1.5)},
    params={"k": 0.4, "d1": 0.5, "d2": 0.7, "d3": 0.9},
    reactions={"r1": dict(P={"x1": 1}, law="c1*k", local={"k": 0.3}), "r1d": dict(R={"x1": 1}, law="c1*d1*x1"),
               "r2": dict(P={"x2": 1}, law="c1*k", local={"k": 0.6}), "r2d": dict(R={"x2": 1}, law="c1*d2*x2"),
               "r3": dict(P={"x3": 1}, law="c1*k"), "r3d": dict(R={"x3": 1}, law="c1*d3*x3")})
LOCX = json.loads(json.dumps(LOC))  # the same, with a fourth module whose production parameter is the GLOBAL parameter named r1__k
LOCX["species"]["x4"] = dict(comp="c1", conc=1.2); LOCX["params"]["r1__k"] = 0.2; LOCX["params"]["d4"] = 0.8
LOCX["reactions"]["r4"] = dict(P={"x4": 1}, law="c1*r1__k"); LOCX["reactions"]["r4d"] = dict(R={"x4": 1}, law="c1*d4*x4")


def case(base, ia, **extra):
    d = json.loads(json.dumps(base)); d["ia"] = ia
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(d.get(k), dict):
            d[k].update(v)
        else:
            d[k] = v
    return d


CASES = {
    # B1  remaining auxiliary quantities
    "B1a_auxiliary_free": case(ONE, {"p1": "2*q"}, params={"q": 3.0}),
    "B1b_auxiliary_fixed_by_assignment": case(ONE, {"q": "3", "p1": "2*q"}, params={"q": 0.5}),
    "B1c_auxiliary_unresolved": case(ONE, {"p1": "2*s0"}, species={"s0": dict(comp="c1", conc=3.0, boundary=True, constant=True)}),
    # B2  rule-defined symbols and function calls
    "B2a_rule_defined_symbol": case(MOD, {"p2": "3*r"}, params={"r": dict(value=1.0, constant=False)}, rules={"r": "2*k1"}),
    "B2b_function_call": case(MOD, {"p2": "f(p1)"}, functions={"f": "lambda(a, 2*a)"}),
    # B3  empty admissible domain
    "B3a_identically_zero_restriction": case(MOD, {"p2": "p1/(p1 - p1)"}),
    # B4  exponential term inside a denominator
    "B4a_exp_denominator_retained_direction": case(MOD3, {"p2": "p3/(exp(p1) + 1)"}),
    "B4b_exp_denominator_binding_restriction": case(MOD3, {"p2": "p3*(exp(p1) - p3)/(exp(p1) - p3)"}),
    # B5  local parameter identity
    "B5a_local_parameters_shared_name": case(LOC, {"k": "2*d3"}),
    "B5b_local_parameter_collision": case(LOCX, {"r1__k": "2*d4"}),
    # B6  fixed-target substitution
    "B6a_fixed_target_downstream": case(MOD, {"p1": "3", "p2": "2*p1"}),
    "B6b_fixed_target_chain": case(MOD3, {"p1": "3", "p2": "2*p1", "p3": "p2 + p1"}),
    "B6c_fixed_target_denominator": case(MOD, {"p1": "1", "p2": "1/(p1 - 1)"}),
    "B6d_fixed_zero_target_downstream": case(MOD, {"p1": "0", "p2": "2*p1"}),
    # B7  witness inside the restricted algebra of absolute observations
    "B7a_restricted_cap_with_closure": case(EXP1, {"p2": "exp(p1)"}),
    "B7b_restricted_cap_without_closure": case(EXP2, {"p2": "exp(p1)", "p4": "exp(p3)"}),
}


def check(code, what):
    if code is None or (isinstance(code, int) and not code == libsbml.LIBSBML_OPERATION_SUCCESS):
        raise RuntimeError(f"libsbml failed: {what} ({code})")


def math(s):
    ast = libsbml.parseL3Formula(s)
    if ast is None:
        raise RuntimeError(f"cannot parse {s}: {libsbml.getLastParseL3Error()}")
    return ast


def build(fid, spec, lname):
    level, version = LEVELS[lname]
    doc = libsbml.SBMLDocument(level, version); m = doc.createModel(); check(m.setId(fid), "model id")
    for cid, c in spec["comps"].items():
        k = m.createCompartment(); check(k.setId(cid), "comp"); k.setConstant(True)
        dim = c.get("dim", 3)
        check(k.setSpatialDimensions(dim), "dim")
        if "size" in c:
            check(k.setSize(c["size"]), "size")
    for sid, s in spec["species"].items():
        x = m.createSpecies(); check(x.setId(sid), "species"); check(x.setCompartment(s["comp"]), "comp of species")
        x.setHasOnlySubstanceUnits(bool(s.get("hosu", False))); x.setBoundaryCondition(bool(s.get("boundary", False)))
        x.setConstant(bool(s.get("constant", False)))
        if "amount" in s:
            check(x.setInitialAmount(s["amount"]), "amount")
        else:
            check(x.setInitialConcentration(s["conc"]), "conc")
    for pid, p in spec["params"].items():
        p = p if isinstance(p, dict) else dict(value=p)
        q = m.createParameter(); check(q.setId(pid), "param"); check(q.setValue(p["value"]), "value")
        q.setConstant(bool(p.get("constant", True)))
    for fid_, f in spec.get("functions", {}).items():
        fd = m.createFunctionDefinition(); check(fd.setId(fid_), "function"); check(fd.setMath(math(f)), "function math")
    for target, f in spec.get("rules", {}).items():
        r = m.createAssignmentRule(); check(r.setVariable(target), "rule"); check(r.setMath(math(f)), "rule math")
    for target, f in spec.get("ia", {}).items():
        r = m.createInitialAssignment(); check(r.setSymbol(target), "ia"); check(r.setMath(math(f)), "ia math")
    for rid, r in spec["reactions"].items():
        x = m.createReaction(); check(x.setId(rid), "reaction"); x.setReversible(False)
        if level == 3:
            x.setFast(False)
        for sid, n in r.get("R", {}).items():
            sr = x.createReactant(); check(sr.setSpecies(sid), "reactant"); check(sr.setStoichiometry(float(n)), "stoich")
            if level == 3:
                sr.setConstant(True)
        for sid, n in r.get("P", {}).items():
            sr = x.createProduct(); check(sr.setSpecies(sid), "product"); check(sr.setStoichiometry(float(n)), "stoich")
            if level == 3:
                sr.setConstant(True)
        for sid in r.get("M", []):
            mr = x.createModifier(); check(mr.setSpecies(sid), "modifier")
        kl = x.createKineticLaw(); check(kl.setMath(math(r["law"])), "law")
        for lid, v in r.get("local", {}).items():
            lp = kl.createLocalParameter() if level == 3 else kl.createParameter()
            check(lp.setId(lid), "local"); check(lp.setValue(v), "local value")
    return libsbml.writeSBMLToString(doc)


os.makedirs(OUT, exist_ok=True)
report = {}
for fid, spec in CASES.items():
    for lname in LEVELS:
        text = build(fid, spec, lname)
        path = os.path.join(OUT, f"{fid}_{lname}.xml")
        open(path, "w").write(text)
        doc = libsbml.readSBMLFromString(text)
        doc.setConsistencyChecks(libsbml.LIBSBML_CAT_UNITS_CONSISTENCY, False)
        doc.checkConsistency()
        errs = [doc.getError(i) for i in range(doc.getNumErrors())]
        bad = [f"{e.getErrorId()} {e.getShortMessage()}" for e in errs if e.getSeverity() >= libsbml.LIBSBML_SEV_ERROR]
        ia = {a.getSymbol(): libsbml.formulaToL3String(a.getMath()) for a in doc.getModel().getListOfInitialAssignments()}
        report[f"{fid}_{lname}"] = dict(errors=bad, warnings=sum(e.getSeverity() == libsbml.LIBSBML_SEV_WARNING for e in errs),
                                        initial_assignments_read_back=ia)
json.dump(dict(libsbml=libsbml.getLibSBMLDottedVersion(), cases=report), open(os.path.join(OUT, "BUILD_REPORT.json"), "w"), indent=1, sort_keys=True)
print(len(CASES), "cases,", len(report), "files; files with libSBML errors:", sum(bool(r["errors"]) for r in report.values()))
for k, r in report.items():
    if k.endswith("L3V1"):
        print(k, r["initial_assignments_read_back"], r["errors"])
