#!/usr/bin/env python3
"""write_corrective_expectations_v1.py — hand-derived expectations for the targeted cases of the corrective qualification of
wrapper v0.3 (owner ruling D2 of 2026-12-12: C1, assignments that target a known quantity; C2, exact numerical literals).
Every value below is typed by hand from the analysis in CORRECTIVE_SPECIFICATION_v0.3.md. No wrapper and no TORUS engine is
imported; the only computation is the arithmetic check at the end. The helper functions and the arithmetic check are those
of write_branch_expectations_v1.py. Written and hashed BEFORE wrapper v0.3 exists, and returned for approval before any
implementation.

usage: write_corrective_expectations_v1.py OUT_JSON
"""
import json, sys

FREE, UNR, ZERO = "free", "unresolved", "identically zero"
DEP, FIX = "dependent, rational, not identically zero", "fixed at a nonzero value"
m = lambda *i: {k: 1 for j in i for k in (f"p{j}", f"x{j}")}          # module vector(s): p_j and x_j with weight 1
ABS0 = dict(dim_g=0, dim_L=0, dim_U=0, cap=None, dim_h=[0, 0], R=None, retained=[], lost=[], unresolved=[], certificates=[])


def reg(dim_g, dim_L, dim_U, dim_h, R, retained=(), lost=(), unresolved=(), certificates=(), cap=None):
    return dict(dim_g=dim_g, dim_L=dim_L, dim_U=dim_U, cap=cap, dim_h=dim_h, R=R, retained=sorted(retained), lost=sorted(lost),
                unresolved=sorted(unresolved), certificates=sorted(certificates))


def blk(status, in_scope, U, L, dim_h, movement, rel, abs_=None, reason=None, reason_contains=(), joint="established", cap=None,
        closure=False, witness=None, branches=(), forbidden=()):
    d = dict(status=status, joint_domain=joint, in_scope=sorted(in_scope), U=U, L=L, cap=cap, closure=closure, dim_h=dim_h, witness=witness,
             movement=movement, regimes={"O-alg/O-rel": rel, "O-abs": abs_ or dict(ABS0)}, branches_required=list(branches),
             branches_forbidden=list(forbidden))
    if reason_contains:
        d["reason_contains"] = list(reason_contains)
    else:
        d["reason"] = reason
    return d


EMPTY = lambda branches: dict(status="no admissible configuration", reason="a restriction is identically zero",
                              absent=["dim_h", "U", "L", "cap", "regimes", "movement"], branches_required=list(branches), branches_forbidden=[])
allp = lambda names, v: {n: v for n in names}
CASES = {}

# ---------------------------------------------------------------------------------------------------------------- C1
gv = {"p1": 1, "x1": 1, "k1": -1}
KT = ["known-target:dependency", "fallback"]
CASES["C1a_known_exponent_dependency_target"] = dict(
    branch="C1", model="dx1/dt = p1 - k1*x1^n; n := p1; values p1 = 2, k1 = 0.5, n = 2. TORUS fixes the exponent n at 2.",
    analytic="g = span({p1: 1, x1: 1, k1: -1}). Holding n at 2, the assignment imposes p1 = 2, so w_p1 = 0 and then w_x1 = w_k1 = 0: "
             "h = 0 (owner ruling D2, section 2). The wrapper does not analyse the level set: required fallback, [0, 1], no certificate.",
    parameters=["p1", "k1"], g=[gv], contracts=dict(
        a=blk("unresolved", [], [gv], [], [0, 1], {"p1": UNR, "k1": UNR}, reg(1, 0, 1, [0, 1], [0, 1, 1], unresolved=["k1", "p1"]),
              reason_contains=["known quantity"], joint="not established", branches=KT),
        b="same as a"))
CASES["C1b_known_compartment_dependency_target"] = dict(
    branch="C1", model="ONE: dx1/dt = p1 - k1*x1 in compartment c1 (size attribute 1); c1 := 2*p1",
    analytic="g = span(m1). With the size of c1 held as known, the assignment pins p1: h = 0. If the size were not held, the "
             "direction would survive in this model, because the size cancels in the concentration equation. Both values lie in "
             "the required fallback interval [0, 1].",
    parameters=["p1", "k1"], g=[m(1)], contracts=dict(
        a=blk("unresolved", [], [m(1)], [], [0, 1], {"p1": UNR, "k1": UNR}, reg(1, 0, 1, [0, 1], [0, 1, 1], unresolved=["p1"]),
              reason_contains=["known quantity"], joint="not established", branches=KT),
        b="same as a"))
