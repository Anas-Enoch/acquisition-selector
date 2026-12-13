#!/usr/bin/env python3
"""write_branch_expectations_v1.py — hand-derived expectations for the sixteen targeted branch cases (owner directive of
2026-12-12, "Final Targeted Branch Qualification"). Every value below is typed by hand from the analysis in
BRANCH_EXPECTATIONS_v1.md. No wrapper and no TORUS engine is imported; the only computation is the arithmetic check at
the end (dimensions against the typed bases). Written and hashed BEFORE wrapper v0.2 exists.

usage: write_branch_expectations_v1.py OUT_JSON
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

# ---------------------------------------------------------------------------------------------------------------- B1
g = [m(1)]
CASES["B1a_auxiliary_free"] = dict(
    branch="B1", model="ONE: dx1/dt = p1 - k1*x1; global parameter q = 3 (constant, in no rate law); p1 := 2*q",
    analytic="q is a free parameter of the model, so it may scale with p1: h = g, dimension 1, under both contracts.",
    parameters=["p1", "k1"], g=g, contracts=dict(
        a=blk("certified compatible", ["p1"], [m(1)], [m(1)], [1, 1], {"p1": UNR, "k1": FREE},
              reg(1, 1, 1, [1, 1], [1, 1, 1], retained=["p1"]), branches=["aux:free"], forbidden=["fallback"]),
        b="same as a"))
CASES["B1b_auxiliary_fixed_by_assignment"] = dict(
    branch="B1", model="ONE; global parameter q in no rate law; q := 3; p1 := 2*q",
    analytic="q is fixed by its own value-setting assignment and is eliminated: p1 := 6. Contract a relaxes values: h = g. "
             "Contract b holds p1 at 6: w_p1 = 0, h = 0. This is the fixed, non-zero auxiliary of the directive.",
    parameters=["p1", "k1"], g=g, contracts=dict(
        a=blk("certified compatible", [], [m(1)], [m(1)], [1, 1], {"p1": FREE, "k1": FREE},
              reg(1, 1, 1, [1, 1], [1, 1, 1], retained=["p1"], certificates=["p1"]), reason="no assignment in scope",
              branches=["aux-target:value-set-substituted"], forbidden=["fallback"]),
        b=blk("demonstrated reduction", ["p1"], [], [], [0, 0], {"p1": FIX, "k1": FREE},
              reg(1, 0, 0, [0, 0], [0, 0, 1], lost=["p1"]), branches=["aux-target:value-set-substituted"], forbidden=["fallback"])))
CASES["B1c_auxiliary_unresolved"] = dict(
    branch="B1", model="ONE; species s0 (boundary, constant, in no reaction and no rate law); p1 := 2*s0",
    analytic="Whether the quantity of s0 may scale is not established by the contract. Conservative fallback: L = 0, U = g. "
             "The true dimension is 1 if s0 is free and 0 if it is held; both lie in [0, 1].",
    parameters=["p1", "k1"], g=g, contracts=dict(
        a=blk("unresolved", ["p1"], [m(1)], [], [0, 1], {"p1": UNR, "k1": UNR}, reg(1, 0, 1, [0, 1], [0, 1, 1], unresolved=["p1"]),
              reason_contains=["auxiliary symbol"], joint="not established", branches=["aux:unresolved", "fallback"]),
        b="same as a"))

# ---------------------------------------------------------------------------------------------------------------- B2
g = [m(1), m(2)]
P4 = ["p1", "k1", "p2", "k2"]
B2 = lambda tag, what: dict(
    a=blk("unresolved", ["p2"], [m(1), m(2)], [], [0, 2], allp(P4, UNR), reg(2, 0, 2, [0, 2], [0, 2, 2], unresolved=["p1", "p2"]),
          reason_contains=["dependencies not enumerated"], joint="not established", branches=[tag, "fallback"]),
    b="same as a")
CASES["B2a_rule_defined_symbol"] = dict(
    branch="B2", model="MOD: dx_i/dt = p_i - k_i*x_i, i = 1, 2; parameter r with assignment rule r = 2*k1; p2 := 3*r",
    analytic="Following the rule, p2 = 6*k1 and w_k1 = 0 on g, so h = span(m1), dimension 1. The wrapper does not follow rules: "
             "it must give L = 0 and U = g and no certificate. 1 lies in [0, 2].",
    parameters=P4, g=g, contracts=B2("deps:rule-defined", "rule"))
CASES["B2b_function_call"] = dict(
    branch="B2", model="MOD; function definition f(a) = 2*a; p2 := f(p1)",
    analytic="Expanding f, p2 = 2*p1 and h = span(m1 + m2), dimension 1. The wrapper does not expand function definitions: "
             "L = 0, U = g, no certificate. 1 lies in [0, 2].",
    parameters=P4, g=g, contracts=B2("deps:function-call", "function"))

# ---------------------------------------------------------------------------------------------------------------- B3
CASES["B3a_identically_zero_restriction"] = dict(
    branch="B3", model="MOD; p2 := p1/(p1 - p1)",
    analytic="The written denominator is identically zero: the expression has no value at any configuration, under either "
             "contract. It is not a value-setting assignment. No interval, ratio or regime output exists.",
    parameters=P4, g=g, contracts=dict(a=EMPTY(["domain:empty-proven"]), b="same as a"))

# ---------------------------------------------------------------------------------------------------------------- B4
g3 = [m(1), m(2), m(3)]
P6 = ["p1", "k1", "p2", "k2", "p3", "k3"]
CASES["B4a_exp_denominator_retained_direction"] = dict(
    branch="B4", model="MOD3: three modules; p2 := p3/(exp(p1) + 1)",
    analytic="h requires w_p1 = 0 and w_p2 = w_p3: h = span(m2 + m3), dimension 1. Along m2 + m3 the value of p1 does not change, "
             "so the written restriction exp(p1) + 1 != 0 and the dependency are both preserved: the retained direction is justified. "
             "The joint domain is not established (exp inside a denominator), so U = g. The frozen witness search needs a "
             "single-term residual and the denominator c + 1 has two terms: no witness, no cap.",
    parameters=P6, g=g3, contracts=dict(
        a=blk("unresolved", ["p2"], g3, [{"p2": 1, "x2": 1, "p3": 1, "x3": 1}], [1, 3], allp(P6, UNR),
              reg(3, 1, 3, [1, 3], [1, 3, 3], retained=["p2", "p3"], unresolved=["p1"]),
              reason_contains=["non-rational", "joint domain not established"], joint="not established",
              branches=["exp-in-denominator"], forbidden=["fallback"]),
        b="same as a"))
CASES["B4b_exp_denominator_binding_restriction"] = dict(
    branch="B4", model="MOD3; p2 := p3*(exp(p1) - p3)/(exp(p1) - p3)",
    analytic="In lowest terms p2 = p3 on the domain exp(p1) != p3. A scaling of p3 moves an admissible point onto the excluded "
             "set, and so does a scaling of p1: on a positive base domain h = 0. Without the restriction the direction m2 + m3 "
             "would be kept; reading the restriction must drop it: L = 0. U = g (joint domain not established).",
    parameters=P6, g=g3, contracts=dict(
        a=blk("unresolved", ["p2"], g3, [], [0, 3], allp(P6, UNR), reg(3, 0, 3, [0, 3], [0, 3, 3], unresolved=["p1", "p2", "p3"]),
              reason_contains=["domain", "joint domain not established"], joint="not established",
              branches=["exp-in-denominator"], forbidden=["fallback"]),
        b="same as a"))

# ---------------------------------------------------------------------------------------------------------------- B5
a1, a2, a3, a4 = {"r1::k": 1, "x1": 1}, {"r2::k": 1, "x2": 1}, {"k": 1, "x3": 1}, {"r1__k": 1, "x4": 1}
PL = ["k", "d1", "d2", "d3", "r1::k", "r2::k"]
mv = allp(PL, FREE); mv["k"] = DEP
CASES["B5a_local_parameters_shared_name"] = dict(
    branch="B5", model="dx_i/dt = k - d_i*x_i, i = 1, 2, 3; in r1 and r2 the symbol k is reaction-local, in r3 it is the global k; k := 2*d3",
    analytic="The assignment targets the global k only: w_k = w_d3 = 0 on g. h = span(a1, a2), dimension 2: the two local "
             "directions are kept and the global one is lost. An implementation that maps the name k to a local parameter loses "
             "the wrong direction.",
    parameters=PL, g=[a1, a2, a3], contracts=dict(
        a=blk("demonstrated reduction", ["k"], [a1, a2], [a1, a2], [2, 2], mv,
              reg(3, 2, 2, [2, 2], [2, 2, 3], retained=["r1::k", "r2::k"], lost=["k"], certificates=["r1::k", "r2::k"]),
              branches=["local-parameters:injective"], forbidden=["fallback"]),
        b="same as a"))
PX = PL + ["d4", "r1__k"]
CASES["B5b_local_parameter_collision"] = dict(
    branch="B5", model="As B5a, with a fourth module dx4/dt = r1__k - d4*x4 whose production parameter is the GLOBAL parameter "
                       "named r1__k; r1__k := 2*d4",
    analytic="Truth: w_r1__k = w_d4 = 0, h = span(a1, a2, a3), dimension 3. Wrapper v0.1 writes the local parameter r1::k as the "
             "symbol r1__k, the same symbol as the global parameter: the mapping is not injective and the constraint can land on "
             "the wrong coordinate. Required: detect it, L = 0, U = g, no certificate and no exclusion. 3 lies in [0, 4].",
    parameters=PX, g=[a1, a2, a3, a4], contracts=dict(
        a=blk("unresolved", ["r1__k"], [a1, a2, a3, a4], [], [0, 4], allp(PX, UNR),
              reg(4, 0, 4, [0, 4], [0, 4, 4], unresolved=["k", "r1::k", "r1__k", "r2::k"]),
              reason_contains=["symbol mapping not injective"], joint="not established", branches=["symbols:non-injective", "fallback"]),
        b="same as a"))

# ---------------------------------------------------------------------------------------------------------------- B6
SUB = ["contract-b:fixed-target-substituted"]
CASES["B6a_fixed_target_downstream"] = dict(
    branch="B6", model="MOD; p1 := 3; p2 := 2*p1",
    analytic="Contract a: the value of p1 is relaxed, p2 = 2*p1 stays: h = span(m1 + m2), dimension 1. Contract b: p1 = 3 and then "
             "p2 = 6 are both held: w_p1 = w_p2 = 0, h = 0.",
    parameters=P4, g=g, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [m(1, 2)], [m(1, 2)], [1, 1], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 1, 1, [1, 1], [1, 1, 2], retained=["p1", "p2"], certificates=["p1", "p2"]), forbidden=["fallback"]),
        b=blk("demonstrated reduction", ["p1", "p2"], [], [], [0, 0], {"p1": FIX, "p2": FIX, "k1": FREE, "k2": FREE},
              reg(2, 0, 0, [0, 0], [0, 0, 2], lost=["p1", "p2"]), branches=SUB, forbidden=["fallback"])))
CASES["B6b_fixed_target_chain"] = dict(
    branch="B6", model="MOD3; p1 := 3; p2 := 2*p1; p3 := p2 + p1",
    analytic="Contract a: w_p2 = w_p1 and w_p3 = w_p2 = w_p1: h = span(m1 + m2 + m3), dimension 1. Contract b: 3, 6, 9 are held one "
             "after the other: h = 0.",
    parameters=P6, g=g3, contracts=dict(
        a=blk("demonstrated reduction", ["p2", "p3"], [m(1, 2, 3)], [m(1, 2, 3)], [1, 1],
              {"p1": FREE, "p2": DEP, "p3": DEP, "k1": FREE, "k2": FREE, "k3": FREE},
              reg(3, 1, 1, [1, 1], [1, 1, 3], retained=["p1", "p2", "p3"], certificates=["p1", "p2", "p3"]), forbidden=["fallback"]),
        b=blk("demonstrated reduction", ["p1", "p2", "p3"], [], [], [0, 0],
              {"p1": FIX, "p2": FIX, "p3": FIX, "k1": FREE, "k2": FREE, "k3": FREE},
              reg(3, 0, 0, [0, 0], [0, 0, 3], lost=["p1", "p2", "p3"]), branches=SUB, forbidden=["fallback"])))
CASES["B6c_fixed_target_denominator"] = dict(
    branch="B6", model="MOD; p1 := 1; p2 := 1/(p1 - 1)",
    analytic="Contract a: p2 = 1/(p1 - 1) is not homogeneous: w_p1 = 0 and w_p2 = 0, h = 0. Contract b: p1 is held at 1 and the "
             "written denominator p1 - 1 becomes identically zero: no admissible configuration. The restriction must survive the "
             "substitution.",
    parameters=P4, g=g, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [], [], [0, 0], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 0, 0, [0, 0], [0, 0, 2], lost=["p1", "p2"]), forbidden=["fallback"]),
        b=EMPTY(SUB + ["domain:empty-proven"])))
CASES["B6d_fixed_zero_target_downstream"] = dict(
    branch="B6", model="MOD; p1 := 0; p2 := 2*p1",
    analytic="Contract a: h = span(m1 + m2), dimension 1. Contract b: p1 is held at 0 and p2 at 0; a value of zero constrains the "
             "configuration and not the weight, so h = g, dimension 2, and neither parameter moves.",
    parameters=P4, g=g, contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [m(1, 2)], [m(1, 2)], [1, 1], {"p1": FREE, "p2": DEP, "k1": FREE, "k2": FREE},
              reg(2, 1, 1, [1, 1], [1, 1, 2], retained=["p1", "p2"], certificates=["p1", "p2"]), forbidden=["fallback"]),
        b=blk("certified compatible", ["p1", "p2"], [m(1), m(2)], [m(1), m(2)], [2, 2], {"p1": ZERO, "p2": ZERO, "k1": FREE, "k2": FREE},
              reg(2, 2, 2, [2, 2], [2, 2, 2], retained=["p1", "p2"]), branches=SUB, forbidden=["fallback"])))

# ---------------------------------------------------------------------------------------------------------------- B7
e1, e2 = {"p1": 1, "p2": -1}, {"p3": 1, "p4": -1}
CASES["B7a_restricted_cap_with_closure"] = dict(
    branch="B7", model="dx/dt = -p1*p2*x; p2 := exp(p1)   (the control of the owner's directive)",
    analytic="g = span(e1, {x: 1}) with e1 = {p1: 1, p2: -1}. The relation forces w_p1 = 0 and then w_p2 = 0: h = span({x: 1}), "
             "dimension 1. L = span({x: 1}), U = g. Witness e1 at p1 = 1, p2 = e, x = 1, lambda = 2: scaled p2 is e/2, the relation "
             "requires exp(2). Global cap 2 - 1 = 1 = dim L: closure, h = L. Under absolute observations the restricted upper "
             "algebra is span(e1) before closure and contains the witness: cap min(1, 1 - 1) = 0. NOTE: because the global cap "
             "already closes the interval, the restricted cap does not change the bound in this case; B7b is the case where it does.",
    parameters=["p1", "p2"], g=[e1, {"x": 1}], contracts=dict(
        a=blk("demonstrated reduction", ["p2"], [e1, {"x": 1}], [{"x": 1}], [1, 1], {"p1": FREE, "p2": UNR},
              reg(2, 1, 1, [1, 1], [0, 0, 1], lost=["p1", "p2"], cap=1), reg(1, 0, 0, [0, 0], [0, 0, 1], lost=["p1", "p2"], cap=0),
              reason="witness closure", cap=1, closure=True, witness=dict(in_span=[e1]),
              branches=["witness:extended-search", "cap:restricted-first-branch"], forbidden=["fallback"]),
        b="same as a"),
    cap_trace_O_abs=dict(branch="first", witness_in_restricted_upper=True, dim_restricted_upper_before_closure=1),
    verification=[
        dict(name="explicit witness of the directive", direction=e1, lam=2, point={"p1": "1", "p2": "E", "x": "1"},
             expect=dict(verified=True, member_of_U=True, member_of_restricted_upper=True, violated_relation_target="p2",
                         scaled_target_value="E/2", value_the_relation_requires="exp(2)",
                         cap=1, closure=True, dim_h=[1, 1], O_abs_cap=0, O_abs_dim_h=[0, 0], O_abs_cap_branch="first")),
        dict(name="negative control: a direction of h is not a witness", direction={"x": 1}, lam=2, point={"p1": "1", "p2": "E", "x": "1"},
             expect=dict(verified=False, cap=None, dim_h=[1, 2], O_abs_cap=None, O_abs_dim_h=[0, 1]))])
PE = ["p1", "p2", "p3", "p4"]
CASES["B7b_restricted_cap_without_closure"] = dict(
    branch="B7", model="dx1/dt = -p1*p2*x1, dx2/dt = -p3*p4*x2; p2 := exp(p1); p4 := exp(p3)   (added by the author: see the note in B7a)",
    analytic="g = span(e1, e2, {x1: 1}, {x2: 1}), dimension 4. h = span({x1: 1}, {x2: 1}), dimension 2; under absolute observations "
             "h = 0. L = span({x1: 1}, {x2: 1}), U = g. Any witness gives the global cap 3 > dim L: no closure, dim h in [2, 3]. "
             "Under absolute observations the restricted upper algebra is span(e1, e2), dimension 2. A witness inside it gives the "
             "cap min(3, 2 - 1) = 1 and dim h in [0, 1]; without the first branch of A1 3.4 the bound would be 2. A witness outside "
             "it (e1 + {x1: 1}) gives the inherited cap 3 and the bound 2.",
    parameters=PE, g=[e1, {"x1": 1}, e2, {"x2": 1}], contracts=dict(
        a=blk("unresolved", ["p2", "p4"], [e1, {"x1": 1}, e2, {"x2": 1}], [{"x1": 1}, {"x2": 1}], [2, 3],
              {"p1": FREE, "p2": UNR, "p3": FREE, "p4": UNR},
              reg(4, 2, 4, [2, 3], [0, 2, 2], unresolved=PE, cap=3), reg(2, 0, 2, [0, 1], [0, 1, 2], unresolved=PE, cap=1),
              reason="non-rational", cap=3, witness=dict(in_span=[e1, e2]),
              branches=["witness:extended-search", "cap:restricted-first-branch"], forbidden=["fallback"]),
        b="same as a"),
    cap_trace_O_abs=dict(branch="first", witness_in_restricted_upper=True, dim_restricted_upper_before_closure=2),
    verification=[
        dict(name="witness inside the restricted algebra (first branch)", direction=e1, lam=2,
             point={"p1": "1", "p2": "E", "p3": "1", "p4": "E", "x1": "1", "x2": "1"},
             expect=dict(verified=True, member_of_U=True, member_of_restricted_upper=True, violated_relation_target="p2",
                         scaled_target_value="E/2", value_the_relation_requires="exp(2)",
                         cap=3, closure=False, dim_h=[2, 3], O_abs_cap=1, O_abs_dim_h=[0, 1], O_abs_cap_branch="first")),
        dict(name="witness outside the restricted algebra (second branch)", direction={"p1": 1, "p2": -1, "x1": 1}, lam=2,
             point={"p1": "1", "p2": "E", "p3": "1", "p4": "E", "x1": "1", "x2": "1"},
             expect=dict(verified=True, member_of_U=True, member_of_restricted_upper=False, violated_relation_target="p2",
                         scaled_target_value="E/2", value_the_relation_requires="exp(2)",
                         cap=3, closure=False, dim_h=[2, 3], O_abs_cap=3, O_abs_dim_h=[0, 2], O_abs_cap_branch="second")),
        dict(name="negative control: a direction of h is not a witness", direction={"x1": 1}, lam=2,
             point={"p1": "1", "p2": "E", "p3": "1", "p4": "E", "x1": "1", "x2": "1"},
             expect=dict(verified=False, cap=None, dim_h=[2, 4], O_abs_cap=None, O_abs_dim_h=[0, 2]))])

AGGREGATION = dict(
    what="tally over the 16 targeted blocks of engine v4.3, Level 3 Version 1, contract b",
    blocks=16, by_status={"certified compatible": 2, "demonstrated reduction": 5, "unresolved": 7, "no admissible configuration": 2},
    with_interval=14, without_interval=["B3a_identically_zero_restriction", "B6c_fixed_target_denominator"],
    sum_dim_g=33, sum_dim_h_low=9, sum_dim_h_high=24,
    rule="A block without an interval is counted under its status and listed; it contributes to no sum and no ratio, and no "
         "zero is written in its place. The sums over all 16 blocks equal the sums over the 14 blocks that have an interval.")

CRITERION = [
    "Every condition of the corrective acceptance E1 holds for wrapper v0.2 on the existing suite: integrity before and after; "
    "frozen harness control with no difference as data; engine v4.3 as side T with only the differences written down beforehand; "
    "mutation and control rows 66/0/0 in both suite runs; 4,688 of 4,688 compared values per engine against expectations v2 with "
    "erratum E1; change-of-basis invariance and S3 everywhere; no execution error; E3 qualified.",
    "Every compared value of every targeted block is as expected, for engines v4.3 and v4.5, both SBML levels, both contracts.",
    "Every required branch tag is present and every forbidden tag absent in every targeted block (the branch actually reached).",
    "Every witness verification gives the expected result, including the negative controls and the second-branch control.",
    "The aggregation tally equals the expectation above.",
    "For each of the seven branches the outcome is one of: qualified with analytically justified outputs, or a tested "
    "conservative fallback. A branch with any mismatch is not qualified. There is no partial pass.",
]
DOC = dict(version="branch expectations v1", date="2026-12-12", status="hand-derived; hashed before wrapper v0.2 exists",
           scope="targeted qualification of the seven untested branches of section 6 of CORRECTIVE_ACCEPTANCE_REPORT_E1.md",
           levels=["L2V4", "L3V1"], contracts={"a": "K-IA(a): dependency-preserving, value-relaxed", "b": "K-IA(b): initial-assignment-preserving"},
           comparison=dict(
               bases="g, U, L are compared as subspaces, independently of the basis",
               witness="in_span: the wrapper's witness direction must lie in the span given, be verified and be a member of U",
               lists="in_scope, retained, lost, unresolved, certificates are compared as sorted lists",
               reason="reason: exact string or null; reason_contains: every listed text must occur in the reason",
               absent="absent: the output must not contain these keys",
               not_compared="descriptive fields of each assignment, projections pi_independent and pi_moving_h, timings"),
           auxiliary_classes=dict(
               free="a global parameter that is not the target of a rule or of an initial assignment: TORUS treats every such "
                    "parameter as an unknown that may scale, and neither contract holds its value",
               fixed="a quantity whose value the contract holds: a compartment size, or an auxiliary target of a value-setting "
                     "initial assignment; it is substituted and never remains",
               unresolved="anything else that remains (a species outside the unknowns, a compartment without size, time, an "
                          "unknown identifier): conservative fallback L = 0, U = g"),
           criterion=CRITERION, aggregation=AGGREGATION, cases=CASES)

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
A = AGGREGATION
bb = {n: (c["contracts"]["b"] if not isinstance(c["contracts"]["b"], str) else c["contracts"]["a"]) for n, c in CASES.items()}
have = {n: b for n, b in bb.items() if "absent" not in b}
st = {}
for b in bb.values():
    st[b["status"]] = st.get(b["status"], 0) + 1
agg_ok = (len(bb) == A["blocks"] and st == A["by_status"] and len(have) == A["with_interval"] and sorted(set(bb) - set(have)) == A["without_interval"]
          and sum(len(CASES[n]["g"]) for n in have) == A["sum_dim_g"] and sum(b["dim_h"][0] for b in have.values()) == A["sum_dim_h_low"]
          and sum(b["dim_h"][1] for b in have.values()) == A["sum_dim_h_high"])
if not agg_ok:
    problems.append("aggregation totals")
if problems:
    sys.exit("ARITHMETIC PROBLEMS, nothing written: " + "; ".join(problems))
json.dump(DOC, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print(len(CASES), "cases;", sum(1 for c in CASES.values() for k in "ab" if not isinstance(c["contracts"][k], str)), "typed contract blocks;",
      sum(len(c.get("verification", [])) for c in CASES.values()), "witness verifications; arithmetic problems: 0")
