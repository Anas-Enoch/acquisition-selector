#!/usr/bin/env python3
"""Read-only probe before the safeguard record is written. It runs no wrapper. It reads the frozen fixture files with libSBML
and the frozen engines and records facts the safeguard controls depend on:
 1. which MathML elements occur in the initial assignments of the regression, branch and corrective files;
 2. the values the engines hold for compartments and fixed exponents after loading (attribute or assigned value);
 3. how the engine turns a double into its exponent (sympy nsimplify, rational=True) for a few doubles;
 4. what libSBML holds for a few literal forms.
usage: probe_before_safeguard.py OUT_JSON"""
import glob, importlib.util, json, sys, xml.etree.ElementTree as ET
sys.path.insert(0, "/home/claude/semver/v3/harness")
import libsbml, sympy as sp
import sv_core as sv
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
SV = "/home/claude/semver"
loc = lambda t: t.rsplit("}", 1)[-1]
files = (sorted(glob.glob(f"{SV}/v3/fixtures/files/*.xml")) + sorted(glob.glob(f"{PROTO}/acceptance_v1/cases/*.xml"))
         + sorted(glob.glob(f"{PROTO}/acceptance_v2/cases/*.xml")) + sorted(glob.glob(f"{PROTO}/branch_qualification_v1/cases/*.xml"))
         + sorted(glob.glob(f"{PROTO}/corrective_qualification_v1/cases/*.xml")))
out = dict(files=len(files), elements={}, cn_types={}, cn_decimal_files=[], no_model=[], attr_forms={})
for f in files:
    try:
        root = ET.parse(f).getroot()
    except Exception as e:
        out["no_model"].append([f.rsplit("/", 1)[-1], str(e)[:80]]); continue
    model = next((e for e in root if loc(e.tag) == "model"), None)
    if model is None:
        out["no_model"].append([f.rsplit("/", 1)[-1], "no model"]); continue
    grp = f.split("/")[-3] if "cases" in f else "fixtures_v3"
    for ch in model:
        if loc(ch.tag) == "listOfInitialAssignments":
            for a in ch:
                for el in a.iter():
                    t = loc(el.tag)
                    out["elements"].setdefault(grp, {}); out["elements"][grp][t] = out["elements"][grp].get(t, 0) + 1
                    if t == "cn":
                        ty = el.attrib.get("type", "real"); out["cn_types"].setdefault(grp, {}); out["cn_types"][grp][ty] = out["cn_types"][grp].get(ty, 0) + 1
                        txt = (el.text or "").strip()
                        if ty == "real" and not txt.lstrip("+-").isdigit():
                            out["cn_decimal_files"].append([grp, f.rsplit("/", 1)[-1], txt])
        if loc(ch.tag) in ("listOfCompartments", "listOfParameters"):
            for el in ch:
                for k in ("size", "volume", "value"):
                    if k in el.attrib:
                        out["attr_forms"].setdefault(grp, {}); out["attr_forms"][grp].setdefault(k, set()).add(el.attrib[k])
out["attr_forms"] = {g: {k: sorted(v) for k, v in d.items()} for g, d in out["attr_forms"].items()}

ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
ENGM = {k: sv.load_engine(p, h, f"torus_engine_pr{k.replace('.', '')}") for k, (p, h) in ENG.items()}
out["engine_values"] = {}
CQ = f"{PROTO}/corrective_qualification_v1/cases"
for name in ("C1a_known_exponent_dependency_target", "C1c_known_quantities_as_arguments", "C1d_known_compartment_value_set_target", "C1b_known_compartment_dependency_target"):
    for lv in ("L2V4", "L3V1"):
        for ek, E in ENGM.items():
            md0 = E.load(f"{CQ}/{name}_{lv}.xml")
            before = {r["id"]: str(r["expr"]) for r in md0["rxns"]}
            md = E.load(f"{CQ}/{name}_{lv}.xml"); E.fix_exponents(md)
            info = sv.sbml_info(f"{CQ}/{name}_{lv}.xml")
            out["engine_values"][f"{ek}|{name}_{lv}"] = dict(
                fixed_exponent_params=md.get("fixed_exponent_params"),
                engine_values={k: repr(v) for k, v in md["values"].items() if k in info["comps"] or k in md.get("fixed_exponent_params", [])},
                libsbml_attribute_view={**{c: v["size"] for c, v in info["comps"].items()}, **{p: info["params"][p]["value"] for p in md.get("fixed_exponent_params", []) if p in info["params"]}},
                rate_laws_before_fix=before, rate_laws_after_fix={r["id"]: str(r["expr"]) for r in md["rxns"]},
                symbols={str(k): v for k, v in md["names"].items()} if isinstance(md.get("names"), dict) else None)
