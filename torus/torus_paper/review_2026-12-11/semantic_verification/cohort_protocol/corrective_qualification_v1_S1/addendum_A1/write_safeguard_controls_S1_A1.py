#!/usr/bin/env python3
"""write_safeguard_controls_S1_A1.py — controls of addendum A1 to safeguard clarification S1 (forms sympy reads with the
arguments in the other order). Typed by hand; no wrapper and no engine is imported. Written and hashed before the run of
record of wrapper v0.3. It adds to SAFEGUARD_CONTROLS_S1.json and to corrective expectations v1 and changes neither.
usage: write_safeguard_controls_S1_A1.py OUT_JSON"""
import json, sys

M = lambda body: f'<math xmlns="http://www.w3.org/1998/Math/MathML">{body}</math>'
X = "<ci> x </ci>"
# function: build(math, leaves) as in SAFEGUARD_CONTROLS_S1.json, list `build`.
BUILD = [
    dict(name="square root, integer degree 2: libSBML prints sqrt(x)", math=M(f"<apply><root/><degree><cn type=\"integer\"> 2 </cn></degree>{X}</apply>"),
         leaves=["2"], outcome="exact", expression="sqrt(x)"),
    dict(name="square root without degree", math=M(f"<apply><root/>{X}</apply>"), leaves=["2"], outcome="exact", expression="sqrt(x)"),
    dict(name="cube root: libSBML prints root(3, x), which sympy reads as 3**(1/x)", math=M(f"<apply><root/><degree><cn type=\"integer\"> 3 </cn></degree>{X}</apply>"),
         leaves=["3"], outcome="unavailable"),
    dict(name="square root with a degree written as a real: libSBML prints root(2, x)", math=M(f"<apply><root/><degree><cn> 2 </cn></degree>{X}</apply>"),
         leaves=["2"], outcome="unavailable"),
    dict(name="logarithm without base: libSBML prints log10(x), an undefined function for sympy", math=M(f"<apply><log/>{X}</apply>"), leaves=["10"],
         outcome="exact", expression="log10(x)"),
    dict(name="logarithm base 2: libSBML prints log(2, x), which sympy reads as log(2)/log(x)",
         math=M(f"<apply><log/><logbase><cn type=\"integer\"> 2 </cn></logbase>{X}</apply>"), leaves=["2"], outcome="unavailable"),
    dict(name="logarithm base 10 written as a real: libSBML prints log(10, x)", math=M(f"<apply><log/><logbase><cn> 10 </cn></logbase>{X}</apply>"),
         leaves=["10"], outcome="unavailable"),
    dict(name="natural logarithm", math=M(f"<apply><ln/>{X}</apply>"), leaves=[], outcome="exact", expression="log(x)"),
]
# ------------------------------------------------------------------ known quantities (A1, sections 5 and 6)
# function: known_value(kind, text, engine_exponent, rule_defined) -> exact value, or the reason there is none.
KNOWN_VALUE = [
    dict(name="compartment, size 0.5", kind="compartment", text="0.5", expect=dict(value="1/2", why=None)),
    dict(name="compartment defined by a rule", kind="compartment", text="0.5", rule_defined=True, expect=dict(value=None, why="rule")),
    dict(name="fixed exponent, attribute equal to the engine's exponent", kind="exponent", text="2", engine_exponent="2", expect=dict(value="2", why=None)),
    dict(name="fixed exponent, attribute text not the engine's exponent", kind="exponent", text="0.30000000000000004", engine_exponent="3/10",
         expect=dict(value=None, why="exponent")),
    dict(name="attribute without exact value", kind="compartment", text="NaN", expect=dict(value=None, why="exact value")),
    dict(name="fixed exponent defined by a rule", kind="exponent", text="2", engine_exponent="2", rule_defined=True, expect=dict(value=None, why="rule")),
]
# function: known_targets, as in SAFEGUARD_CONTROLS_S1.json; `rules` lists the quantities a rule defines.
cn = lambda text, type_=None: f"<cn> {text} </cn>" if type_ is None else f'<cn type="{type_}"> {text} </cn>'
ci = lambda name: f"<ci> {name} </ci>"
ap = lambda op, *args: f"<apply><{op}/>{''.join(args)}</apply>"
T2, T3 = cn("2", "integer"), cn("3", "integer")
BASE = dict(engine_exponents={}, unknowns=["p1", "p2"], free_parameters=[])
KNOWN_TARGETS = [
    dict(name="compartment without size attribute, targeted by a dependency", assignments={"c1": M(ap("times", T2, ci("p1")))}, kinds={"c1": "compartment"},
         attributes={}, **BASE, expect={"c1": dict(outcome="dependency")}),
    dict(name="compartment without size attribute, targeted by a constant", assignments={"c1": M(T3)}, kinds={"c1": "compartment"}, attributes={}, **BASE,
         expect={"c1": dict(outcome="value-set", value="3")}),
    dict(name="argument that is a compartment defined by a rule", assignments={"c1": M(ap("times", T2, ci("c2")))}, kinds={"c1": "compartment", "c2": "compartment"},
         attributes={"c1": "1", "c2": "0.5"}, rules=["c2"], **BASE, expect={"c1": dict(outcome="fallback")}),
]

