#!/usr/bin/env python3
"""write_safeguard_controls_S1.py — function-level controls for safeguard clarification S1 (owner directive "D2 Corrective
Specification Approval", 12 December 2026). Every expected outcome below is typed by hand from
SAFEGUARD_CLARIFICATION_S1_2026-12-12.md. No wrapper and no TORUS engine is imported. The helper functions only write MathML
text; the only computation is the cross-check of the exact values at the end, made with Python's Fraction.
Written and hashed BEFORE wrapper v0.3 exists. It adds to corrective expectations v1 and changes none of them.

usage: write_safeguard_controls_S1.py OUT_JSON
"""
import json, sys
from fractions import Fraction

M = lambda body: f'<math xmlns="http://www.w3.org/1998/Math/MathML">{body}</math>'
cn = lambda text, type_=None: f"<cn> {text} </cn>" if type_ is None else f'<cn type="{type_}"> {text} </cn>'
ci = lambda name: f"<ci> {name} </ci>"
ap = lambda op, *args: f"<apply><{op}/>{''.join(args)}</apply>"
call = lambda f, *args: f"<apply>{ci(f)}{''.join(args)}</apply>"
BIG = "0.1000000000000000000001"
BIGQ = "1000000000000000000001/10000000000000000000000"
ZERO = ap("minus", ap("plus", cn("0.1"), cn("0.2")), cn("0.3"))                      # 0.1 + 0.2 - 0.3
CANCEL = ap("divide", ap("times", cn("3", "integer"), ap("minus", ci("p1"), cn("1", "integer"))), ap("minus", ci("p1"), cn("1", "integer")))  # 3*(p1-1)/(p1-1)

# ------------------------------------------------------------------ 1. structural correspondence of literals and tree
# function: pair(math, ast) with the tree libSBML builds from `tree_of` ("own" = the same MathML).
# outcome "paired": every numeric leaf of the tree has the exact value of the <cn> element at the same position, listed in
# pre-order; "no correspondence": the two trees differ in shape, operator or name; "unavailable": the trees correspond and a
# literal has no exact value, or the exact value is not the number libSBML holds at that position.
A_MINUS_NESTED_LEFT = ap("minus", ap("minus", ci("a"), cn("0.1")), cn("0.2"))       # (a - 0.1) - 0.2
A_MINUS_NESTED_RIGHT = ap("minus", ci("a"), ap("minus", cn("0.1"), cn("0.2")))      # a - (0.1 - 0.2)
PAIR = [
    dict(name="same tree, two decimals", math=M(A_MINUS_NESTED_LEFT), tree_of="own", outcome="paired", leaves=["1/10", "1/5"]),
    dict(name="same literals in the same number and order, same doubles, other structure", math=M(A_MINUS_NESTED_LEFT), tree_of=M(A_MINUS_NESTED_RIGHT),
         outcome="no correspondence"),
    dict(name="same shape and literals, other operator", math=M(ap("plus", cn("0.1"), cn("0.2"))), tree_of=M(ap("times", cn("0.1"), cn("0.2"))),
         outcome="no correspondence"),
    dict(name="same shape and operator, one literal differs", math=M(ap("plus", cn("0.1"), cn("0.2"))), tree_of=M(ap("plus", cn("0.1"), cn("0.3"))),
         outcome="unavailable"),
    dict(name="literal longer than a double", math=M(ap("minus", cn(BIG), cn("0.1"))), tree_of="own", outcome="paired", leaves=[BIGQ, "1/10"]),
    dict(name="sum of four terms, which libSBML nests", math=M(ap("plus", ci("a"), cn("0.1"), cn("0.2"), ci("b"))), tree_of="own", outcome="paired",
         leaves=["1/10", "1/5"]),
    dict(name="not a number", math=M(ap("plus", ci("p1"), "<notanumber/>")), tree_of="own", outcome="unavailable"),
    dict(name="literal and name exchanged", math=M(ap("plus", cn("2", "integer"), ci("x"))), tree_of=M(ap("plus", ci("x"), cn("2", "integer"))),
         outcome="no correspondence"),
    dict(name="other name", math=M(ap("plus", ci("a"), cn("1", "integer"))), tree_of=M(ap("plus", ci("b"), cn("1", "integer"))), outcome="no correspondence"),
    dict(name="e-notation", math=M(ap("times", ci("p1"), '<cn type="e-notation"> 1 <sep/> -1 </cn>')), tree_of="own", outcome="paired", leaves=["1/10"]),
    dict(name="rational", math=M(ap("times", ci("p1"), '<cn type="rational"> 1 <sep/> 3 </cn>')), tree_of="own", outcome="paired", leaves=["1/3"]),
    dict(name="text libSBML reads as zero", math=M(ap("plus", ci("p1"), cn("0x10"))), tree_of="own", outcome="unavailable"),
    dict(name="root without degree: the implied degree is the integer 2", math=M(ap("root", ci("x"))), tree_of="own", outcome="paired", leaves=["2"]),
    dict(name="root with degree", math=M(f"<apply><root/><degree>{cn('3', 'integer')}</degree>{ci('x')}</apply>"), tree_of="own", outcome="paired", leaves=["3"]),
    dict(name="logarithm without base: the implied base is the integer 10", math=M(ap("log", ci("x"))), tree_of="own", outcome="paired", leaves=["10"]),
    dict(name="other function of the same shape", math=M(ap("sin", ci("x"))), tree_of=M(ap("cos", ci("x"))), outcome="no correspondence"),
    dict(name="call of a function definition", math=M(call("f", ci("x"), cn("2", "integer"))), tree_of="own", outcome="paired", leaves=["2"]),
    dict(name="call of another function definition", math=M(call("f", ci("x"), cn("2", "integer"))), tree_of=M(call("g", ci("x"), cn("2", "integer"))),
         outcome="no correspondence"),
    dict(name="unary minus", math=M(ap("minus", cn("0.5"))), tree_of="own", outcome="paired", leaves=["1/2"]),
    dict(name="semantics wrapper", math=M(f"<semantics>{ap('plus', ci('x'), cn('1', 'integer'))}<annotation encoding=\"text\">note</annotation></semantics>"),
         tree_of="own", outcome="paired", leaves=["1"]),
    dict(name="constant pi beside a literal", math=M(ap("times", "<pi/>", cn("2", "integer"))), tree_of="own", outcome="paired", leaves=["2"]),
    dict(name="piecewise is not supported: no correspondence, hence fallback",
         math=M(f"<piecewise><piece>{cn('1', 'integer')}{ap('gt', ci('x'), cn('0', 'integer'))}</piece><otherwise>{cn('2', 'integer')}</otherwise></piecewise>"),
         tree_of="own", outcome="no correspondence"),
]

