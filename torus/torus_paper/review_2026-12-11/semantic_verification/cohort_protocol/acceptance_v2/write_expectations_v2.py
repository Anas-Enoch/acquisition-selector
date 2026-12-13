#!/usr/bin/env python3
"""write_expectations_v2.py — wrapper acceptance expectations v2 (hand-derived).

v2 = v1 with every value of v1 unchanged, the field `joint_domain` added to every contract block, the case NC13 added
(amendment A2, section 2) and one sentence added to the engine v4.3 entry. Derivations: ACCEPTANCE_EXPECTATIONS_v1.md and
ACCEPTANCE_EXPECTATIONS_v2_SUPPLEMENT.md.
Every value below was derived by hand. This script only writes
the values to JSON. Its second part is an arithmetic check: from the hand-typed bases of g, L and U it recomputes
ranks, projections, restrictions to w_x = 0 and the parameter lists, and compares them with the hand-typed numbers.
The check does not read any SBML file, does not derive L or U from an assignment, and uses no TORUS code. It can
catch a slip of arithmetic. It cannot catch a wrong derivation of L or U.

usage:  python3 write_expectations_v2.py OUT.json
"""
import json, sys
from fractions import Fraction

# ---------------------------------------------------------------------------------------------- hand-typed values
M1 = {"p1": 1, "x1": 1}; M2 = {"p2": 1, "x2": 1}; M3 = {"p3": 1, "x3": 1}
M12 = {"p1": 1, "x1": 1, "p2": 1, "x2": 1}
MODC = dict(parameters=["p1", "k1", "p2", "k2"], states=["x1", "x2"])
ONEC = dict(parameters=["p1", "k1"], states=["x1"])
TRIVIAL_ABS = dict(dim_g=0, dim_L=0, dim_U=0, cap=None, dim_h=[0, 0], pi_common=dict(g=0, L=0, U=0, h=[0, 0]),
                   pi_independent=dict(g=0, L=0, U=0, h=[0, 0]), pi_moving_h=[0, 0], R=None,
                   retained=[], lost=[], unresolved=[], retained_weight_not_moving=[], certificates=[])


def regime(dim_g, dim_L, dim_U, cap, dim_h, pc, pi, pm, R, retained=(), lost=(), unresolved=(), notmoving=(), certificates=()):
    return dict(dim_g=dim_g, dim_L=dim_L, dim_U=dim_U, cap=cap, dim_h=list(dim_h),
                pi_common=dict(g=pc[0], L=pc[1], U=pc[2], h=list(pc[3])), pi_independent=dict(g=pi[0], L=pi[1], U=pi[2], h=list(pi[3])),
                pi_moving_h=list(pm), R=(None if R is None else list(R)), retained=sorted(retained), lost=sorted(lost),
                unresolved=sorted(unresolved), retained_weight_not_moving=sorted(notmoving), certificates=sorted(certificates))


def rat(target, written, after, num, den="1", content="dependency", form="rational explicit", restrictions=(), auxiliary=False):
    return dict(target=target, written=written, after_elimination_and_constants=after, reduced_numerator=num, reduced_denominator=den,
                content=content, form=form, restriction_polynomials=list(restrictions), auxiliary_target=auxiliary)