comb = {"p1": 1, "x1": 1, "k1": -1, "p2": 1, "x2": 1}
P4 = ["p1", "k1", "p2", "k2"]
CASES["C1c_known_quantities_as_arguments"] = dict(
    branch="C1", model="dx1/dt = p1 - k1*x1^n, dx2/dt = p2 - k2*x2, compartment size 0.5, n = 2; p2 := 4*n*c1*p1. No assignment targets n or c1.",
    analytic="Both known quantities are arguments only: p2 = 4*2*(1/2)*p1 = 4*p1, so w_p2 = w_p1. g = span(gv, m2); "
             "h = span(gv + m2), dimension 1. Existing behaviour, to be preserved: no fallback.",
    parameters=P4, g=[gv, m(2)], contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [comb], [comb], [1, 1], {"p1": FREE, "k1": FREE, "p2": DEP, "k2": FREE},
              reg(2, 1, 1, [1, 1], [1, 1, 2], retained=["k1", "p1", "p2"], certificates=["k1", "p1", "p2"]),
              branches=["known:argument-substituted", "literals:exact"], forbidden=["fallback", "known-target:dependency", "known-target:value-set"]),
        b="same as a"))
CASES["C1d_known_compartment_value_set_target"] = dict(
    branch="C1", model="MOD in compartment c1 (size attribute 1); c1 := 3; p2 := (c1 - 3)*p1",
    analytic="The assignment of c1 sets a value and involves no unknown: the size is 3, not the attribute 1, and no constraint on "
             "the unknowns arises. Then p2 = (3 - 3)*p1 = 0 identically. Contract a: no assignment in scope, h = g. Contract b: p2 is "
             "held at zero, which constrains no weight: h = g, and p2 does not move. With the attribute value 1 instead, p2 = -2*p1 "
             "and one direction would be lost wrongly.",
    parameters=P4, g=[m(1), m(2)], contracts=dict(
        a=blk("certified compatible", [], [m(1), m(2)], [m(1), m(2)], [2, 2], allp(P4, FREE),
              reg(2, 2, 2, [2, 2], [2, 2, 2], retained=["p1", "p2"], certificates=["p1", "p2"]), reason="no assignment in scope",
              branches=["known-target:value-set", "literals:exact"], forbidden=["fallback", "known-target:dependency"]),
        b=blk("certified compatible", ["p2"], [m(1), m(2)], [m(1), m(2)], [2, 2], {"p1": FREE, "p2": ZERO, "k1": FREE, "k2": FREE},
              reg(2, 2, 2, [2, 2], [2, 2, 2], retained=["p1", "p2"], certificates=["p1"]),
              branches=["known-target:value-set", "literals:exact"], forbidden=["fallback", "known-target:dependency"])))

# ---------------------------------------------------------------------------------------------------------------- C2
g2 = [m(1), m(2)]
EX = ["literals:exact"]
CASES["C2a_decimal_cancellation_to_zero"] = dict(
    branch="C2", model="MOD; p2 := p1 + (0.1 + 0.2 - 0.3)",
    analytic="As decimal numbers 1/10 + 1/5 - 3/10 = 0, so p2 = p1 and h = span(m1 + m2), dimension 1. In binary floating point the "
             "sum is 5.55e-17, the assignment is no longer homogeneous and both directions would be lost wrongly.",
    parameters=P4, g=g2, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [m(1, 2)], [m(1, 2)], [1, 1], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 1, 1, [1, 1], [1, 1, 2], retained=["p1", "p2"], certificates=["p1", "p2"]), branches=EX, forbidden=["fallback"]),
        b="same as a"))