# ------------------------------------------------------------------ 2. provenance before simplification
# function: build(math, leaves) -> expression with exact numbers, or "unavailable". `leaves` are given in pre-order of the tree;
# a string is an exact rational, a JSON number stands for a value without exact provenance, null for a missing value.
HALF_MINUS_HALF = ap("plus", ci("p1"), ap("minus", cn("0.5"), cn("0.5")))
BUILD = [
    dict(name="exact decimal cancellation", math=M(ap("plus", ci("p1"), ZERO)), leaves=["1/10", "1/5", "3/10"], outcome="exact", expression="p1"),
    dict(name="floating-point leaves that cancel: the simplified result shows no floating-point number", math=M(HALF_MINUS_HALF), leaves=[0.5, 0.5],
         outcome="unavailable"),
    dict(name="a missing leaf that cancels", math=M(HALF_MINUS_HALF), leaves=["1/2", None], outcome="unavailable"),
    dict(name="exact leaves that cancel", math=M(HALF_MINUS_HALF), leaves=["1/2", "1/2"], outcome="exact", expression="p1"),
    dict(name="literal longer than a double as coefficient", math=M(ap("times", ci("p1"), cn(BIG))), leaves=[BIGQ], outcome="exact",
         expression=f"p1*({BIGQ})"),
]

