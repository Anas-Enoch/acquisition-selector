#!/usr/bin/env python3
"""Fixtures for the CA-1 guard tests (engine v4.5). Writes TOY_F.xml, TOY_G.xml and TOY_F_IA.xml into the given folder.
TOY_F   : X on both sides of RF with decimals that cancel exactly but not in floating point (0.1 + 0.2 against 0.3).
TOY_G   : the reverse: reactant 1 X, products 1e-17 X then 1 X; the float sum is 0, the exact sum is not.
TOY_F_IA: TOY_F plus a reaction whose species reference is set by an initial assignment (SBML Level 3).
Each has two further reactions (-> X, X ->) so that the model is analysed."""
import sys, libsbml
out = sys.argv[1]


def build(mid, level, version, special, ia=False):
    doc = libsbml.SBMLDocument(level, version); m = doc.createModel(); m.setId(mid)
    c = m.createCompartment(); c.setId("cell"); c.setSize(1.0); c.setConstant(True)
    s = m.createSpecies(); s.setId("X"); s.setCompartment("cell"); s.setInitialConcentration(0.7)
    s.setHasOnlySubstanceUnits(False); s.setBoundaryCondition(False); s.setConstant(False)
    for pid, v in (("k1", 2.0), ("k2", 3.0), ("k3", 5.0), ("k4", 7.0)):
        p = m.createParameter(); p.setId(pid); p.setValue(v); p.setConstant(True)

    def rxn(rid, reac, prod, law, ref_id=None):
        r = m.createReaction(); r.setId(rid); r.setReversible(False)
        if level >= 3:
            r.setFast(False)
        for st in reac:
            x = r.createReactant(); x.setSpecies("X"); x.setStoichiometry(st)
            if level >= 3:
                x.setConstant(True)
            if ref_id:
                x.setId(ref_id)
        for st in prod:
            x = r.createProduct(); x.setSpecies("X"); x.setStoichiometry(st)
            if level >= 3:
                x.setConstant(True)
        kl = r.createKineticLaw(); ast = libsbml.parseL3Formula(law); assert ast is not None; kl.setMath(ast)

    rxn(*special)
    rxn("R1", [], [1.0], "k1")
    rxn("R2", [1.0], [], "k2*X")
    if ia:
        rxn("R4", [2.0], [], "k4*X", ref_id="sr_ia")
        a = m.createInitialAssignment(); a.setSymbol("sr_ia"); a.setMath(libsbml.parseL3Formula("3"))
    libsbml.writeSBMLToFile(doc, f"{out}/{mid}.xml")


build("TOY_F", 2, 4, ("RF", [0.1, 0.2], [0.3], "k3*X"))
build("TOY_G", 2, 4, ("RG", [1.0], [1e-17, 1.0], "k3*X"))
build("TOY_F_IA", 3, 1, ("RF", [0.1, 0.2], [0.3], "k3*X"), ia=True)
print("written")
