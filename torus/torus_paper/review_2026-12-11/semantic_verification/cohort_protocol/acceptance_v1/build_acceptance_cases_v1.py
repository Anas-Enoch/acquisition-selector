#!/usr/bin/env python3
"""build_acceptance_cases_v1.py — writes the twelve small analytical cases of the wrapper acceptance expectations v1.

It uses libSBML only. It loads no TORUS engine, no reference simulator and no part of the frozen harness.
The functions `check`, `math` and `build` are copied unchanged from the frozen fixture builder
(fixture_qualification/fixtures/build_fixtures.py), so the files have the same form as fixture set v3.
Fixture set v3 is not touched: these files live in their own folder with their own manifest.

usage:  python3 build_acceptance_cases_v1.py OUT_DIR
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
KU = dict(  # dx/dt = -k*u*x
    comps=C1, species={"x": dict(comp="c1", conc=1.0)}, params={"k": 0.3, "u": 0.5},
    reactions={"r1": dict(R={"x": 1}, law="c1*k*u*x")})
KUP = dict(  # dx/dt = -k*u*x + p*(x^2 + 1)
    comps=C1, species={"x": dict(comp="c1", conc=1.0)}, params={"k": 0.3, "u": 0.5, "p": 0.2},
    reactions={"r1": dict(R={"x": 1}, law="c1*k*u*x"), "r2": dict(P={"x": 1}, law="c1*p*(x^2 + 1)")})
PP = dict(  # dx/dt = p1*x - p2*x
    comps=C1, species={"x": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "p2": 0.6},
    reactions={"r1": dict(P={"x": 1}, law="c1*p1*x"), "r2": dict(R={"x": 1}, law="c1*p2*x")})


def case(base, ia):
    d = json.loads(json.dumps(base)); d["ia"] = ia; return d


CASES = {
    "NC01_cancelled_factor_restricting": case(MOD, {"p2": "p1*(p1 - 1)/(p1 - 1)"}),
    "NC02_cancelled_factor_no_real_zero": case(MOD, {"p2": "p1*(p1^2 + 1)/(p1^2 + 1)"}),
    "NC03_nested_denominator_harmless": case(MOD, {"p2": "1/(1/p1)"}),
    "NC04_nested_denominator_restricting": case(MOD, {"p2": "1/(1/(p1 - 1)) + 1"}),
    "NC05_identically_zero_expression": case(MOD, {"p2": "p1 - p1"}),
    "NC06_target_from_initial_state": case(ONE, {"p1": "x1"}),
    "NC07_observation_restricted": case(KU, {"k": "2*x"}),
    "NC08_witness_closure": case(ONE, {"p1": "exp(k1)"}),
    "NC09_new_symmetry_zero_target": case(KUP, {"p": "0*c1"}),
    "NC10_new_symmetry_dependency": case(PP, {"p2": "p1"}),
    "NC11_mixed_rational_nonrational": case(MOD3, {"p2": "2*p1", "p3": "exp(p1)"}),
    "NC12_value_setting_with_restriction": case(MOD, {"p2": "3*(p1 - 1)/(p1 - 1)"}),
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
