"""BIOMD 150 read straight from the SBML file, without the TORUS engine: species flags and reactant/product lists from
the XML text (ElementTree), kinetic laws as libSBML's own infix rendering of the MathML, local parameters, compartments,
and whether the file has rules, events or function definitions."""
import sys, xml.etree.ElementTree as ET, libsbml
path = sys.argv[1]
loc = lambda t: t.rsplit("}", 1)[-1]
model = next(e for e in ET.parse(path).getroot() if loc(e.tag) == "model")
for ch in model:
    tag = loc(ch.tag)
    if tag == "listOfCompartments":
        print("compartments:", [(c.attrib["id"], c.attrib.get("size")) for c in ch])
    elif tag == "listOfSpecies":
        for s in ch:
            print("  species", s.attrib["id"], "| boundaryCondition:", s.attrib.get("boundaryCondition", "false"), "| constant:", s.attrib.get("constant", "false"),
                  "| initial:", s.attrib.get("initialConcentration", s.attrib.get("initialAmount")))
    elif tag == "listOfReactions":
        for r in ch:
            parts = {loc(l.tag): [(x.attrib["species"], x.attrib.get("stoichiometry", "1")) for x in l] for l in r if loc(l.tag).startswith("listOf")}
            print("  reaction", r.attrib["id"], "| reversible:", r.attrib.get("reversible", "true"), "| reactants:", parts.get("listOfReactants"), "| products:", parts.get("listOfProducts"), "| modifiers:", parts.get("listOfModifiers"))
    elif tag in ("listOfRules", "listOfEvents", "listOfFunctionDefinitions", "listOfParameters", "listOfInitialAssignments"):
        print(tag, "present with", len(list(ch)), "entries")
m = libsbml.readSBMLFromFile(path).getModel()
print("level/version:", m.getLevel(), m.getVersion(), "| rules:", m.getNumRules(), "| events:", m.getNumEvents(), "| function definitions:", m.getNumFunctionDefinitions(), "| global parameters:", m.getNumParameters())
for r in m.getListOfReactions():
    kl = r.getKineticLaw()
    lps = [(kl.getParameter(i).getId(), kl.getParameter(i).getValue()) for i in range(kl.getNumParameters())]
    print("  kinetic law", r.getId(), "=", libsbml.formulaToL3String(kl.getMath()), "| local parameters:", lps)