# ------------------------------------------------------------------ 3. fixed exponents: exact agreement with the engine
# The engines turn the double v they hold into the exponent sympy.nsimplify(v, rational=True) when |v| < 10^6 and keep a
# floating-point number otherwise (biomodels_torus.py, fix_exponents; both frozen engines). Values of nsimplify recorded by the
# probe of 12 December 2026 (PROBE_before_safeguard.json): 0.1 -> 1/10; 0.30000000000000004 -> 3/10; 0.3333333333333333 -> 1/3.
ENGINE_EXPONENT = [
    dict(engine_double=0.1, effective="1/10"), dict(engine_double=2.0, effective="2"),
    dict(engine_double=0.30000000000000004, effective="3/10"), dict(engine_double=0.3333333333333333, effective="1/3"),
    dict(engine_double=2500000.0, effective=None), dict(engine_double="nan", effective=None),
]
EXPONENT_GUARD = [
    dict(name="equal after rounding to a double, not equal exactly", assigned=BIGQ, engine_double=0.1, outcome="fallback"),
    dict(name="the engine replaced the double by a nearby fraction", assigned="30000000000000004/100000000000000000", engine_double=0.30000000000000004,
         outcome="fallback"),
    dict(name="assigned 1/3; the engine used 1/3", assigned="1/3", engine_double=0.3333333333333333, outcome="consistent"),
    dict(name="the engine kept a floating-point exponent", assigned="2500000", engine_double=2500000.0, outcome="fallback"),
    dict(name="plain decimal", assigned="1/10", engine_double=0.1, outcome="consistent"),
    dict(name="engine value not finite", assigned="2", engine_double="nan", outcome="fallback"),
]
# Exponents read back from the engine: the candidate value must reproduce the engine's own rate laws after fix_exponents.
ENGINE_REPRODUCTION = [
    dict(case="C1c_known_quantities_as_arguments_L3V1", engines=["v4.3", "v4.5"], exponents={"n": "2"}, reproduced=True),
    dict(case="C1a_known_exponent_dependency_target_L2V4", engines=["v4.3", "v4.5"], exponents={"n": "2"}, reproduced=True),
    dict(case="C1d_known_compartment_value_set_target_L3V1", engines=["v4.3", "v4.5"], exponents={}, reproduced=True),
]

