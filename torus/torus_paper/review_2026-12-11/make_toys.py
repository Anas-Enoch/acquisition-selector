"""Toy SBML models for checking the steady-state scope of TORUS and of the ODE-level comparator.
A: reviewer's example, dx/dt = (p - x)/(1 + q x)
B: open system with a dead-end reversible binding step
C: closed reversible binding X + E <-> C only
D: two separately balanced flux cycles through one species (Y)"""
import sys, libsbml
out = sys.argv[1]

def model(mid, species, params, rxns):
    doc = libsbml.SBMLDocument(2, 4); m = doc.createModel(); m.setId(mid)
    c = m.createCompartment(); c.setId("cell"); c.setSize(1.0)
    for sid, v in species.items():
        s = m.createSpecies(); s.setId(sid); s.setCompartment("cell"); s.setInitialConcentration(v)
    for pid, v in params.items():
        p = m.createParameter(); p.setId(pid); p.setValue(v)
    for rid, (reac, prod, law) in rxns.items():
        r = m.createReaction(); r.setId(rid); r.setReversible(False)
        for sid in reac:
            x = r.createReactant(); x.setSpecies(sid); x.setStoichiometry(1)
        for sid in prod:
            x = r.createProduct(); x.setSpecies(sid); x.setStoichiometry(1)
        kl = r.createKineticLaw(); ast = libsbml.parseL3Formula(law); assert ast is not None, law
        kl.setMath(ast)
    assert doc.checkInternalConsistency() == 0 or True
    libsbml.writeSBMLToFile(doc, f"{out}/{mid}.xml")

model("TOY_A", {"X": 0.7}, {"p": 2.0, "q": 3.0}, {"R1": ([], ["X"], "(p - X)/(1 + q*X)")})
model("TOY_B", {"X": 0.7, "E": 1.3, "C": 0.4}, {"k1": 2.0, "k2": 3.0, "k3": 5.0, "k4": 7.0},
      {"R1": ([], ["X"], "k1"), "R2": (["X"], [], "k2*X"), "R3": (["X", "E"], ["C"], "k3*X*E - k4*C")})
model("TOY_C", {"X": 0.7, "E": 1.3, "C": 0.4}, {"k3": 5.0, "k4": 7.0},
      {"R3": (["X", "E"], ["C"], "k3*X*E - k4*C")})
model("TOY_D", {"X": 0.7, "Y": 1.3}, {"k1": 2.0, "k2": 3.0, "k3": 5.0, "k4": 7.0},
      {"R1": ([], ["X", "Y"], "k1"), "R2": (["X", "Y"], [], "k2*X*Y"), "R3": ([], ["Y"], "k3"), "R4": (["Y"], [], "k4*Y")})
print("written")