# the numbers shared by every case in which MOD loses one direction to an exact relation w_p2 = w_p1
MOD_SUM = dict(in_scope=["p2"], independent_parameters=["p1", "k1", "k2"], movement={"p2": "dependent, rational, not identically zero"},
               U=[M12], L=[M12], witness=None, cap=None, closure=False, dim_h=[1, 1], status="demonstrated reduction", reason=None,
               regimes={"O-alg/O-rel": regime(2, 1, 1, None, (1, 1), (2, 1, 1, (1, 1)), (1, 1, 1, (1, 1)), (1, 1), (1, 1, 2),
                                              retained=["p1", "p2"], certificates=["p1", "p2"]),
                        "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=["p2"])
# MOD with U = span(m1 + m2) and L = 0 because a restriction factor in p1 is not homogeneous
MOD_DOMAIN = dict(in_scope=["p2"], independent_parameters=["p1", "k1", "k2"], movement={"p2": "dependent, rational, not identically zero"},
                  U=[M12], L=[], witness=None, cap=None, closure=False, dim_h=[0, 1], status="unresolved", reason="domain",
                  regimes={"O-alg/O-rel": regime(2, 0, 1, None, (0, 1), (2, 0, 1, (0, 1)), (1, 0, 1, (0, 1)), (0, 1), (0, 1, 2),
                                                 unresolved=["p1", "p2"]),
                           "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])
# MOD with nothing in scope
MOD_FREE = dict(in_scope=[], independent_parameters=["p1", "k1", "p2", "k2"], movement={}, U=[M1, M2], L=[M1, M2], witness=None, cap=None,
                closure=False, dim_h=[2, 2], status="certified compatible", reason="no assignment in scope",
                regimes={"O-alg/O-rel": regime(2, 2, 2, None, (2, 2), (2, 2, 2, (2, 2)), (2, 2, 2, (2, 2)), (2, 2), (2, 2, 2),
                                               retained=["p1", "p2"], certificates=["p1", "p2"]),
                         "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])
ONE_FREE = dict(in_scope=[], independent_parameters=["p1", "k1"], movement={}, U=[M1], L=[M1], witness=None, cap=None, closure=False,
                dim_h=[1, 1], status="certified compatible", reason="no assignment in scope",
                regimes={"O-alg/O-rel": regime(1, 1, 1, None, (1, 1), (1, 1, 1, (1, 1)), (1, 1, 1, (1, 1)), (1, 1), (1, 1, 1),
                                               retained=["p1"], certificates=["p1"]),
                         "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])

E = {}
E["FIA1_sum"] = dict(
    source="fixture set v3", coordinates=dict(parameters=["p1", "p2"], states=["x"]), g=[{"x": 1}],
    assignments=[rat("p2", "2*p1", "2*p1", "2*p1")],
    contracts={"a": dict(in_scope=["p2"], independent_parameters=["p1"], movement={"p2": "dependent, rational, not identically zero"},
                         U=[{"x": 1}], L=[{"x": 1}], witness=None, cap=None, closure=False, dim_h=[1, 1], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 1, 1, None, (1, 1), (0, 0, 0, (0, 0)), (0, 0, 0, (0, 0)), (0, 0), None),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"})
E["FIA2_certificate"] = dict(
    source="fixture set v3", coordinates=dict(parameters=["p1", "p2"], states=["x"]), g=[{"p1": 1, "x": 1}],
    assignments=[rat("p2", "2*p1", "2*p1", "2*p1")],
    contracts={"a": dict(in_scope=["p2"], independent_parameters=["p1"], movement={"p2": "dependent, rational, not identically zero"},
                         U=[], L=[], witness=None, cap=None, closure=False, dim_h=[0, 0], status="demonstrated reduction", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 0, 0, None, (0, 0), (1, 0, 0, (0, 0)), (1, 0, 0, (0, 0)), (0, 0), (0, 0, 1), lost=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"})
E["FIA3_state"] = dict(
    source="fixture set v3", coordinates=dict(parameters=["p"], states=["x"]), g=[{"x": 1}],
    assignments=[rat("p", "x", "x", "x")],
    contracts={"a": dict(in_scope=["p"], independent_parameters=[], movement={"p": "dependent, rational, not identically zero"},
                         U=[], L=[], witness=None, cap=None, closure=False, dim_h=[0, 0], status="demonstrated reduction", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 0, 0, None, (0, 0), (0, 0, 0, (0, 0)), (0, 0, 0, (0, 0)), (0, 0), None),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"})
E["FBD_basis"] = dict(source="fixture set v3", coordinates=MODC, g=[M1, M2], assignments=[rat("p2", "2*p1", "2*p1", "2*p1")],
                      contracts={"a": MOD_SUM, "b": "same as a"})
E["FIA4_chain_mixed"] = dict(
    source="fixture set v3", coordinates=MODC, g=[M1, M2],
    assignments=[rat("q", "c1*p1", "p1", "p1", auxiliary=True), rat("p2", "q + p1", "2*p1", "2*p1")],
    contracts={"a": MOD_SUM, "b": "same as a"})
E["FIA7_chain_elimination"] = dict(
    source="fixture set v3", coordinates=MODC, g=[M1, M2],
    assignments=[rat("q", "p1 + 1", "p1 + 1", "p1 + 1", auxiliary=True), rat("p2", "q - 1", "p1", "p1")],
    contracts={"a": MOD_SUM, "b": "same as a"})
E["FIA5_value_setting"] = dict(
    source="fixture set v3", coordinates=ONEC, g=[M1], assignments=[rat("p1", "2*c1", "2", "2", content="value-setting, nonzero")],
    contracts={"a": ONE_FREE,
               "b": dict(in_scope=["p1"], independent_parameters=["k1"], movement={"p1": "fixed at a nonzero value"}, U=[], L=[], witness=None,
                         cap=None, closure=False, dim_h=[0, 0], status="demonstrated reduction", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 0, 0, None, (0, 0), (1, 0, 0, (0, 0)), (0, 0, 0, (0, 0)), (0, 0), (0, 0, 1), lost=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])})
E["FIA5z_value_zero"] = dict(
    source="fixture set v3", coordinates=ONEC, g=[M1], assignments=[rat("p1", "0*c1", "0", "0", content="value-setting, zero")],
    contracts={"a": ONE_FREE,
               "b": dict(in_scope=["p1"], independent_parameters=["k1"], movement={"p1": "identically zero"}, U=[M1], L=[M1], witness=None,
                         cap=None, closure=False, dim_h=[1, 1], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 1, 1, None, (1, 1), (1, 1, 1, (1, 1)), (0, 0, 0, (0, 0)), (0, 0), (1, 1, 1),
                                                        retained=["p1"], notmoving=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])})
E["FIA6_nonrational"] = dict(
    source="fixture set v3", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "exp(p1)", "exp(p1)", None, None, form="non-rational")],
    contracts={"a": dict(in_scope=["p2"], independent_parameters=["p1", "k1", "k2"], movement={"p2": "unresolved"}, U=[M1, M2], L=[],
                         witness={"p2": 1, "x2": 1}, cap=1, closure=False, dim_h=[0, 1], status="unresolved", reason="non-rational",
                         regimes={"O-alg/O-rel": regime(2, 0, 2, 1, (0, 1), (2, 0, 2, (0, 1)), (1, 0, 1, (0, 1)), (0, 1), (0, 1, 2),
                                                        unresolved=["p1", "p2"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"},
    analytic="h = 0: differentiating the relation gives w_p2 = p1*w_p1 for every admissible p1. Never an output of the wrapper.")

E["NC01_cancelled_factor_restricting"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "p1*(p1 - 1)/(p1 - 1)", "p1*(p1 - 1)/(p1 - 1)", "p1", restrictions=["p1 - 1"])],
    contracts={"a": MOD_DOMAIN, "b": "same as a"},
    analytic="On a base domain where some admissible p1 can be scaled to 1 (for example p1 > 0), h = 0. Never an output of the wrapper.")
E["NC02_cancelled_factor_no_real_zero"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "p1*(p1^2 + 1)/(p1^2 + 1)", "p1*(p1^2 + 1)/(p1^2 + 1)", "p1", restrictions=["p1^2 + 1"])],
    contracts={"a": MOD_DOMAIN, "b": "same as a"},
    analytic="Over real configurations the factor has no zero and h = U, dimension 1. The wrapper must give the same outputs as for NC01.")
E["NC03_nested_denominator_harmless"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "1/(1/p1)", "1/(1/p1)", "p1", restrictions=["p1"])],
    contracts={"a": MOD_SUM, "b": "same as a"})
E["NC04_nested_denominator_restricting"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "1/(1/(p1 - 1)) + 1", "1/(1/(p1 - 1)) + 1", "p1", restrictions=["p1 - 1"])],
    contracts={"a": MOD_DOMAIN, "b": "same as a"})
E["NC05_identically_zero_expression"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "p1 - p1", "p1 - p1", "0", content="value-setting, zero")],
    contracts={"a": MOD_FREE,
               "b": dict(in_scope=["p2"], independent_parameters=["p1", "k1", "k2"], movement={"p2": "identically zero"}, U=[M1, M2], L=[M1, M2],
                         witness=None, cap=None, closure=False, dim_h=[2, 2], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": regime(2, 2, 2, None, (2, 2), (2, 2, 2, (2, 2)), (1, 1, 1, (1, 1)), (1, 1), (2, 2, 2),
                                                        retained=["p1", "p2"], notmoving=["p2"], certificates=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])})
E["NC06_target_from_initial_state"] = dict(
    source="acceptance cases v1", coordinates=ONEC, g=[M1], assignments=[rat("p1", "x1", "x1", "x1")],
    contracts={"a": dict(in_scope=["p1"], independent_parameters=["k1"], movement={"p1": "dependent, rational, not identically zero"},
                         U=[M1], L=[M1], witness=None, cap=None, closure=False, dim_h=[1, 1], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 1, 1, None, (1, 1), (1, 1, 1, (1, 1)), (0, 0, 0, (0, 0)), (1, 1), (1, 1, 1),
                                                        retained=["p1"], certificates=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=["p1"]),
               "b": "same as a"})
KU_ALL = {"k": 1, "u": -1, "x": 1}
E["NC07_observation_restricted"] = dict(
    source="acceptance cases v1", coordinates=dict(parameters=["k", "u"], states=["x"]), g=[{"k": 1, "u": -1}, {"x": 1}],
    assignments=[rat("k", "2*x", "2*x", "2*x")],
    contracts={"a": dict(in_scope=["k"], independent_parameters=["u"], movement={"k": "dependent, rational, not identically zero"},
                         U=[KU_ALL], L=[KU_ALL], witness=None, cap=None, closure=False, dim_h=[1, 1], status="demonstrated reduction", reason=None,
                         regimes={"O-alg/O-rel": regime(2, 1, 1, None, (1, 1), (1, 1, 1, (1, 1)), (1, 1, 1, (1, 1)), (1, 1), (1, 1, 1),
                                                        retained=["k", "u"], certificates=["k", "u"]),
                                  "O-abs": regime(1, 0, 0, None, (0, 0), (1, 0, 0, (0, 0)), (1, 0, 0, (0, 0)), (0, 0), (0, 0, 1), lost=["k", "u"])},
                         dependent_targets_changing_along_L=["k"]),
               "b": "same as a"})
E["NC08_witness_closure"] = dict(
    source="acceptance cases v1", coordinates=ONEC, g=[M1],
    assignments=[rat("p1", "exp(k1)", "exp(k1)", None, None, form="non-rational")],
    contracts={"a": dict(in_scope=["p1"], independent_parameters=["k1"], movement={"p1": "unresolved"}, U=[M1], L=[], witness={"p1": 1, "x1": 1},
                         cap=0, closure=True, dim_h=[0, 0], status="demonstrated reduction", reason="witness closure",
                         regimes={"O-alg/O-rel": regime(1, 0, 0, 0, (0, 0), (1, 0, 0, (0, 0)), (0, 0, 0, (0, 0)), (0, 0), (0, 0, 1), lost=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"})
KUG = {"k": 1, "u": -1}
KUP_REG = regime(1, 1, 1, None, (1, 1), (1, 1, 1, (1, 1)), (1, 1, 1, (1, 1)), (1, 1), (1, 1, 1), retained=["k", "u"], certificates=["k", "u"])
E["NC09_new_symmetry_zero_target"] = dict(
    source="acceptance cases v1", coordinates=dict(parameters=["k", "u", "p"], states=["x"]), g=[KUG],
    assignments=[rat("p", "0*c1", "0", "0", content="value-setting, zero")],
    contracts={"a": dict(in_scope=[], independent_parameters=["k", "u", "p"], movement={}, U=[KUG], L=[KUG], witness=None, cap=None, closure=False,
                         dim_h=[1, 1], status="certified compatible", reason="no assignment in scope",
                         regimes={"O-alg/O-rel": KUP_REG, "O-abs": KUP_REG}, dependent_targets_changing_along_L=[]),
               "b": dict(in_scope=["p"], independent_parameters=["k", "u"], movement={"p": "identically zero"}, U=[KUG], L=[KUG], witness=None, cap=None,
                         closure=False, dim_h=[1, 1], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": KUP_REG, "O-abs": KUP_REG}, dependent_targets_changing_along_L=[])},
    analytic="Under contract b the model is dx/dt = -k*u*x and has the further scaling {x: 1}, which is not in g. It must not appear in any output.")
E["NC10_new_symmetry_dependency"] = dict(
    source="acceptance cases v1", coordinates=dict(parameters=["p1", "p2"], states=["x"]), g=[{"x": 1}],
    assignments=[rat("p2", "p1", "p1", "p1")],
    contracts={"a": dict(in_scope=["p2"], independent_parameters=["p1"], movement={"p2": "dependent, rational, not identically zero"},
                         U=[{"x": 1}], L=[{"x": 1}], witness=None, cap=None, closure=False, dim_h=[1, 1], status="certified compatible", reason=None,
                         regimes={"O-alg/O-rel": regime(1, 1, 1, None, (1, 1), (0, 0, 0, (0, 0)), (0, 0, 0, (0, 0)), (0, 0), None),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"},
    analytic="The constrained model is dx/dt = 0 and has the further scaling {p1: 1, p2: 1}, which is not in g. It must not appear in any output.")
E["NC11_mixed_rational_nonrational"] = dict(
    source="acceptance cases v1", coordinates=dict(parameters=["p1", "k1", "p2", "k2", "p3", "k3"], states=["x1", "x2", "x3"]), g=[M1, M2, M3],
    assignments=[rat("p2", "2*p1", "2*p1", "2*p1"), rat("p3", "exp(p1)", "exp(p1)", None, None, form="non-rational")],
    contracts={"a": dict(in_scope=["p2", "p3"], independent_parameters=["p1", "k1", "k2", "k3"],
                         movement={"p2": "dependent, rational, not identically zero", "p3": "unresolved"},
                         U=[M12, M3], L=[], witness={"p3": 1, "x3": 1}, cap=1, closure=False, dim_h=[0, 1], status="unresolved", reason="non-rational",
                         regimes={"O-alg/O-rel": regime(3, 0, 2, 1, (0, 1), (3, 0, 2, (0, 1)), (1, 0, 1, (0, 1)), (0, 1), (0, 1, 3),
                                                        unresolved=["p1", "p2", "p3"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"},
    analytic="h = 0. Never an output of the wrapper.")
E["NC12_value_setting_with_restriction"] = dict(
    source="acceptance cases v1", coordinates=MODC, g=[M1, M2],
    assignments=[rat("p2", "3*(p1 - 1)/(p1 - 1)", "3*(p1 - 1)/(p1 - 1)", "3", content="value-setting, nonzero", restrictions=["p1 - 1"])],
    contracts={"a": MOD_FREE,
               "b": dict(in_scope=["p2"], independent_parameters=["p1", "k1", "k2"], movement={"p2": "fixed at a nonzero value"}, U=[M1], L=[],
                         witness=None, cap=None, closure=False, dim_h=[0, 1], status="unresolved", reason="domain",
                         regimes={"O-alg/O-rel": regime(2, 0, 1, None, (0, 1), (2, 0, 1, (0, 1)), (1, 0, 1, (0, 1)), (0, 1), (0, 1, 2),
                                                        lost=["p2"], unresolved=["p1"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[])})

PQG = {"p1": 1, "p2": 1, "x": 1}
E["NC13_mixed_domain_collapse"] = dict(
    source="acceptance cases v2", coordinates=dict(parameters=["p1", "p2", "p3", "p4"], states=["x"]), g=[PQG],
    assignments=[rat("p3", "1 + sqrt(-(p1 - p2)^2)", "1 + sqrt(-(p1 - p2)^2)", None, None, form="non-rational"),
                 rat("p4", "p1 - p2 + 1", "p1 - p2 + 1", "p1 - p2 + 1")],
    contracts={"a": dict(in_scope=["p3", "p4"], independent_parameters=["p1", "p2"],
                         movement={"p1": "unresolved", "p2": "unresolved", "p3": "unresolved", "p4": "unresolved"},
                         joint_domain="not established", U=[PQG], L=[], witness=None, cap=None, closure=False, dim_h=[0, 1],
                         status="unresolved", reason="non-rational; joint domain not established",
                         regimes={"O-alg/O-rel": regime(1, 0, 1, None, (0, 1), (1, 0, 1, (0, 1)), (1, 0, 1, (0, 1)), (0, 1), (0, 1, 1),
                                                        unresolved=["p1", "p2"]),
                                  "O-abs": TRIVIAL_ABS}, dependent_targets_changing_along_L=[]),
               "b": "same as a"},
    analytic="Over the reals the square root is defined only for p1 = p2, so the admissible set is p1 = p2, p3 = p4 = 1 and h = g, "
             "dimension 1. An implementation that imposes the graph condition of p4 as necessary gives U = 0 and reports p1 and p2 as "
             "lost: that is the error this control must catch. Never an output of the wrapper.")
for _c in E.values():
    for _k in _c["contracts"].values():
        if isinstance(_k, dict):
            _k.setdefault("joint_domain", "established")

ADAPTER_V43 = dict(
    statement="With engine v4.3 in place of the qualified engine, every block verdict on fixture set v3 equals results_v3.json, except block L1-G "
              "on the two files below.",
    affected_files=["FG14_dynamic_species_in_exponent_L2V4.xml", "FG14_dynamic_species_in_exponent_L3V1.xml"],
    derivation="The model is A -> (modifier B), law c1*k1*A^B, and -> B, law c1*k2. v4.3 replaces the exponent symbol B by its model value 2 and "
               "continues. The weight constraints are then linear (w_k1 + w_A = 0, w_k2 = w_B), so no exclusion is raised.",
    expected_engine_status="ok", expected_scanner_classes=["G14"], hand_classes=["G14"], expected_L1G_verdict="FAIL",
    other_blocks_on_these_files="not applicable: fixture set v3 enters the FG files in block L1-G only and holds no other expectation for them",
    basis_for_all_other_files="v4.3 and v4.4 differ by the guard alone; the function bodies load, fix_exponents and weight are identical in v4.4 "
                              "and v4.5; no other fixture has a species in an exponent",
    confidence="likely, not certain: analyze of v4.3 has not been run on these two files",
    acceptance_reading="The two FAIL verdicts are expected block verdicts. Acceptance compares each verdict with its expectation: a FAIL "
                       "that is expected is a match; a PASS there would be the mismatch.")

DOC = dict(version="acceptance expectations v2", date="2026-12-12", status="hand-derived; hashed before any wrapper code", supersedes="acceptance expectations v1 (kept unchanged)",
           scope="quantities of protocol v0.2 with amendments A1 and A2 that the frozen harness does not output",
           contracts={"a": "K-IA(a): dependency-preserving, value-relaxed", "b": "K-IA(b): initial-assignment-preserving"},
           levels=["L2V4", "L3V1"], cases=E, adapter_v43=ADAPTER_V43)

# --------------------------------------------------------------------------- arithmetic check of the typed numbers
def rank(rows):
    M = [[Fraction(v) for v in r] for r in rows if any(r)]
    r = 0
    for c in range(len(M[0]) if M else 0):
        piv = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        M[r] = [v / M[r][c] for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                M[i] = [a - M[i][c] * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def vec(d, coords):
    assert set(d) <= set(coords), (d, coords)
    return [d.get(c, 0) for c in coords]


def restrict(basis, coords, states):
    """Basis of {w in span(basis): w_x = 0 for every state x}, by elimination on the state coordinates."""
    if not basis:
        return []
    B = [vec(b, coords) for b in basis]
    idx = [coords.index(s) for s in states]
    # coefficients c with sum_i c_i * B[i][s] = 0 for all states s
    A = [[Fraction(B[i][s]) for i in range(len(B))] for s in idx]
    n = len(B); piv, r, M = [], 0, [row[:] for row in A]
    for c in range(n):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]; M[r] = [v / M[r][c] for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                M[i] = [a - M[i][c] * b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    out = []
    for f in [c for c in range(n) if c not in piv]:
        coef = [Fraction(0)] * n; coef[f] = Fraction(1)
        for i, c in enumerate(piv):
            coef[c] = -M[i][f]
        out.append([sum(coef[i] * B[i][j] for i in range(n)) for j in range(len(coords))])
    return out


def proj(rows, coords, keep):
    k = [coords.index(c) for c in keep]
    return rank([[r[j] for j in k] for r in rows]) if rows and k else 0


def member(v, rows):
    return rank(rows + [v]) == rank(rows) if rows else not any(v)


problems = []
for name, c in E.items():
    coords = c["coordinates"]["parameters"] + c["coordinates"]["states"]
    P, S = c["coordinates"]["parameters"], c["coordinates"]["states"]
    for key in ("a", "b"):
        k = c["contracts"][key]
        if isinstance(k, str):
            continue
        g = [vec(b, coords) for b in c["g"]]; L = [vec(b, coords) for b in k["L"]]; U0 = [vec(b, coords) for b in k["U"]]
        U = L if k["closure"] else U0
        assert all(member(v, g) for v in U0) and all(member(v, U0) for v in L), (name, key, "L in U in g")
        hi = min(rank(U0), k["cap"]) if k["cap"] is not None else rank(U0)
        if not [rank(L), hi] == k["dim_h"]:
            problems.append((name, key, "dim_h", [rank(L), hi]))
        if k["closure"] != (k["cap"] is not None and k["cap"] == rank(L)):
            problems.append((name, key, "closure"))
        if k["witness"] is not None:
            w = vec(k["witness"], coords)
            if not member(w, U0) or member(w, L) or k["cap"] != rank(U0) - 1:
                problems.append((name, key, "witness or cap"))
        zero = [p for p in P if k["movement"].get(p) == "identically zero"]
        cert = [p for p in P if k["movement"].get(p, "free") in ("free", "dependent, rational, not identically zero", "fixed at a nonzero value")]
        for rname, r in k["regimes"].items():
            if rname == "O-abs":
                gO, LO, UO = restrict(c["g"], coords, S), restrict(k["L"], coords, S), restrict(k["L"] if k["closure"] else k["U"], coords, S)
                wit_in = k["witness"] is not None and member(vec(k["witness"], coords), restrict(k["U"], coords, S))
            else:
                gO, LO, UO = g, L, U
                wit_in = k["witness"] is not None
            cap = None
            if k["cap"] is not None:
                cap = min(k["cap"], rank(restrict(k["U"], coords, S)) - 1) if (rname == "O-abs" and wit_in) else k["cap"]
                if rname == "O-abs" and not UO:
                    cap = None
            def ivl(keep, keep_hi=None):
                lo = proj(LO, coords, keep); h_ = proj(UO, coords, keep_hi or keep)
                return [lo, min(h_, cap) if cap is not None else h_]
            want = dict(dim_g=rank(gO), dim_L=rank(LO), dim_U=rank(UO), cap=cap,
                        dim_h=[rank(LO), min(rank(UO), cap) if cap is not None else rank(UO)],
                        pi_common=dict(g=proj(gO, coords, P), L=proj(LO, coords, P), U=proj(UO, coords, P), h=ivl(P)),
                        pi_independent=dict(g=proj(gO, coords, k["independent_parameters"]), L=proj(LO, coords, k["independent_parameters"]),
                                            U=proj(UO, coords, k["independent_parameters"]), h=ivl(k["independent_parameters"])),
                        pi_moving_h=ivl(cert, [p for p in P if p not in zero]))
            dg = want["pi_common"]["g"]
            want["R"] = None if dg == 0 else want["pi_common"]["h"] + [dg]
            nz = lambda rows, p: any(r[coords.index(p)] != 0 for r in rows)
            want["retained"] = sorted(p for p in P if nz(LO, p))
            want["lost"] = sorted(p for p in P if nz(gO, p) and not nz(UO, p))
            want["unresolved"] = sorted(p for p in P if nz(gO, p) and nz(UO, p) and not nz(LO, p))
            want["retained_weight_not_moving"] = sorted(p for p in want["retained"] if p in zero)
            for f, v in want.items():
                if not r[f] == v:
                    problems.append((name, key, rname, f, "typed", r[f], "recomputed", v))
            if rname == "O-alg/O-rel" or rank(gO):
                wantc = sorted(p for p in want["retained"] if p in cert)
                if not r["certificates"] == wantc:
                    problems.append((name, key, rname, "certificates", r["certificates"], wantc))
json.dump(DOC, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print(len(E), "cases;", sum(1 for c in E.values() for k in c["contracts"].values() if not isinstance(k, str)), "contract blocks typed;",
      "arithmetic problems:", len(problems))
for p in problems:
    print("  ", p)