out["nsimplify_of_doubles"] = {repr(v): str(sp.nsimplify(v, rational=True)) for v in (0.1, 2.0, 0.5, 1e-15, 0.30000000000000004, 1 / 3, 2.5, 123456.789, 0.1000000000000000000001)}
out["nsimplify_equals_Rational_of_repr"] = {repr(v): bool(sp.nsimplify(v, rational=True) == sp.Rational(repr(v))) for v in (0.1, 2.0, 0.5, 1e-15, 0.30000000000000004, 1 / 3, 2.5, 123456.789)}
# libSBML's view of literal forms
forms = {"decimal": "<cn> 0.1000000000000000000001 </cn>", "e-notation": '<cn type="e-notation"> 2.5 <sep/> 3 </cn>', "rational": '<cn type="rational"> 1 <sep/> 3 </cn>',
         "integer": '<cn type="integer"> 3 </cn>', "big integer": '<cn type="integer"> 12345678901234567890 </cn>', "NaN text": "<cn> NaN </cn>", "INF text": "<cn> INF </cn>",
         "notanumber": "<notanumber/>", "infinity": "<infinity/>", "pi": "<pi/>", "exponentiale": "<exponentiale/>", "hex": "<cn> 0x10 </cn>",
         "units attr": '<cn sbml:units="second" xmlns:sbml="http://www.sbml.org/sbml/level3/version1/core"> 2 </cn>'}
tn = {getattr(libsbml, n): n for n in dir(libsbml) if n.startswith("AST_")}
out["libsbml_literal_forms"] = {}
for k, x in forms.items():
    a = libsbml.readMathMLFromString(f'<math xmlns="http://www.w3.org/1998/Math/MathML">{x}</math>')
    out["libsbml_literal_forms"][k] = None if a is None else dict(type=tn.get(a.getType()), name=a.getName(), real=repr(a.getReal()) if a.isReal() or a.isRational() else None,
                                                                  integer=a.getInteger() if a.isInteger() else None, l3=libsbml.formulaToL3String(a))
shapes = {"root no degree": "<apply><root/><ci>x</ci></apply>", "root degree": "<apply><root/><degree><cn type='integer'>3</cn></degree><ci>x</ci></apply>",
          "log no base": "<apply><log/><ci>x</ci></apply>", "log base": "<apply><log/><logbase><cn>2</cn></logbase><ci>x</ci></apply>",
          "piecewise": "<piecewise><piece><cn>1</cn><apply><gt/><ci>x</ci><cn>0</cn></apply></piece><otherwise><cn>2</cn></otherwise></piecewise>",
          "semantics": "<semantics><apply><plus/><ci>x</ci><cn>1</cn></apply><annotation encoding='x'>y</annotation></semantics>",
          "user call": "<apply><ci>f</ci><ci>x</ci><cn>2</cn></apply>", "unary minus": "<apply><minus/><cn>3</cn></apply>", "nary plus": "<apply><plus/><ci>a</ci><ci>b</ci><ci>c</ci></apply>",
          "csymbol time": "<csymbol encoding='text' definitionURL='http://www.sbml.org/sbml/symbols/time'> t </csymbol>", "power": "<apply><power/><ci>x</ci><cn>2</cn></apply>",
          "exp": "<apply><exp/><ci>x</ci></apply>", "ln": "<apply><ln/><ci>x</ci></apply>", "abs": "<apply><abs/><ci>x</ci></apply>", "true": "<true/>"}


def shape(a):
    return dict(type=tn.get(a.getType()), name=a.getName(), n=a.getNumChildren(), children=[shape(a.getChild(i)) for i in range(a.getNumChildren())])


out["libsbml_tree_shapes"] = {k: (lambda a: None if a is None else shape(a))(libsbml.readMathMLFromString(f'<math xmlns="http://www.w3.org/1998/Math/MathML">{x}</math>')) for k, x in shapes.items()}
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("files", "elements", "cn_types", "cn_decimal_files", "no_model", "attr_forms", "nsimplify_of_doubles", "nsimplify_equals_Rational_of_repr", "libsbml_literal_forms")}, indent=0)[:6000])
for k, v in out["engine_values"].items():
    print(k, v["fixed_exponent_params"], v["engine_values"], v["libsbml_attribute_view"], v["rate_laws_before_fix"], "->", v["rate_laws_after_fix"])
print(json.dumps(out["libsbml_tree_shapes"])[:3500])