# ------------------------------------------------------------------ 4. assignments that target a known quantity
# function: known_targets(assignments, kinds, attributes, engine_exponents, unknowns, free_parameters) -> outcome per known target.
# "value-set": the assignment as written names no quantity other than constants with an established exact value, every written
#   denominator is a non-zero rational, and the value is rational and admissible (compartment: positive; fixed exponent: equal
#   to the engine's effective exponent). The target takes that value.
# "dependency": the assignment as written, followed through the assignments of the quantities it names, names a quantity that
#   is not such a constant, whether or not that quantity survives simplification. Conservative fallback.
# "empty": a written denominator is exactly zero (existing rule: no admissible configuration).
# "fallback": none of the above can be established.
T3 = cn("3", "integer"); T2 = cn("2", "integer")
COMP = dict(kinds={"c1": "compartment"}, attributes={"c1": "1"}, engine_exponents={}, unknowns=["p1", "p2"], free_parameters=["q0"])
EXPO = dict(kinds={"n": "exponent"}, attributes={"n": "2"}, engine_exponents={"n": "2"}, unknowns=["p1", "p2"], free_parameters=[])
KNOWN = [
    dict(name="constant", assignments={"c1": M(T3)}, **COMP, expect={"c1": dict(outcome="value-set", value="3")}),
    dict(name="reviewer's counterexample: 3*(p1 - 1)/(p1 - 1) reduces to 3 and excludes p1 = 1", assignments={"c1": M(CANCEL)}, **COMP,
         expect={"c1": dict(outcome="dependency")}),
    dict(name="dependency", assignments={"c1": M(ap("times", T2, ci("p1")))}, **COMP, expect={"c1": dict(outcome="dependency")}),
    dict(name="constant through an auxiliary target", assignments={"c1": M(ap("times", T2, ci("q"))), "q": M(T3)}, **COMP,
         expect={"c1": dict(outcome="value-set", value="6")}),
    dict(name="restriction inherited through an auxiliary target", assignments={"c1": M(ap("times", T2, ci("q"))), "q": M(CANCEL)}, **COMP,
         expect={"c1": dict(outcome="dependency")}),
    dict(name="free global parameter", assignments={"c1": M(ap("times", T2, ci("q0")))}, **COMP, expect={"c1": dict(outcome="dependency")}),
    dict(name="written denominator exactly zero after decimal cancellation", assignments={"c1": M(ap("divide", T3, ZERO))}, **COMP,
         expect={"c1": dict(outcome="empty")}),
    dict(name="size zero is not admissible", assignments={"c1": M(cn("0", "integer"))}, **COMP, expect={"c1": dict(outcome="fallback")}),
    dict(name="negative size is not admissible", assignments={"c1": M(ap("minus", cn("1", "integer")))}, **COMP, expect={"c1": dict(outcome="fallback")}),
    dict(name="value not rational", assignments={"c1": M(ap("exp", cn("1", "integer")))}, **COMP, expect={"c1": dict(outcome="fallback")}),
    dict(name="exact decimals in a constant", assignments={"c1": M(ap("plus", T3, ZERO))}, **COMP, expect={"c1": dict(outcome="value-set", value="3")}),
    dict(name="rule-defined or otherwise unestablished quantity", assignments={"c1": M(ap("times", T2, ci("r")))}, **COMP, expect={"c1": dict(outcome="dependency")}),
    dict(name="another known compartment as argument", assignments={"c1": M(ap("times", T2, ci("c2")))}, kinds={"c1": "compartment", "c2": "compartment"},
         attributes={"c1": "1", "c2": "0.5"}, engine_exponents={}, unknowns=["p1", "p2"], free_parameters=[], expect={"c1": dict(outcome="value-set", value="1")}),
    dict(name="two known targets that name each other", assignments={"c1": M(ci("c2")), "c2": M(ci("c1"))}, kinds={"c1": "compartment", "c2": "compartment"},
         attributes={"c1": "1", "c2": "2"}, engine_exponents={}, unknowns=["p1", "p2"], free_parameters=[],
         expect={"c1": dict(outcome="fallback"), "c2": dict(outcome="fallback")}),
    dict(name="fixed exponent, assigned value equal to the engine's", assignments={"n": M(T2)}, **EXPO, expect={"n": dict(outcome="value-set", value="2")}),
    dict(name="fixed exponent, assigned value differs from the engine's", assignments={"n": M(T3)}, **EXPO, expect={"n": dict(outcome="fallback")}),
    dict(name="fixed exponent, equal to the engine's only after rounding", assignments={"n": M(cn(BIG))}, kinds={"n": "exponent"}, attributes={"n": "0.1"},
         engine_exponents={"n": "1/10"}, unknowns=["p1", "p2"], free_parameters=[], expect={"n": dict(outcome="fallback")}),
    dict(name="fixed exponent as argument, attribute equal to the engine's value", assignments={"c1": M(ap("times", T2, ci("n")))},
         kinds={"c1": "compartment", "n": "exponent"}, attributes={"c1": "1", "n": "2"}, engine_exponents={"n": "2"}, unknowns=["p1", "p2"], free_parameters=[],
         expect={"c1": dict(outcome="value-set", value="4")}),
    dict(name="fixed exponent as argument, attribute text not the engine's value", assignments={"c1": M(ap("times", T2, ci("n")))},
         kinds={"c1": "compartment", "n": "exponent"}, attributes={"c1": "1", "n": "0.30000000000000004"}, engine_exponents={"n": "3/10"}, unknowns=["p1", "p2"],
         free_parameters=[], expect={"c1": dict(outcome="fallback")}),
]

# ------------------------------------------------------------------ 5. a known quantity is never a free coordinate
# function: aux_class(name, parameters, rules, targets, known) -> "free" | "unresolved"
P = ["q0", "q1", "q2", "n"]
AUX = [
    dict(name="q0", parameters=P, rules=[], targets=[], known=["c1", "n"], expect="free", note="free global parameter"),
    dict(name="n", parameters=P, rules=[], targets=[], known=["c1", "n"], expect="unresolved", note="fixed exponent: a known quantity, never free"),
    dict(name="c1", parameters=P, rules=[], targets=[], known=["c1", "n"], expect="unresolved", note="compartment"),
    dict(name="q1", parameters=P, rules=[], targets=["q1"], known=["c1", "n"], expect="unresolved", note="target of an initial assignment"),
    dict(name="q2", parameters=P, rules=["q2"], targets=[], known=["c1", "n"], expect="unresolved", note="defined by a rule"),
    dict(name="n", parameters=P, rules=[], targets=["n"], known=["c1", "n"], expect="unresolved", note="fixed exponent that is also a target"),
]

