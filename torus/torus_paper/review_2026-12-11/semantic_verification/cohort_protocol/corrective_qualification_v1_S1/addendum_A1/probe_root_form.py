#!/usr/bin/env python3
"""Probe, informative only (addendum A1 to safeguard clarification S1). One file, built with libSBML from the frozen case
C2a (Level 3 Version 1) by replacing the mathematics of its one initial assignment with root(1, p1), the first root of p1,
which is p1. It records (1) what libSBML prints and how sympy reads it, (2) the result of unchanged wrapper v0.2, hash
checked, and of the frozen L2-C block. It runs no wrapper v0.3. usage: probe_root_form.py OUT_DIR"""
import hashlib, importlib.util, json, os, sys
sys.path.insert(0, "/home/claude/semver/v3/harness")
V02 = "/home/claude/semver/cohort_wrapper_v0.2"
sys.path.insert(0, V02)
import libsbml, sympy as sp
import sv_core as sv
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SRC = "/mnt/user-data/outputs/torus_cohort_protocol/corrective_qualification_v1/cases/C2a_decimal_cancellation_to_zero_L3V1.xml"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
assert sha(f"{V02}/cw_endpoint.py") == "5f84cd534dd7a10debb7fbcd1278995d5652db5024d2a1ce85605e3e480e4ab7"
doc = libsbml.readSBML(SRC); m = doc.getModel(); m.setId("PROBE_root_degree_one")
ia = m.getInitialAssignment(0); assert ia.getSymbol() == "p2"
assert ia.setMath(libsbml.parseL3Formula("root(1, p1)")) == libsbml.LIBSBML_OPERATION_SUCCESS
dst = f"{OUT}/PROBE_root_degree_one_L3V1.xml"
assert libsbml.writeSBMLToFile(doc, dst)
d2 = libsbml.readSBML(dst); errors = d2.getNumErrors(libsbml.LIBSBML_SEV_ERROR)
txt = libsbml.formulaToL3String(d2.getModel().getInitialAssignment(0).getMath())
p1 = sp.Symbol("p1", positive=True)
read = sp.sympify(txt.replace("^", "**"), locals={"p1": p1})
import cw_endpoint as ce
assert ce.__file__.startswith(V02)
spec = importlib.util.spec_from_file_location("exact_census_pr", "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
res = {}
for k, (p, h) in ENG.items():
    E = sv.load_engine(p, h, f"torus_engine_pf{k.replace('.', '')}")
    for c in ("a", "b"):
        o = json.loads(json.dumps(ce.endpoint(E, X, dst, c), default=str))
        res[f"{k}|{c}"] = o
out = dict(what=__doc__, file=os.path.basename(dst), file_sha256=sha(dst), libsbml_errors=errors, mathml=libsbml.writeMathMLToString(d2.getModel().getInitialAssignment(0).getMath()),
           libsbml_prints=txt, sympy_reads=str(read), truth="root(1, p1) is p1: the assignment is the dependency p2 = p1; g = span(m1, m2); h = span(m1 + m2), dimension 1, under both contracts",
           wrapper_v0_2={k: dict(status=o["status"], reason=o["reason"], dim_h=o["dim_h"], joint_domain=o["joint_domain"], in_scope=o["in_scope"],
                                 assignment=o["assignments"][0]["after_elimination_and_constants"], content=o["assignments"][0]["content"],
                                 frozen_l2c=o.get("frozen_l2c", o.get("frozen_l2c_error"))) for k, o in res.items()}, complete_outputs=res)
json.dump(out, open(f"{OUT}/probe_output.json", "w"), indent=1)
print("libSBML errors:", errors, "| prints:", txt, "| sympy reads:", read)
for k, v in out["wrapper_v0_2"].items():
    print(k, v)
print(sha(dst))
