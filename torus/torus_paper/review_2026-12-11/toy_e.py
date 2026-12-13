"""TOY_E: the second-round review's example. Two reactions X -> Y with the same net rate law kf*X - kb*Y.
N = [[-1,-1],[1,1]], ker N = {(a,-a)}: neither reaction is blocked by stoichiometry, but v1 = v2 and v1 + v2 = 0 force both to 0."""
import os, sys
import numpy as np, sympy as sp, libsbml
PROBE = "/home/claude/torus_review_check/probe"
sys.path.insert(0, PROBE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steady_probe as P, kinetic_linear_probe as K
epath, cache = sys.argv[1], sys.argv[2]
doc = libsbml.SBMLDocument(2, 4); m = doc.createModel(); m.setId("TOY_E")
c = m.createCompartment(); c.setId("cell"); c.setSize(1.0)
for sid, v in (("X", 0.7), ("Y", 1.3)):
    s = m.createSpecies(); s.setId(sid); s.setCompartment("cell"); s.setInitialConcentration(v)
for pid, v in (("kf", 2.0), ("kb", 3.0)):
    p = m.createParameter(); p.setId(pid); p.setValue(v)
for rid in ("R1", "R2"):
    r = m.createReaction(); r.setId(rid); r.setReversible(False)
    a = r.createReactant(); a.setSpecies("X"); a.setStoichiometry(1)
    b = r.createProduct(); b.setSpecies("Y"); b.setStoichiometry(1)
    r.createKineticLaw().setMath(libsbml.parseL3Formula("kf*X - kb*Y"))
path = os.path.join(cache, "TOY_E.xml"); libsbml.writeSBMLToFile(doc, path)
E = P.engine(epath)
r = E.analyze(path, np.random.default_rng(1))["steady"]
print("engine v4.4, steady:", {k: r[k] for k in ("dim_g", "param_acting_dim", "param_dim_after_all_abs_conc", "param_dim_after_all_conc_and_flux")},
      "| greedy panel with fluxes:", r.get("param_selection_conc_flux", {}).get("greedy_set"))
md = E.load(path); E.fix_exponents(md); st = P.structure(md)
print("blocked by stoichiometry alone (probe 1):", [md['rxns'][k]['id'] for k in st['blocked']])
info, rel, _, _ = K.find_relations(E, md, [1])
b2 = K.blocked_with(st, rel, len(md['rxns']))
print("linear relations among rate laws:", info['relations'], "| blocked once they are imposed (probe 2):", [md['rxns'][k]['id'] for k in b2])
print("recount:", K.torus_floors(E, md, st, set(b2)))
X, Y, kf, kb, lam = sp.symbols("X Y kf kb lam", positive=True)
v = kf * X - kb * Y; ss = {Y: kf * X / kb}
T = {kf: lam * kf, kb: lam * kb}
print("exact: rate at a steady state", sp.simplify(v.subs(ss)), "| after (kf,kb) -> lam*(kf,kb):", sp.simplify(v.subs(T, simultaneous=True).subs(ss)),
      "| dX/dt after:", sp.simplify((-2 * v).subs(T, simultaneous=True).subs(ss)), "| X and Y unchanged (weights 0)")