CASES["C2b_decimal_zero_denominator"] = dict(
    branch="C2", model="MOD; p2 := p1*(0.1 + 0.2 - 0.3)/(0.1 + 0.2 - 0.3)",
    analytic="The written denominator is exactly zero: the expression has no value, under either contract. Simplifying the quotient "
             "to 1 before reading the denominator, or evaluating it in floating point, would hide this.",
    parameters=P4, g=g2, contracts=dict(a=EMPTY(EX + ["domain:empty-proven"]), b="same as a"))
CASES["C2c_scientific_notation_and_coefficient"] = dict(
    branch="C2", model="MOD; p1 := 1e-1 (e-notation); p2 := 3*p1 - 0.3",
    analytic="Contract a: p2 = 3*p1 - 3/10 is not homogeneous: w_p1 = w_p2 = 0, h = 0. Contract b: p1 = 1/10 is held, so w_p1 = 0; "
             "then p2 = 3/10 - 3/10 = 0 exactly, which constrains no weight: h = span(m2), dimension 1, and p2 does not move. In "
             "floating point 3*0.1 - 0.3 = 5.55e-17, p2 would be held at a non-zero value and m2 would be lost wrongly.",
    parameters=P4, g=g2, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [], [], [0, 0], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 0, 0, [0, 0], [0, 0, 2], lost=["p1", "p2"]), branches=EX, forbidden=["fallback"]),
        b=blk("demonstrated reduction", ["p1", "p2"], [m(2)], [m(2)], [1, 1], {"p1": FIX, "p2": ZERO, "k1": FREE, "k2": FREE},
              reg(2, 1, 1, [1, 1], [1, 1, 2], retained=["p2"], lost=["p1"]),
              branches=EX + ["contract-b:fixed-target-substituted"], forbidden=["fallback"])))
e1 = {"p1": 1, "p2": -1}
CASES["C2d_W2_rational_decimal_argument"] = dict(
    branch="C2", model="dx/dt = -p1*p2*x; p2 := exp(0.5*p1)",
    analytic="As B7a with the coefficient 1/2. Witness e1 = {p1: 1, p2: -1} at p1 = 1, p2 = e^(1/2), lambda = 2: the scaled p2 is "
             "e^(1/2)/2 and the relation requires e. With t = e^(1/2): t/2 - t^2 is not the zero function, so rule W2 applies with "
             "exact numbers throughout. Global cap 1 = dim L: closure. The witness record must contain no floating-point number.",
    parameters=["p1", "p2"], g=[e1, {"x": 1}], contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [e1, {"x": 1}], [{"x": 1}], [1, 1], {"p1": FREE, "p2": UNR},
              reg(2, 1, 1, [1, 1], [0, 0, 1], lost=["p1", "p2"], cap=1), reg(1, 0, 0, [0, 0], [0, 0, 1], lost=["p1", "p2"], cap=0),
              reason="witness closure", cap=1, closure=True, witness=dict(in_span=[e1]),
              branches=EX + ["witness:extended-search", "cap:restricted-first-branch"], forbidden=["fallback"]),
        b="same as a"),
    cap_trace_O_abs=dict(branch="first", witness_in_restricted_upper=True, dim_restricted_upper_before_closure=1),
    witness_values_exact=True,
    verification=[
        dict(name="explicit witness, exact decimal argument", direction=e1, lam=2, point={"p1": "1", "p2": "exp(1/2)", "x": "1"},
             expect=dict(verified=True, member_of_U=True, member_of_restricted_upper=True, violated_relation_target="p2",
                         scaled_target_value="exp(1/2)/2", value_the_relation_requires="E",
                         cap=1, closure=True, dim_h=[1, 1], O_abs_cap=0, O_abs_dim_h=[0, 0], O_abs_cap_branch="first")),
        dict(name="negative control: a direction of h is not a witness", direction={"x": 1}, lam=2, point={"p1": "1", "p2": "exp(1/2)", "x": "1"},
             expect=dict(verified=False, cap=None, dim_h=[1, 2], O_abs_cap=None, O_abs_dim_h=[0, 1]))])
