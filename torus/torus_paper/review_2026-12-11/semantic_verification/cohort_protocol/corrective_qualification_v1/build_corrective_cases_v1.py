#!/usr/bin/env python3
"""build_corrective_cases_v1.py — writes the targeted cases of the corrective qualification for wrapper v0.3 (owner ruling D2
of 2026-12-12: known-target assignments, exact numerical literals), each at SBML Level 2 Version 4 and Level 3 Version 1.

It uses libSBML only. It loads no TORUS engine, no reference simulator, no part of the frozen harness and no wrapper.
`check`, `math` and `build` are those of build_branch_cases_v1.py, unchanged. One case (C2g) needs a literal with more
significant digits than a double holds; libSBML cannot write it, so its text is put into the written file afterwards by
one exact string replacement, recorded in BUILD_REPORT.json.

usage:  python3 build_corrective_cases_v1.py OUT_DIR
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
EXPN = dict(  # dx1/dt = p1 - k1*x1^n ; n is a parameter in an exponent, which TORUS fixes at its value
    comps=C1, species={"x1": dict(comp="c1", conc=1.0)}, params={"p1": 2.0, "k1": 0.5, "n": 2.0},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1^n")})
EXPN2 = dict(  # module 1 as EXPN, module 2: dx2/dt = p2 - k2*x2 ; compartment size 0.5
    comps={"c1": dict(size=0.5)}, species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0)},
    params={"p1": 2.0, "k1": 0.5, "n": 2.0, "p2": 0.6, "k2": 0.7},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1^n"),
               "r3": dict(P={"x2": 1}, law="c1*p2"), "r4": dict(R={"x2": 1}, law="c1*k2*x2")})


def case(base, ia, **extra):
    d = json.loads(json.dumps(base)); d["ia"] = ia
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(d.get(k), dict):
            d[k].update(v)
        else:
            d[k] = v
    return d


LONG = "0.1000000000000000000001"          # 22 significant digits: a double holds 0.1 for it
PLACEHOLDER = "0.4375"                      # exactly representable, written by libSBML and then replaced by LONG in the file
CASES = {
    # C1  assignments that target a known quantity
    "C1a_known_exponent_dependency_target": case(EXPN, {"n": "p1"}),
    "C1b_known_compartment_dependency_target": case(ONE, {"c1": "2*p1"}),
    "C1c_known_quantities_as_arguments": case(EXPN2, {"p2": "4*n*c1*p1"}),
    "C1d_known_compartment_value_set_target": case(MOD, {"c1": "3", "p2": "(c1 - 3)*p1"}),
    # C2  exact numerical literals
    "C2a_decimal_cancellation_to_zero": case(MOD, {"p2": "p1 + (0.1 + 0.2 - 0.3)"}),
    "C2b_decimal_zero_denominator": case(MOD, {"p2": "p1*(0.1 + 0.2 - 0.3)/(0.1 + 0.2 - 0.3)"}),
    "C2c_scientific_notation_and_coefficient": case(MOD, {"p1": "1e-1", "p2": "3*p1 - 0.3"}),
    "C2d_W2_rational_decimal_argument": case(EXP1, {"p2": "exp(0.5*p1)"}),
    "C2e_W2_irrational_argument": case(EXP1, {"p2": "exp(pi*p1)"}),
    "C2f_literal_without_exact_value": case(MOD, {"p2": "p1 + NaN"}),
    "C2g_literal_longer_than_a_double": case(MOD, {"p2": "p1 + (%s - 0.1)" % PLACEHOLDER}),
}
TEXT_EDITS = {"C2g_literal_longer_than_a_double": (PLACEHOLDER, LONG)}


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
        edit = TEXT_EDITS.get(fid)
        if edit:
            assert text.count(edit[0]) == 1, (fid, text.count(edit[0]))
            text = text.replace(edit[0], edit[1])
        path = os.path.join(OUT, f"{fid}_{lname}.xml")
        open(path, "w").write(text)
        doc = libsbml.readSBMLFromString(text)
        doc.setConsistencyChecks(libsbml.LIBSBML_CAT_UNITS_CONSISTENCY, False)
        doc.checkConsistency()
        errs = [doc.getError(i) for i in range(doc.getNumErrors())]
        bad = [f"{e.getErrorId()} {e.getShortMessage()}" for e in errs if e.getSeverity() >= libsbml.LIBSBML_SEV_ERROR]
        ia = {a.getSymbol(): libsbml.formulaToL3String(a.getMath()) for a in doc.getModel().getListOfInitialAssignments()}
        report[f"{fid}_{lname}"] = dict(errors=bad, warnings=sum(e.getSeverity() == libsbml.LIBSBML_SEV_WARNING for e in errs),
                                        initial_assignments_read_back=ia, text_edit_after_writing=list(TEXT_EDITS[fid]) if fid in TEXT_EDITS else None)
json.dump(dict(libsbml=libsbml.getLibSBMLDottedVersion(), cases=report), open(os.path.join(OUT, "BUILD_REPORT.json"), "w"), indent=1, sort_keys=True)
print(len(CASES), "cases,", len(report), "files; files with libSBML errors:", sum(bool(r["errors"]) for r in report.values()))
for k, r in report.items():
    if k.endswith("L3V1"):
        print(k, r["initial_assignments_read_back"], r["errors"])
