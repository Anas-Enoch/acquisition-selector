#!/usr/bin/env python3
"""Probe, informative only (addendum A1 to safeguard clarification S1). Two files, built with libSBML from frozen corrective
cases (Level 3 Version 1), and the result of unchanged wrapper v0.2 (hash checked) and of the frozen L2-C block on each.
 B. PROBE_known_compartment_defined_by_rule: case C2a with a second compartment c2 (size attribute 1, not constant, in no
    rate law), the assignment rule c2 = 3*p1, and the initial assignment p2 := c2. Truth: p2 = 3*p1, dimension 1.
 C. PROBE_compartment_without_size_as_target: case C1b (c1 := 2*p1) with the size attribute of c1 removed. The engine holds
    every compartment fixed, with or without a size attribute. Truth as in C1b: within [0, 1]; 0 with c1 held.
It runs no wrapper v0.3. usage: probe_known_variants.py OUT_DIR"""
import hashlib, importlib.util, json, os, sys
sys.path.insert(0, "/home/claude/semver/v3/harness")
V02 = "/home/claude/semver/cohort_wrapper_v0.2"
sys.path.insert(0, V02)
import libsbml
import sv_core as sv
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CQ = "/mnt/user-data/outputs/torus_cohort_protocol/corrective_qualification_v1/cases"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
assert sha(f"{V02}/cw_endpoint.py") == "5f84cd534dd7a10debb7fbcd1278995d5652db5024d2a1ce85605e3e480e4ab7"
OKS = libsbml.LIBSBML_OPERATION_SUCCESS
# ---- B
doc = libsbml.readSBML(f"{CQ}/C2a_decimal_cancellation_to_zero_L3V1.xml"); m = doc.getModel(); m.setId("PROBE_known_compartment_defined_by_rule")
c2 = m.createCompartment(); c2.setId("c2"); c2.setSize(1.0); c2.setConstant(False); c2.setSpatialDimensions(3.0)
r = m.createAssignmentRule(); r.setVariable("c2"); assert r.setMath(libsbml.parseL3Formula("3 * p1")) == OKS
ia = m.getInitialAssignment(0); assert ia.getSymbol() == "p2" and ia.setMath(libsbml.parseL3Formula("c2")) == OKS
fB = f"{OUT}/PROBE_known_compartment_defined_by_rule_L3V1.xml"; assert libsbml.writeSBMLToFile(doc, fB)
# ---- C
doc = libsbml.readSBML(f"{CQ}/C1b_known_compartment_dependency_target_L3V1.xml"); m = doc.getModel(); m.setId("PROBE_compartment_without_size_as_target")
c1 = m.getCompartment("c1"); assert c1.unsetSize() == OKS and not c1.isSetSize()
fC = f"{OUT}/PROBE_compartment_without_size_as_target_L3V1.xml"; assert libsbml.writeSBMLToFile(doc, fC)
import cw_endpoint as ce
assert ce.__file__.startswith(V02)
spec = importlib.util.spec_from_file_location("exact_census_pk", "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
out = dict(what=__doc__, files={}, wrapper_v0_2={}, complete_outputs={})
for f in (fB, fC):
    d = libsbml.readSBML(f)
    out["files"][os.path.basename(f)] = dict(sha256=sha(f), libsbml_errors=d.getNumErrors(libsbml.LIBSBML_SEV_ERROR),
                                             consistency_errors=[d.getError(i).getShortMessage() for i in range(d.getNumErrors()) if d.getError(i).getSeverity() >= libsbml.LIBSBML_SEV_ERROR])
for k, (p, h) in ENG.items():
    E = sv.load_engine(p, h, f"torus_engine_pk{k.replace('.', '')}")
    for f in (fB, fC):
        for c in ("a", "b"):
            key = f"{os.path.basename(f)}|{k}|{c}"
            try:
                o = json.loads(json.dumps(ce.endpoint(E, X, f, c), default=str))
                out["complete_outputs"][key] = o
                out["wrapper_v0_2"][key] = dict(status=o["status"], reason=o["reason"], dim_h=o["dim_h"], joint_domain=o["joint_domain"], g=o["g"], in_scope=o["in_scope"],
                                                branches=o["branches"], assignments=[(a["target"], a["after_elimination_and_constants"], a["content"]) for a in o["assignments"]],
                                                frozen_l2c=o.get("frozen_l2c", o.get("frozen_l2c_error")))
            except Exception as e:
                out["wrapper_v0_2"][key] = dict(error=f"{type(e).__name__}: {e}"[:300])
json.dump(out, open(f"{OUT}/probe_output_known_variants.json", "w"), indent=1)
print(json.dumps(out["files"]))
for k, v in out["wrapper_v0_2"].items():
    print(k, "|", {x: y for x, y in v.items() if x not in ("g",)}, "| dim g", len(v.get("g", [])))