CASES["C2e_W2_irrational_argument"] = dict(
    branch="C2", model="dx/dt = -p1*p2*x; p2 := exp(pi*p1)",
    analytic="h = span({x: 1}), dimension 1, as in B7a. At the admissible point the exponential argument is pi, which is not "
             "rational after exact evaluation: rule W2 does not apply and no witness may be issued. Required: no witness, no cap, "
             "[1, 2]. This is a loss of resolution accepted by the ruling, not a fallback.",
    parameters=["p1", "p2"], g=[e1, {"x": 1}], contracts=dict(
        a=blk("unresolved", ["p2"], [e1, {"x": 1}], [{"x": 1}], [1, 2], {"p1": FREE, "p2": UNR},
              reg(2, 1, 2, [1, 2], [0, 1, 1], unresolved=["p1", "p2"]), reg(1, 0, 1, [0, 1], [0, 1, 1], unresolved=["p1", "p2"]),
              reason="non-rational", branches=EX, forbidden=["fallback", "witness:extended-search", "witness:frozen-search"]),
        b="same as a"),
    cap_trace_O_abs=dict(branch="none", witness_in_restricted_upper=None, dim_restricted_upper_before_closure=1),
    verification=[
        dict(name="rule W2 must reject an irrational exponential argument", direction=e1, lam=2, point={"p1": "1", "p2": "exp(pi)", "x": "1"},
             expect=dict(verified=False, cap=None, dim_h=[1, 2], O_abs_cap=None, O_abs_dim_h=[0, 1]))])
CASES["C2f_literal_without_exact_value"] = dict(
    branch="C2", model="MOD; p2 := p1 + NaN",
    analytic="NaN has no exact value. Exact interpretation of the assignment cannot be established: required fallback, no "
             "classification of the assignment, no emptiness claim, no certificate. [0, 2].",
    parameters=P4, g=g2, contracts=dict(
        a=blk("unresolved", [], g2, [], [0, 2], allp(P4, UNR), reg(2, 0, 2, [0, 2], [0, 2, 2], unresolved=["p1", "p2"]),
              reason_contains=["exact value"], joint="not established", branches=["literals:unavailable", "fallback"], forbidden=EX),
        b="same as a"))
CASES["C2g_literal_longer_than_a_double"] = dict(
    branch="C2", model="MOD; p2 := p1 + (0.1000000000000000000001 - 0.1)   (the first literal has 22 significant digits)",
    analytic="As decimal numbers the difference is 10^-22, not zero: p2 = p1 + 10^-22 is not homogeneous, w_p1 = w_p2 = 0, h = 0. "
             "libSBML stores both literals as the same double and prints the formula as p1 + (0.1 - 0.1); reading the printed formula, "
             "even with exact rational parsing, gives p2 = p1 and keeps a direction wrongly. Only the source text of the file gives the "
             "declared value.",
    parameters=P4, g=g2, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [], [], [0, 0], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 0, 0, [0, 0], [0, 0, 2], lost=["p1", "p2"]), branches=EX, forbidden=["fallback"]),
        b="same as a"))

RULE_W2_CONTROLS = [   # parse "exact": read with exact rationals; parse "float": the decimal literals are floating-point numbers
    dict(expression="E/2 - exp(2)", parse="exact", proved_nonzero=True), dict(expression="2*E - E", parse="exact", proved_nonzero=True),
    dict(expression="2*exp(1/2) - E", parse="exact", proved_nonzero=True), dict(expression="3 - 2", parse="exact", proved_nonzero=True),
    dict(expression="1/(E + 1)", parse="exact", proved_nonzero=True), dict(expression="exp(1/2) - 8/5", parse="exact", proved_nonzero=True),
    dict(expression="1/10 - 3/10", parse="exact", proved_nonzero=True),
    dict(expression="exp(2) - E**2", parse="exact", proved_nonzero=False), dict(expression="E - E", parse="exact", proved_nonzero=False),
    dict(expression="0", parse="exact", proved_nonzero=False), dict(expression="1/(E + 1) - 1/(E + 1)", parse="exact", proved_nonzero=False),
    dict(expression="sqrt(2) - 1", parse="exact", proved_nonzero=False), dict(expression="pi - 3", parse="exact", proved_nonzero=False),
    dict(expression="exp(sqrt(2)) - 1", parse="exact", proved_nonzero=False), dict(expression="log(2) - 1", parse="exact", proved_nonzero=False),
    dict(expression="exp(pi) - 1", parse="exact", proved_nonzero=False), dict(expression="exp(E) - 1", parse="exact", proved_nonzero=False),
    dict(expression="exp(0.5) - 1.6", parse="float", proved_nonzero=False), dict(expression="E - 2.718281828459045", parse="float", proved_nonzero=False),
    dict(expression="0.1 - 0.3", parse="float", proved_nonzero=False), dict(expression="exp(1/2) - 1.6", parse="float", proved_nonzero=False)]