# ------------------------------------------------------------------ 6. the walker
# function: walk_summary(math) -> kinds of the nodes the walker does not read, in the order met, and the number of written
# denominators. `pi` inside the argument of an exponential is read as an exact constant (change forced by the frozen
# expectation of C2e; see the clarification, section 7); elsewhere it stays an unread node, as in v0.2.
WALK = [
    dict(name="pi inside an exponential argument", math=M(ap("exp", ap("times", "<pi/>", ci("p1")))), unread=["exp"], denominators=0),
    dict(name="pi as a coefficient", math=M(ap("times", "<pi/>", ci("p1"))), unread=["pi"], denominators=0),
    dict(name="pi beside an exponential", math=M(ap("plus", ap("exp", ci("p1")), "<pi/>")), unread=["exp", "pi"], denominators=0),
    dict(name="e inside an exponential argument is not changed", math=M(ap("exp", ap("times", "<exponentiale/>", ci("p1")))), unread=["exp", "exponentiale"],
         denominators=0),
    dict(name="integer exponent", math=M(ap("power", ci("p1"), cn("2", "integer"))), unread=[], denominators=0),
    dict(name="negative integer exponent", math=M(ap("power", ci("p1"), ap("minus", cn("2", "integer")))), unread=[], denominators=1),
    dict(name="exponent equal to 2 only as a double", math=M(ap("power", ci("p1"), cn("2.0000000000000000000001"))), unread=["power"], denominators=0),
    dict(name="decimal exponent that is exactly an integer", math=M(ap("power", ci("p1"), cn("2.0"))), unread=[], denominators=0),
    dict(name="denominator inside an exponential argument with pi", math=M(ap("exp", ap("divide", "<pi/>", ci("p1")))), unread=["exp"], denominators=1),
]

# ------------------------------------------------------------------ 7. outputs of v0.3 against those of v0.2 on the regression blocks
REGRESSION_NOTE = dict(
    frozen_criterion="every field wrapper v0.2 wrote for the 176 regression blocks and the 128 branch blocks is unchanged, except the list `branches`",
    named_exception="the field `version` reads 'cohort wrapper v0.2' in the v0.2 outputs and must read 'cohort wrapper v0.3' in the v0.3 outputs. The frozen "
                    "criterion did not name it. It is compared apart: every block must carry exactly the new label, and no other field may differ.",
    clock="the field `seconds` is a clock reading and is not compared, as in the v0.2 round")

OUT = dict(version="safeguard controls S1", date="2026-12-12", status="hand-typed; hashed before wrapper v0.3 exists",
           adds_to="corrective expectations v1 (b007cdf2...), which are not changed",
           pair=PAIR, build=BUILD, engine_exponent=ENGINE_EXPONENT, exponent_guard=EXPONENT_GUARD, engine_reproduction=ENGINE_REPRODUCTION,
           known_targets=KNOWN, aux_class=AUX, walk=WALK, regression_note=REGRESSION_NOTE,
           criterion=["Every control of every list gives the expected outcome, for both engines where an engine is named.",
                      "Safeguard S1 is qualified only with zero mismatches. C1 and C2 are not qualified without it."])
# ---- cross-check of the exact strings (arithmetic only)
problems = []
if not Fraction(BIG) == Fraction(BIGQ):
    problems.append("BIGQ")
for c in PAIR:
    for s in c.get("leaves", []):
        Fraction(s)
if not Fraction("0.1") + Fraction("0.2") - Fraction("0.3") == 0:
    problems.append("ZERO")
if not Fraction("0.30000000000000004") == Fraction("30000000000000004/100000000000000000"):
    problems.append("0.30000000000000004")
if not (float(Fraction(BIGQ)) == 0.1 and Fraction(BIGQ) != Fraction(1, 10)):
    problems.append("BIG against 0.1")
if not 2 * Fraction("0.5") == 1:
    problems.append("k14")
json.dump(OUT, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print("controls:", {k: len(v) for k, v in OUT.items() if isinstance(v, list) and k != "criterion"}, "| arithmetic problems:", problems)