# ------------------------------------------------------------------ expected blocks of wrapper v0.3 on the probe files
m1, m2 = {"p1": 1, "x1": 1}, {"p2": 1, "x2": 1}
UNR = "unresolved"
ABS0 = dict(dim_g=0, dim_L=0, dim_U=0, cap=None, dim_h=[0, 0], R=None, retained=[], lost=[], unresolved=[], certificates=[])
# MOD; p2 := root(1, p1). Truth: dimension 1. Required: the form is not read, fallback, [0, 2].
blk_root = dict(status="unresolved", joint_domain="not established", in_scope=[], U=[m1, m2], L=[], cap=None, closure=False, dim_h=[0, 2], witness=None,
                movement={"p1": UNR, "k1": UNR, "p2": UNR, "k2": UNR},
                regimes={"O-alg/O-rel": dict(dim_g=2, dim_L=0, dim_U=2, cap=None, dim_h=[0, 2], R=[0, 2, 2], retained=[], lost=[], unresolved=["p1", "p2"], certificates=[]),
                         "O-abs": dict(ABS0)},
                branches_required=["literals:unavailable", "fallback"], branches_forbidden=["literals:exact"], reason_contains=["exact reading"])
# ONE; c1 without size attribute; c1 := 2*p1. As case C1b: required fallback, [0, 1].
blk_comp = dict(status="unresolved", joint_domain="not established", in_scope=[], U=[m1], L=[], cap=None, closure=False, dim_h=[0, 1], witness=None,
                movement={"p1": UNR, "k1": UNR},
                regimes={"O-alg/O-rel": dict(dim_g=1, dim_L=0, dim_U=1, cap=None, dim_h=[0, 1], R=[0, 1, 1], retained=[], lost=[], unresolved=["p1"], certificates=[]),
                         "O-abs": dict(ABS0)},
                branches_required=["known-target:dependency", "fallback"], branches_forbidden=[], reason_contains=["known quantity"])
PROBES = [
    dict(file="PROBE_root_degree_one_L3V1.xml", sha256="33835005ecabf808d87cf3c9f60fca444c5f734d1adfaf28ea0fd47722af722d",
         case=dict(branch="S1-A1", model="MOD; p2 := root(1, p1)", parameters=["p1", "k1", "p2", "k2"], g=[m1, m2],
                   analytic="root(1, p1) is p1: h = span(m1 + m2), dimension 1. The form is not read: required fallback, [0, 2], no certificate.",
                   contracts=dict(a=blk_root, b="same as a"))),
    dict(file="PROBE_compartment_without_size_as_target_L3V1.xml", sha256="d194728d0b62945a54f359ccd4d0371d0a41282b459cc2c61cc13d9d71873296",
         case=dict(branch="S1-A1", model="ONE; compartment c1 without size attribute; c1 := 2*p1", parameters=["p1", "k1"], g=[m1],
                   analytic="As case C1b. The engine gives every compartment weight zero, with or without a size attribute, so the assignment pins p1 when "
                            "c1 is held: required fallback, [0, 1], no certificate.",
                   contracts=dict(a=blk_comp, b="same as a"))),
]
json.dump(dict(version="safeguard controls S1, addendum A1", date="2026-12-12", status="hand-typed; hashed before the run of record of wrapper v0.3",
               build=BUILD, known_value=KNOWN_VALUE, known_targets=KNOWN_TARGETS, probes=PROBES,
               criterion=["Every control gives the expected outcome; each probe gives the expected block for both engines and both contracts.",
                          "Part of safeguard S1: S1 is qualified only with zero mismatches here as well."]),
          open(sys.argv[1], "w"), indent=1, sort_keys=True)
print("controls:", dict(build=len(BUILD), known_value=len(KNOWN_VALUE), known_targets=len(KNOWN_TARGETS)), "| probe blocks:", 4 * len(PROBES))