LITERAL_READER_CONTROLS = [   # source text of one number -> its exact value, or "unavailable"
    dict(source="cn", type="real", text="0.1", exact="1/10"), dict(source="cn", type="real", text=" 0.3 ", exact="3/10"),
    dict(source="cn", type="real", text="0.1000000000000000000001", exact="1000000000000000000001/10000000000000000000000"),
    dict(source="cn", type="real", text="2.5e-1", exact="1/4"), dict(source="cn", type="real", text="-.5", exact="-1/2"),
    dict(source="cn", type="real", text="1E3", exact="1000"),
    dict(source="cn", type="e-notation", text=["1", "-1"], exact="1/10"), dict(source="cn", type="e-notation", text=["2.5", "3"], exact="2500"),
    dict(source="cn", type="integer", text="3", exact="3"), dict(source="cn", type="rational", text=["1", "3"], exact="1/3"),
    dict(source="cn", type="rational", text=["1", "0"], exact="unavailable"),
    dict(source="cn", type="real", text="NaN", exact="unavailable"), dict(source="cn", type="real", text="INF", exact="unavailable"),
    dict(source="cn", type="real", text="-INF", exact="unavailable"), dict(source="cn", type="real", text="0x10", exact="unavailable"),
    dict(source="attribute", type="double", text="0.5", exact="1/2"), dict(source="attribute", type="double", text="1e-15", exact="1/1000000000000000"),
    dict(source="attribute", type="double", text="NaN", exact="unavailable")]

GUARD_CONTROLS = [   # internal consistency guards; a well-formed file cannot trigger them, so they are tested at function level only
    dict(guard="exact value against the double libSBML holds", exact="1/10", libsbml_double=0.1, outcome="consistent"),
    dict(guard="exact value against the double libSBML holds", exact="1/10", libsbml_double=0.2, outcome="unavailable"),
    dict(guard="exact value against the double libSBML holds", exact="1000000000000000000001/10000000000000000000000", libsbml_double=0.1, outcome="consistent"),
    dict(guard="number of <cn> elements against numeric nodes of the tree", cn_elements=2, numeric_nodes=1, outcome="unavailable"),
    dict(guard="number of <cn> elements against numeric nodes of the tree", cn_elements=3, numeric_nodes=3, outcome="consistent"),
    dict(guard="assigned value of a fixed exponent against the value the engine used", assigned="2", engine_value=2.0, outcome="consistent"),
    dict(guard="assigned value of a fixed exponent against the value the engine used", assigned="3", engine_value=2.0, outcome="fallback")]

REGRESSION = dict(
    suite_of_22_models="4,688 of 4,688 compared values per engine against expectations v2 with erratum E1",
    branch_suite_of_16_models="2,332 of 2,332 compared values per engine against branch expectations v1, with its tags, verifications, tally and "
                              "the 13 controls of rule W2 that it lists",
    outputs_against_v0_2="every field wrapper v0.2 wrote for the 176 regression blocks and the 128 branch blocks is unchanged, except the list "
                         "`branches`, which may only gain tags of this list: literals:exact, known:argument-substituted",
    harness_and_engine="frozen harness control as data; engine v4.3 as side T with only the differences written down beforehand; mutation and "
                       "control rows 66/0/0 in both suite runs; E3 qualified on fixtures; integrity before and after")
CRITERION = [
    "Every item of `regression` holds.",
    "Every compared value of every corrective block is as expected, for engines v4.3 and v4.5, both SBML levels, both contracts.",
    "Every required branch tag is present and every forbidden tag absent in every corrective block.",
    "Every witness verification gives the expected result, and where `witness_values_exact` is set the witness record contains no "
    "floating-point number.",
    "Every control of rule W2, every control of the literal reader and every guard control gives the expected result.",
    "No expression on an exact path of any block (assignment, written denominator, known value, witness) contains a floating-point number.",
    "C1 and C2 are each qualified only if every value, tag, verification and control of their cases is as expected. There is no partial pass.",
]
DOC = dict(version="corrective expectations v1", date="2026-12-12", status="hand-derived; hashed before wrapper v0.3 exists; returned for approval before implementation",
           scope="the two defects of owner ruling D2 only: C1 (assignments that target a known quantity) and C2 (exact numerical literals)",
           levels=["L2V4", "L3V1"], contracts={"a": "K-IA(a): dependency-preserving, value-relaxed", "b": "K-IA(b): initial-assignment-preserving"},
           comparison=dict(same_as="branch expectations v1 (bases as subspaces; witness in_span; sorted lists; reason or reason_contains; absent keys)",
                           added="witness_values_exact: no floating-point number in the witness record"),
           interpretation="A numerical literal denotes its decimal value exactly, as written in the file. This is the declared decimal-rational "
                          "interpretation of ruling D2. It is not what a simulator computes with doubles: the two differ in cases C2a, C2c and C2g.",
           new_tags=["known-target:dependency", "known-target:value-set", "known:argument-substituted", "literals:exact", "literals:unavailable"],
           criterion=CRITERION, regression=REGRESSION, rule_W2_controls=RULE_W2_CONTROLS, literal_reader_controls=LITERAL_READER_CONTROLS, guard_controls=GUARD_CONTROLS, cases=CASES)

# ---- arithmetic check of the typed values (no model, no wrapper)
problems = []
for name, c in CASES.items():
    for key in ("a", "b"):
        b = c["contracts"][key]
        if isinstance(b, str) or "absent" in b:
            continue
        r, o = b["regimes"]["O-alg/O-rel"], b["regimes"]["O-abs"]
        eff = len(b["L"]) if b["closure"] else len(b["U"])
        chk = [(len(c["g"]) == r["dim_g"], "dim g"), (len(b["L"]) == r["dim_L"] == b["dim_h"][0], "dim L"), (eff == r["dim_U"], "dim U"),
               (b["dim_h"][1] == (min(len(b["U"]), b["cap"]) if b["cap"] is not None else len(b["U"])), "dim h high"),
               (r["dim_h"] == b["dim_h"], "regime dim h"), (r["cap"] == b["cap"], "regime cap"),
               (b["closure"] == (b["cap"] is not None and b["cap"] == len(b["L"])), "closure"),
               (set(b["movement"]) == set(c["parameters"]), "movement keys"), (set(b["in_scope"]) <= set(c["parameters"]), "scope"),
               (r["R"] is None or (r["R"][0] <= r["R"][1] <= r["R"][2]), "R order"), (o["dim_L"] <= o["dim_h"][1] <= o["dim_U"] <= o["dim_g"], "abs order"),
               (set(r["certificates"]) <= set(r["retained"]), "certificates in retained"),
               (not (set(r["retained"]) & set(r["lost"])) and not (set(r["retained"]) & set(r["unresolved"])) and not (set(r["lost"]) & set(r["unresolved"])), "disjoint lists"),
               (("fallback" in b["branches_required"]) <= (len(b["L"]) == 0 and len(b["U"]) == len(c["g"]) and not r["certificates"] and not r["lost"]), "fallback shape")]
        problems += [f"{name} {key}: {w}" for ok, w in chk if not ok]
if problems:
    sys.exit("ARITHMETIC PROBLEMS, nothing written: " + "; ".join(problems))
json.dump(DOC, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print(len(CASES), "cases;", sum(1 for c in CASES.values() for k in "ab" if not isinstance(c["contracts"][k], str)), "typed contract blocks;",
      sum(len(c.get("verification", [])) for c in CASES.values()), "witness verifications;", len(RULE_W2_CONTROLS), "controls of rule W2;",
      len(LITERAL_READER_CONTROLS), "controls of the literal reader;", len(GUARD_CONTROLS), "guard controls; arithmetic problems: 0")
