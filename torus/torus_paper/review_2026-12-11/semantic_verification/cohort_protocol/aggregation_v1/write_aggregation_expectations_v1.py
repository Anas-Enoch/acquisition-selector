#!/usr/bin/env python3
"""write_aggregation_expectations_v1.py — hand-derived expectations for the qualification of the production aggregation
(specification v0.2, ruling D5). Every per-model fact and every headline cell below is typed by hand from the design of the
synthetic population (build_synthetic_records_v1.py) and the frozen per-case values. No aggregation code exists when this runs,
and none is imported. Two checks follow the typed values:
  1. cross-check: the typed ratio triples (lo, hi, d) of the 14 sourced models equal the frozen hand expectations of their
     source cases (acceptance v2 with E1, branch v1, corrective v1); the two models without initial assignment are checked
     against the input-building payloads, which have no frozen expectation;
  2. arithmetic check: headline cells recomputed from the typed per-model facts with plain loops (not the aggregator).
usage: write_aggregation_expectations_v1.py OUT_JSON"""
import json, sys
from fractions import Fraction as Q

PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
F = lambda m: m + "_L3V1.xml"
CC, DR, UN, NAC, MISS = "certified compatible", "demonstrated reduction", "unresolved", "no admissible configuration", "missing or not computed"
STATUSES = [CC, DR, UN, NAC, MISS]
NOIA, NONE, IN, NE = "no initial assignment", "assignments present, none in scope", "assignments in scope", "scope not established"
SCOPES = [NOIA, NONE, IN, NE]
EQ1, LT1, UND, UNDEF, NOINT, NC = "R = 1 certain", "R < 1 certain", "undecided", "R undefined (projected dimension 0)", "no interval (no admissible configuration)", "not computed"
RCLS = [EQ1, LT1, UND, UNDEF, NOINT, NC]
ALG, ABS = "O-alg/O-rel", "O-abs"
Y, N, U = "yes", "no", "not established"
KQ = "known quantity: an assignment that targets it is a dependency"
EV = "exact value of a literal or attribute, or exact reading of a form, not available"
JD = "joint domain not established"
A2LABEL = "not constructed — same error text at construction; historical stage not on record"

# ------------------------------------------------------------------- typed ratio triples (lo, hi, d) per contract and regime
# from the frozen per-case expectations; None where R is undefined; the no-admissible blocks have no triple
T = {"F01_assembly_volume": {"a": ((1, 1, 1), None), "b": ((1, 1, 1), None)},
     "F11_mm_cancel": {"a": ((1, 1, 1), None), "b": ((1, 1, 1), None)},
     "FIA5_value_setting": {"a": ((1, 1, 1), None), "b": ((0, 0, 1), None)},
     "FBD_basis": {"a": ((1, 1, 2), None), "b": ((1, 1, 2), None)},
     "FIA1_sum": {"a": (None, None), "b": (None, None)},
     "NC01_cancelled_factor_restricting": {"a": ((0, 1, 2), None), "b": ((0, 1, 2), None)},
     "NC07_observation_restricted": {"a": ((1, 1, 1), (0, 0, 1)), "b": ((1, 1, 1), (0, 0, 1))},
     "NC08_witness_closure": {"a": ((0, 0, 1), None), "b": ((0, 0, 1), None)},
     "B7b_restricted_cap_without_closure": {"a": ((0, 2, 2), (0, 1, 2)), "b": ((0, 2, 2), (0, 1, 2))},
     "B2a_rule_defined_symbol": {"a": ((0, 2, 2), None), "b": ((0, 2, 2), None)},
     "B3a_identically_zero_restriction": {"a": "no interval", "b": "no interval"},
     "C1a_known_exponent_dependency_target": {"a": ((0, 1, 1), None), "b": ((0, 1, 1), None)},
     "C2f_literal_without_exact_value": {"a": ((0, 2, 2), None), "b": ((0, 2, 2), None)},
     "B6c_fixed_target_denominator": {"a": ((0, 0, 2), None), "b": "no interval"},
     "FIA6_nonrational": {"a": ((0, 1, 2), None), "b": ((0, 1, 2), None)},
     "C2d_W2_rational_decimal_argument": {"a": ((0, 0, 1), (0, 0, 1)), "b": ((0, 0, 1), (0, 0, 1))}}
MODELS = list(T)
# projected dimension of g (O-alg/O-rel, O-abs), from g by hand (no-admissible blocks: S2 case 3 models, g = span(m1, m2))
D = {m: (1, 0) for m in MODELS}
D.update({"FBD_basis": (2, 0), "FIA1_sum": (0, 0), "NC01_cancelled_factor_restricting": (2, 0), "NC07_observation_restricted": (1, 1),
          "B7b_restricted_cap_without_closure": (2, 2), "B2a_rule_defined_symbol": (2, 0), "B3a_identically_zero_restriction": (2, 0),
          "C2f_literal_without_exact_value": (2, 0), "B6c_fixed_target_denominator": (2, 0), "FIA6_nonrational": (2, 0),
          "C2d_W2_rational_decimal_argument": (1, 1)})

# ------------------------------------------------------------------------------------------- per-model facts, engine v4.3
# (evidence level, summary row, incomplete records, {contract: (execution, status, scope)})
P43 = {
 "F01_assembly_volume": ("E3", 8, [], {"a": ("completed", CC, NOIA), "b": ("completed", CC, NOIA)}),
 "F11_mm_cancel": ("E2", 7, [], {"a": ("completed", CC, NOIA), "b": ("completed", CC, NOIA)}),
 "FIA5_value_setting": ("E3, panel discrepancy", 7, [], {"a": ("completed", CC, NONE), "b": ("completed", DR, IN)}),
 "FBD_basis": ("E3", 8, [], {"a": ("completed", DR, IN), "b": ("completed", DR, IN)}),
 "FIA1_sum": ("discrepancy at E2a", 3, [], {"a": ("completed", CC, IN), "b": ("completed", CC, IN)}),
 "NC01_cancelled_factor_restricting": ("discrepancy at E3", 1, ["endpoint b: not run"], {"a": ("completed", UN, IN), "b": ("not run", MISS, IN)}),
 "NC07_observation_restricted": ("missing evidence", 2, [], {"a": ("completed", DR, IN), "b": ("completed", DR, IN)}),
 "NC08_witness_closure": ("E3", 4, [], {"a": ("completed", DR, IN), "b": ("completed", DR, IN)}),
 "B7b_restricted_cap_without_closure": ("E2a only, panel discrepancy", 5, [], {"a": ("completed", UN, IN), "b": ("completed", UN, IN)}),
 "B2a_rule_defined_symbol": ("E3", 1, ["endpoint a: time limit"], {"a": ("time limit", MISS, NE), "b": ("completed", UN, IN)}),
 "B3a_identically_zero_restriction": ("E3", 6, [], {"a": ("completed", NAC, NE), "b": ("completed", NAC, IN)}),
 "C1a_known_exponent_dependency_target": ("E3", 6, [], {"a": ("completed", UN, IN), "b": ("completed", UN, IN)}),
 "C2f_literal_without_exact_value": ("E1 only", 6, [], {"a": ("completed", UN, NE), "b": ("completed", UN, IN)}),
 "B6c_fixed_target_denominator": ("E3", 4, [], {"a": ("completed", DR, IN), "b": ("completed", NAC, IN)}),
 "FIA6_nonrational": ("E3", 6, [], {"a": ("completed", UN, IN), "b": ("completed", UN, IN)}),
 "C2d_W2_rational_decimal_argument": ("E3", 8, [], {"a": ("completed", DR, IN), "b": ("completed", DR, IN)})}
# engine v4.5: FBD_basis is not in its population; differences typed by hand
P45 = {m: v for m, v in P43.items() if m != "FBD_basis"}
P45["FIA5_value_setting"] = ("E3, panel discrepancy", 1, ["endpoint a: crash"], {"a": ("crash", MISS, NE), "b": ("completed", DR, IN)})
P45["NC01_cancelled_factor_restricting"] = ("discrepancy at E3", 3, [], {"a": ("completed", UN, IN), "b": ("completed", UN, IN)})
P45["NC08_witness_closure"] = ("E3", 8, [], P43["NC08_witness_closure"][3])
P45["B2a_rule_defined_symbol"] = ("E3", 8, [], {"a": ("completed", UN, IN), "b": ("completed", UN, IN)})
P45["C2f_literal_without_exact_value"] = ("E1 only", 1, ["endpoint a: not run", "endpoint b: not run"], {"a": ("not run", MISS, NE), "b": ("not run", MISS, IN)})
P3SRC = {"v4.3": {m: ("reconstruction", "reconstruction") for m in P43}, "v4.5": {m: ("reconstruction", "reconstruction") for m in P45}}
P3SRC["v4.5"]["C2f_literal_without_exact_value"] = ("saved record", None)          # no completed endpoint record under v4.5
SAVED_ALG = {"C2f_literal_without_exact_value": 2}


def member(d):
    return None if d is None else (Y if d > 0 else N)


def p3(e, m):
    out = {}
    for i, r in enumerate((ALG, ABS)):
        src = P3SRC[e][m][i]
        d = D[m][i] if src == "reconstruction" else (SAVED_ALG[m] if src == "saved record" else None)
        out[r] = dict(member=(U if d is None else member(d)), source=src, d=d)
    return out


def p2(scope):
    return Y if scope == IN else (U if scope == NE else N)


def and3(a, b):
    return N if N in (a, b) else (Y if a == b == Y else U)


def rclass(e, m, c, r):
    ex, st, _ = (P43 if e == "v4.3" else P45)[m][3][c]
    if st == MISS:
        return NC
    if st == NAC:
        return NOINT
    t = T[m][c][0 if r == ALG else 1]
    if t is None:
        return UNDEF
    lo, hi, d = t
    return EQ1 if lo == d else (LT1 if hi < d else UND)


PER = {}
for e, P in (("v4.3", P43), ("v4.5", P45)):
    PER[e] = {}
    for m, (ev, row, inc, ep) in P.items():
        pp = p3(e, m)
        PER[e][F(m)] = dict(column_A=("completed" if not inc else "not completed"), incomplete=inc, evidence_level=ev, summary_row=row,
                            endpoint={c: dict(execution=x, status=s, scope_class=sc) for c, (x, s, sc) in ep.items()}, P3=pp,
                            P4={c: {r: and3(p2(ep[c][2]), pp[r]["member"]) for r in (ALG, ABS)} for c in ("a", "b")},
                            R_class={c: {r: rclass(e, m, c, r) for r in (ALG, ABS)} for c in ("a", "b")})

# ----------------------------------------------------------------------------------------------- headline cells, by hand
TB = lambda e, c, r, *path: ["endpoint", e, c, r] + list(path)
z5 = lambda **k: {s: k.get({CC: "CC", DR: "DR", UN: "UN", NAC: "NAC", MISS: "MISS"}[s], 0) for s in STATUSES}
z6 = lambda **k: {s: k.get({EQ1: "EQ1", LT1: "LT1", UND: "UND", UNDEF: "UNDEF", NOINT: "NOINT", NC: "NC"}[s], 0) for s in RCLS}
ex = lambda pd0=(0, 0, 0), nac=(0, 0, 0), nc=(0, 0, 0): {"projected dimension 0": dict(zip(("count", "known_mass", "unknown_mass"), pd0)),
                                                         "no admissible configuration": dict(zip(("count", "known_mass", "unknown_mass"), nac)),
                                                         "not computed": dict(zip(("count", "known_mass", "unknown_mass"), nc))}
pool = lambda n, lo, hi, d, interval, **x: dict(eligible=n, sum_lo=lo, sum_hi=hi, sum_d=d, interval=interval, excluded=ex(**x))
CELLS = [
 (["validation", "accepted"], True), (["validation", "identical_duplicates"], 1),
 (["validation", "missing", "endpoint"], [["v4.3", F("NC01_cancelled_factor_restricting"), "b"], ["v4.5", F("C2f_literal_without_exact_value"), "a"],
                                         ["v4.5", F("C2f_literal_without_exact_value"), "b"]]),
 # v4.3, contract a, O-alg/O-rel
 (TB("v4.3", "a", ALG, "populations", "P1"), 16),
 (TB("v4.3", "a", ALG, "populations", "P2"), {Y: 10, N: 3, U: 3}),
 (TB("v4.3", "a", ALG, "populations", "P3", Y), 15), (TB("v4.3", "a", ALG, "populations", "P3", N), 1), (TB("v4.3", "a", ALG, "populations", "P3", U), 0),
 (TB("v4.3", "a", ALG, "populations", "P3", "saved_disagreements"), [F("FIA1_sum")]),
 (TB("v4.3", "a", ALG, "populations", "P4"), {Y: 9, N: 4, U: 3}),
 (TB("v4.3", "a", ALG, "status", "P1"), z5(CC=4, DR=5, UN=5, NAC=1, MISS=1)),
 (TB("v4.3", "a", ALG, "status", "P2"), z5(CC=1, DR=5, UN=4)),
 (TB("v4.3", "a", ALG, "status", "P2 not established"), z5(UN=1, NAC=1, MISS=1)),
 (TB("v4.3", "a", ALG, "status", "P4"), z5(DR=5, UN=4)),
 (TB("v4.3", "a", ALG, "status", "P4 not established"), z5(UN=1, NAC=1, MISS=1)),
 (TB("v4.3", "a", ALG, "status_percent", "P1", CC), {"value": "1/4"}),
 (TB("v4.3", "a", ALG, "status_percent", "P2", CC), {"value": "1/10", "range": ["1/13", "1/10"]}),
 (TB("v4.3", "a", ALG, "status_percent", "P2", UN), {"value": "2/5", "range": ["1/3", "5/11"]}),
 (TB("v4.3", "a", ALG, "status_percent", "P4", CC), {"value": "0", "range": ["0", "0"]}),
 (TB("v4.3", "a", ALG, "status_percent", "P4", UN), {"value": "4/9", "range": ["4/11", "1/2"]}),
 (TB("v4.3", "a", ALG, "status_by_scope"), {CC: {NOIA: 2, NONE: 1, IN: 1, NE: 0}, DR: {NOIA: 0, NONE: 0, IN: 5, NE: 0}, UN: {NOIA: 0, NONE: 0, IN: 4, NE: 1},
                                           NAC: {NOIA: 0, NONE: 0, IN: 0, NE: 1}, MISS: {NOIA: 0, NONE: 0, IN: 0, NE: 1}}),
 (TB("v4.3", "a", ALG, "unresolved"), {"count": 5, "reasons_overlapping": {"domain": 1, "non-rational": 2, KQ: 1, EV: 1, JD: 2},
                                      "reason_combinations": {"domain": 1, "non-rational": 2, f"{JD} + {KQ}": 1, f"{EV} + {JD}": 1},
                                      "fallback": 2, "fallback_reasons": {KQ: 1, EV: 1}, "provenance_unavailable": 1, "joint_domain_not_established": 2}),
 (TB("v4.3", "a", ALG, "R_classes", "P1"), z6(EQ1=4, LT1=6, UND=3, UNDEF=1, NOINT=1, NC=1)),
 (TB("v4.3", "a", ALG, "R_classes", "P2"), z6(EQ1=1, LT1=6, UND=2, UNDEF=1)),
 (TB("v4.3", "a", ALG, "R_percent", "P1", LT1), {"value": "3/8"}),
 (TB("v4.3", "a", ALG, "R_percent", "P2", LT1), {"value": "3/5", "range": ["6/13", "3/5"]}),
 (TB("v4.3", "a", ALG, "R_percent", "P4", LT1), {"value": "2/3", "range": ["1/2", "2/3"]}),
 (TB("v4.3", "a", ALG, "pooled", "P1"), pool(13, 5, 12, 19, ["5/19", "12/19"], pd0=(1, 0, 0), nac=(1, 2, 0), nc=(1, 2, 0))),
 (TB("v4.3", "a", ALG, "pooled", "P2"), pool(9, 2, 7, 14, ["1/7", "1/2"], pd0=(1, 0, 0))),
 (TB("v4.3", "a", ALG, "pooled", "P2 not established"), pool(1, 0, 2, 2, ["0", "1"], nac=(1, 2, 0), nc=(1, 2, 0))),
 (TB("v4.3", "a", ALG, "pooled", "P4"), pool(9, 2, 7, 14, ["1/7", "1/2"])),
 (TB("v4.3", "a", ALG, "pooled", "P4 not established"), pool(1, 0, 2, 2, ["0", "1"], nac=(1, 2, 0), nc=(1, 2, 0))),
 (TB("v4.3", "a", ALG, "reductions"), {"blocks": 14, "total": {"0,0": 4, "1,1": 4, "1,2": 3, "0,1": 1, "0,2": 1, "2,2": 1},
                                      "projected": {"0,0": 5, "1,1": 3, "1,2": 2, "0,2": 2, "0,1": 1, "2,2": 1}}),
 (TB("v4.3", "a", ALG, "parameters"), {"retained": 9, "lost": 5, "unresolved": 12, "retained_weight_not_moving": 0, "certificates": 9,
                                      "dependent_targets": 10, "dependent_changing_along_retained": 2, "identically_zero": 0}),
 # v4.3, contract a, O-abs
 (TB("v4.3", "a", ABS, "populations", "P3"), {Y: 3, N: 13, U: 0, "source": {"reconstruction": 16, "saved record": 0, "none": 0}, "saved_disagreements": []}),
 (TB("v4.3", "a", ABS, "populations", "P4"), {Y: 3, N: 13, U: 0}),
 (TB("v4.3", "a", ABS, "R_classes", "P1"), z6(LT1=3, UNDEF=11, NOINT=1, NC=1)),
 (TB("v4.3", "a", ABS, "pooled", "P1"), pool(3, 0, 1, 4, ["0", "1/4"], pd0=(11, 0, 0), nac=(1, 0, 0), nc=(1, 0, 0))),
 (TB("v4.3", "a", ABS, "parameters"), {"retained": 0, "lost": 4, "unresolved": 4, "retained_weight_not_moving": 0, "certificates": 0,
                                      "dependent_targets": 10, "dependent_changing_along_retained": None, "identically_zero": 0}),
 # v4.3, contract b
 (TB("v4.3", "b", ALG, "populations", "P2"), {Y: 14, N: 2, U: 0}),
 (TB("v4.3", "b", ALG, "populations", "P4"), {Y: 13, N: 3, U: 0}),
 (TB("v4.3", "b", ALG, "status", "P1"), z5(CC=3, DR=5, UN=5, NAC=2, MISS=1)),
 (TB("v4.3", "b", ALG, "status_by_scope"), {CC: {NOIA: 2, NONE: 0, IN: 1, NE: 0}, DR: {NOIA: 0, NONE: 0, IN: 5, NE: 0}, UN: {NOIA: 0, NONE: 0, IN: 5, NE: 0},
                                           NAC: {NOIA: 0, NONE: 0, IN: 2, NE: 0}, MISS: {NOIA: 0, NONE: 0, IN: 1, NE: 0}}),
 (TB("v4.3", "b", ALG, "unresolved"), {"count": 5, "reasons_overlapping": {"non-rational": 2, "auxiliary symbol": 1, "dependencies not enumerated": 1, JD: 3, KQ: 1, EV: 1},
                                      "reason_combinations": {"non-rational": 2, f"auxiliary symbol + dependencies not enumerated + {JD}": 1, f"{JD} + {KQ}": 1, f"{EV} + {JD}": 1},
                                      "fallback": 3, "fallback_reasons": {"auxiliary quantity of unestablished status": 1, "dependencies not enumerated": 1, KQ: 1, EV: 1},
                                      "provenance_unavailable": 1, "joint_domain_not_established": 3}),
 (TB("v4.3", "b", ALG, "R_classes", "P1"), z6(EQ1=3, LT1=5, UND=4, UNDEF=1, NOINT=2, NC=1)),
 (TB("v4.3", "b", ALG, "pooled", "P1"), pool(12, 4, 12, 17, ["4/17", "12/17"], pd0=(1, 0, 0), nac=(2, 4, 0), nc=(1, 2, 0))),
 (TB("v4.3", "b", ABS, "pooled", "P1"), pool(3, 0, 1, 4, ["0", "1/4"], pd0=(10, 0, 0), nac=(2, 0, 0), nc=(1, 0, 0))),
 # v4.5
 (["endpoint", "v4.5", "label"], "diagnostic; R1 failed: v4.5 does not reproduce the census of record (BIOMD 579)"),
 (TB("v4.5", "a", ALG, "populations", "P1"), 15),
 (TB("v4.5", "a", ALG, "populations", "P2"), {Y: 10, N: 2, U: 3}),
 (TB("v4.5", "a", ALG, "populations", "P3"), {Y: 14, N: 1, U: 0, "source": {"reconstruction": 14, "saved record": 1, "none": 0}, "saved_disagreements": [F("FIA1_sum")]}),
 (TB("v4.5", "a", ALG, "populations", "P4"), {Y: 9, N: 3, U: 3}),
 (TB("v4.5", "a", ABS, "populations", "P3"), {Y: 3, N: 11, U: 1, "source": {"reconstruction": 14, "saved record": 0, "none": 1}, "saved_disagreements": []}),
 (TB("v4.5", "a", ABS, "populations", "P4"), {Y: 3, N: 11, U: 1}),
 (TB("v4.5", "a", ALG, "status", "P1"), z5(CC=3, DR=4, UN=5, NAC=1, MISS=2)),
 (TB("v4.5", "b", ALG, "status", "P1"), z5(CC=3, DR=4, UN=5, NAC=2, MISS=1)),
 (TB("v4.5", "a", ALG, "pooled", "P1"), pool(11, 3, 10, 16, ["3/16", "5/8"], pd0=(1, 0, 0), nac=(1, 2, 0), nc=(2, 3, 0))),
 (TB("v4.5", "a", ABS, "pooled", "P1"), pool(3, 0, 1, 4, ["0", "1/4"], pd0=(9, 0, 0), nac=(1, 0, 0), nc=(2, 0, 1))),
 # other tables
 (["summary_rows", "v4.3"], {"1": 2, "2": 1, "3": 1, "4": 2, "5": 1, "6": 4, "7": 2, "8": 3}),
 (["summary_rows", "v4.5"], {"1": 2, "2": 1, "3": 2, "4": 1, "5": 1, "6": 3, "7": 1, "8": 4}),
 (["evidence", "v4.3"], {"levels": {"E3": 9, "E3, panel discrepancy": 1, "E2": 1, "E2a only, panel discrepancy": 1, "E2a only": 0, "E1 only": 1,
                                    "discrepancy at E1": 0, "discrepancy at E2a": 1, "discrepancy at E3": 1, "missing evidence": 1}, "panel_discrepancy": 2}),
 (["evidence", "v4.5", "levels", "E3"], 8),
 (["layer1", "v4.3", "L1-C"], {"verdicts": {"PASS": 15, "FAIL": 1, "UNRESOLVED": 0, "PARTIAL": 0, "NOT APPLICABLE": 0},
                               "outcomes": {"value_scaled": 125, "band_rounding_value_scaled": 0, "band_rounding_term_scaled": 0, "term_scaled_only": 1,
                                            "outside_qualified_regime": 1, "not_formed": 0, "reference_disagreement": 0, "discrepancy": 1},
                               "largest_kappa": 5000.0, "configs_tested": 192, "configs_not_formed": 0}),
 (["layer1", "v4.3", "L1-A", "outcomes"], {"value_scaled": 125, "band_rounding_value_scaled": 2, "band_rounding_term_scaled": 0, "term_scaled_only": 0,
                                          "outside_qualified_regime": 0, "not_formed": 1, "reference_disagreement": 0, "discrepancy": 0}),
 (["layer1", "v4.3", "L1-A", "configs_not_formed"], 1),
 (["layer1", "v4.3", "L1-B", "verdicts"], {"PASS": 13, "FAIL": 0, "UNRESOLVED": 2, "PARTIAL": 0, "NOT APPLICABLE": 1}),
 (["layer1", "v4.3", "L1-B", "outcomes", "value_scaled"], 118),
 (["layer1", "v4.5", "L1-D", "verdicts", "PASS"], 15),
 (["manifest", "v4.3"], {"sums": {"CONFORMING": 78, "UNDOCUMENTED": 1, "INCONSISTENT": 1}, "models_with_undocumented": 1, "models_with_inconsistent": 1,
                         "models_with_domain_flag": 1}),
 (["l1g"], {"verdicts": {"census": {"PASS": 17, "FAIL": 0, "UNRESOLVED": 1, "PARTIAL": 0, "NOT APPLICABLE": 0},
                         "v4.3": {"PASS": 17, "FAIL": 0, "UNRESOLVED": 1, "PARTIAL": 0, "NOT APPLICABLE": 0},
                         "v4.5": {"PASS": 16, "FAIL": 0, "UNRESOLVED": 1, "PARTIAL": 1, "NOT APPLICABLE": 0}},
            "unresolved": {"census": [F("B7b_restricted_cap_without_closure")], "v4.3": [F("B7b_restricted_cap_without_closure")], "v4.5": [F("B7b_restricted_cap_without_closure")]},
            "partial": {"census": [], "v4.3": [], "v4.5": [F("FBD_basis")]}, "missing": 0}),
 (["steady", "v4.3", "a"], {"no initial assignment": 2, "certified compatible": 13, "demonstrated reduction": 0, "unresolved": 1, "missing or not computed": 0}),
 (["steady", "v4.5", "a"], {"no initial assignment": 2, "certified compatible": 12, "demonstrated reduction": 0, "unresolved": 1, "missing or not computed": 0}),
 (["comparator", "historical"], {"instances": 7, "by_family": {"BM3": 3, "BM2-B": 4}, "construction": {"constructed": 5, "not constructed": 2, "not run": 0},
                                 "historical_record": {"result": 5, "error": 2, "absent": 0}, "labels": {A2LABEL: 2},
                                 "math_status": {"equal as rational functions": 3, "inconsistent: equations": 1, "not assessed": 1, "not constructible": 2},
                                 "provenance": {"matches": 7, "differs": 0}, "missing": 0, "domain_flag": 1}),
 (["comparator", "distinct_contents"], {"count": 5, "conflicting": [{"content_id": "e853810b95a26cc316a2249e82001a64f444759f01a7d837030ebdee2e8e4b6c",
                                                                    "statuses": {"bm2b_sijl/BIOMD0000000003_S_abs.jl": "inconsistent: equations",
                                                                                 "bm3_sijl/BIOMD0000000003_S_abs.jl": "equal as rational functions"}}]}),
 (["comparator", "local_copies"], {"count": 2, "math_status": {"equal as rational functions": 2}, "missing": 0}),
 (["comparator", "runner"], {"count": 1, "provenance": {"matches": 1, "differs": 0}, "missing": 0}),
 (["engines", "label"], "diagnostic comparison; R1 failed: v4.5 does not reproduce the census of record (BIOMD 579)"),
 (["engines", "common"], 15),
 (["engines", "a"], {"jointly_completed": 12, "jointly_interval_evaluable": 11, "jointly_ratio_evaluable": {ALG: 10, ABS: 3},
                     "status_crosstab": {f"{CC} | {CC}": 3, f"{DR} | {DR}": 4, f"{UN} | {UN}": 4, f"{NAC} | {NAC}": 1}}),
 (["engines", "b", "jointly_completed"], 13), (["engines", "b", "jointly_interval_evaluable"], 11), (["engines", "b", "jointly_ratio_evaluable"], {ALG: 10, ABS: 3}),
]

# ------------------------------------------------------------------------------------------------ the real frozen inventory
INVENTORY = {"snapshot": 1058, "population v4.3 (census of record)": 626, "population v4.5": 625, "census minus v4.5": ["BIOMD0000000579.xml"],
             "census files with an initial assignment": 76, "census initialAssignment elements": 471, "census saved parameter-acting dimension above 0": 582,
             "census sum of saved parameter-acting dimension": 2717, "census with initial assignment and saved parameter-acting dimension above 0": 71,
             "E3 applicable (item-3 algebras equal)": 470, "E3 applicable with initial assignment": 49,
             "comparator historical instances": 492, "comparator BM3": 450, "comparator BM2-B": 42, "comparator local copies": 2, "comparator runner": 1,
             "comparator distinct historical contents": 460, "BM2-B historical errors": {
                 "bm2b_sijl/BIOMD0000000012_S_abs.jl": "LoadError: ArgumentError: The system does not seem to have rational (polynomial divided by polynomial) right-hand side.",
                 "bm2b_sijl/BIOMD0000000012_S_rel.jl": "LoadError: ArgumentError: The system does not seem to have rational (polynomial divided by polynomial) right-hand side."}}
RANKS = {"rule": "on every endpoint block of the v0.3 run of record and of the input-building payloads, the computed projected rank equals the record's "
                 "pi_common.g, both regimes", "empty_domain": {"B3a_identically_zero_restriction": [2, 0], "C2b_decimal_zero_denominator": [2, 0],
                                                               "B6c_fixed_target_denominator|b": [2, 0]}}

# ------------------------------------------------------------------------------------------------------------ mutations
M_ = lambda kind, **k: dict(k, kind=kind)
INPUT_MUTATIONS = [
 dict(id="IM01", what="an endpoint record removed (v4.3, FBD_basis, a)", ops=[dict(op="remove", match=M_("endpoint", engine="v4.3", file=F("FBD_basis"), contract="a"))],
      expect=dict(accepted=True, cells=[(TB("v4.3", "a", ALG, "populations", "P1"), 16), (TB("v4.3", "a", ALG, "status", "P1", MISS), 2), (TB("v4.3", "a", ALG, "status", "P1", DR), 4),
                                        (TB("v4.3", "a", ALG, "populations", "P2"), {Y: 9, N: 3, U: 4}),
                                        (TB("v4.3", "a", ALG, "pooled", "P1"), pool(12, 4, 11, 17, ["4/17", "11/17"], pd0=(1, 0, 0), nac=(1, 2, 0), nc=(2, 4, 0))),
                                        (["summary_rows", "v4.3", "1"], 3), (["summary_rows", "v4.3", "8"], 2)])),
 dict(id="IM02", what="a record duplicated with one value changed", ops=[dict(op="copy_set", match=M_("endpoint", engine="v4.3", file=F("FBD_basis"), contract="a"),
                                                                             path=["payload", "status"], value=UN)], expect=dict(refused="conflict")),
 dict(id="IM03", what="a record for a file outside the engine's population", ops=[dict(op="copy_set", match=M_("endpoint", engine="v4.3", file=F("F01_assembly_volume"), contract="a"),
                                                                                       path=["file"], value=F("FG01_event"))], expect=dict(refused="population")),
 dict(id="IM04", what="a record with another SBML hash", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("F01_assembly_volume"), contract="a"),
                                                                    path=["sha256"], value="0" * 64)], expect=dict(refused="hash")),
 dict(id="IM05", what="an unresolved block relabelled certified compatible", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("NC01_cancelled_factor_restricting"), contract="a"),
                                                                                       path=["payload", "status"], value=CC)], expect=dict(refused="payload")),
 dict(id="IM06", what="the cap stripped from an upper end", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FIA6_nonrational"), contract="a"),
                                                                       path=["payload", "regimes", ALG, "dim_h"], value=[0, 2])], expect=dict(refused="payload")),
 dict(id="IM07", what="an interval with its lower end above its upper end", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FBD_basis"), contract="a"),
                                                                                      path=["payload", "regimes", ALG, "dim_h"], value=[2, 1])], expect=dict(refused="payload")),
 dict(id="IM08", what="a no-admissible-configuration block given regimes", ops=[dict(op="set_from", match=M_("endpoint", engine="v4.3", file=F("B3a_identically_zero_restriction"), contract="a"),
                                                                                     path=["payload", "regimes"], source=M_("endpoint", engine="v4.3", file=F("FBD_basis"), contract="a"))],
      expect=dict(refused="payload")),
 dict(id="IM09", what="the frozen L2-C field changed", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("C1a_known_exponent_dependency_target"), contract="a"),
                                                                 path=["payload", "frozen_l2c", "status"], value=CC)], expect=dict(accepted=True, output_identical=True)),
 dict(id="IM10", what="a v4.5 record keyed as v4.3", ops=[dict(op="set", match=M_("endpoint", engine="v4.5", file=F("FIA1_sum"), contract="a"), path=["engine", "name"], value="v4.3")],
      expect=dict(refused="engine")),
 dict(id="IM11", what="a local copy presented as a historical instance", ops=[dict(op="set", match=dict(kind="comparator", path="bm2b_sijl/local863/BIOMD0000000863_S_abs_local.jl"),
                                                                                    path=["payload", "role"], value="historical")], expect=dict(refused="population")),
 dict(id="IM12", what="a BIOMD 12 comparator record removed", ops=[dict(op="remove", match=dict(kind="comparator", path="bm2b_sijl/BIOMD0000000012_S_abs.jl"))],
      expect=dict(accepted=True, cells=[(["comparator", "historical", "instances"], 7), (["comparator", "historical", "missing"], 1),
                                        (["comparator", "historical", "labels"], {A2LABEL: 1}), (["comparator", "historical", "construction"], {"constructed": 5, "not constructed": 1, "not run": 1})])),
 dict(id="IM13", what="an unknown record schema", ops=[dict(op="set", match=M_("manifest", engine="v4.3", file=F("FIA1_sum")), path=["schema"], value="torus-cohort-record/2")],
      expect=dict(refused="schema")),
 dict(id="IM14", what="E3 reported where the inventory says it does not apply", ops=[dict(op="set", match=M_("reconstruction", engine="v4.3", file=F("F11_mm_cancel")),
                                                                                          path=["payload", "E3"], value="PASS")], expect=dict(refused="payload")),
 dict(id="IM15", what="the inventory counts an initial assignment the record does not show", ops=[dict(op="inv_set", path=["models", F("F01_assembly_volume"), "ia_elements"], value=1)],
      expect=dict(refused="payload")),
 dict(id="IM16", what="g differs between the two contracts", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FBD_basis"), contract="b"), path=["payload", "g", 0, "p1"], value="2")],
      expect=dict(refused="payload")),
 dict(id="IM17", what="a producer hash that is not of record", ops=[dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FIA1_sum"), contract="b"), path=["producer", "sha256"], value="f" * 64)],
      expect=dict(refused="producer")),
 dict(id="IM18", what="cap removed everywhere and the upper end raised to dim U", ops=[
      dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FIA6_nonrational"), contract="a"), path=["payload", "cap"], value=None),
      dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FIA6_nonrational"), contract="a"), path=["payload", "regimes", ALG, "cap"], value=None),
      dict(op="set", match=M_("endpoint", engine="v4.3", file=F("FIA6_nonrational"), contract="a"), path=["payload", "regimes", ALG, "dim_h"], value=[0, 2])],
      expect=dict(refused="payload")),
 dict(id="IM19", what="a second identical duplicate", ops=[dict(op="duplicate", match=M_("steady", engine="v4.5", file=F("FIA1_sum"), contract="b"))],
      expect=dict(accepted=True, cells=[(["validation", "identical_duplicates"], 2), (["steady", "v4.5", "b", CC], 12)])),
]
OUTPUT_MUTATIONS = [
 dict(id="OM01", what="P1 reduced (a missing model dropped)", op="set", path=TB("v4.3", "a", ALG, "populations", "P1"), value=15),
 dict(id="OM02", what="missing model entered as [0, 0] in the pooled ratio", op="set", path=TB("v4.3", "a", ALG, "pooled", "P1"),
      value=pool(14, 5, 12, 21, ["5/21", "4/7"], pd0=(1, 0, 0), nac=(1, 2, 0))),
 dict(id="OM03", what="cap applied twice to one block", op="set", path=TB("v4.3", "a", ALG, "pooled", "P1", "sum_hi"), value=11),
 dict(id="OM04", what="percentage over P2 removed beside P1", op="delete", path=TB("v4.3", "a", ALG, "status_percent", "P2")),
 dict(id="OM05", what="a PARTIAL model promoted to row 8", op="set", path=["per_model", "v4.3", F("B3a_identically_zero_restriction"), "summary_row"], value=8),
 dict(id="OM06", what="an unresolved block dropped from a stratum not typed by hand", op="add", path=TB("v4.5", "b", ABS, "status", "P2", UN), value=-1),
 dict(id="OM07", what="R1 stamp removed from the v4.5 tables", op="delete", path=["endpoint", "v4.5", "label"]),
 dict(id="OM08", what="local copies counted as historical instances", op="set", path=["comparator", "historical", "instances"], value=9),
 dict(id="OM09", what="conflicting instance verdicts suppressed", op="set", path=["comparator", "distinct_contents", "conflicting"], value=[]),
 dict(id="OM10", what="P2 not established folded into P2", op="set", path=TB("v4.3", "a", ALG, "populations", "P2"), value={Y: 13, N: 3, U: 0}),
 dict(id="OM11", what="frozen L2-C value written into the output", op="set", path=["per_model", "v4.3", F("C1a_known_exponent_dependency_target"), "frozen_l2c"], value=CC),
 dict(id="OM12", what="a pooled interval inconsistent with its sums, in a table not typed by hand", op="set", path=TB("v4.5", "b", ALG, "pooled", "P1", "interval"), value=["0", "1"]),
]
CRITERION = ["The inventory builder reproduces every count of section `inventory` on the frozen files.",
             "Exact ranks: the rule of section `ranks` holds on every block; the empty-domain values are as typed.",
             "Synthetic set: every per-model fact and every cell as expected; the output check (cells, invariants, structural rules) reports no problem.",
             "Every input mutation gives its expected refusal class, or is accepted with its expected cells (and, for IM09, an output identical to the unmutated one).",
             "Every output mutation is rejected by the output check; the unmutated output is not.",
             "No partial pass."]

# ================================================================================ checks of the typed values (no aggregator)
problems = []
SRCEXP = {"acc": f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json", "br": f"{PROTO}/branch_qualification_v1/BRANCH_EXPECTATIONS_v1.json",
          "cor": f"{PROTO}/corrective_qualification_v1/CORRECTIVE_EXPECTATIONS_v1.json"}
EXPS = {k: json.load(open(p))["cases"] for k, p in SRCEXP.items()}
NOIA_P = json.load(open(f"{PROTO}/aggregation_v1/NOIA_PAYLOADS_v1.json"))["outputs"]
checked = 0
for m in MODELS:
    for c in ("a", "b"):
        src = next((EXPS[k][m] for k in EXPS if m in EXPS[k]), None)
        if src is None:
            o = NOIA_P[f"v4.3|{F(m)[:-4]}|{c}"]
            got = tuple(tuple(o["regimes"][r]["R"]) if o["regimes"][r]["R"] else None for r in (ALG, ABS))
        else:
            w = src["contracts"][c]; w = src["contracts"]["a"] if isinstance(w, str) else w
            if "regimes" not in w:
                got = "no interval"
            else:
                got = tuple(tuple(w["regimes"][r]["R"]) if w["regimes"][r]["R"] else None for r in (ALG, ABS))
        if not got == T[m][c]:
            problems.append(f"triple {m} {c}: typed {T[m][c]} source {got}")
        checked += 1


def get(d, path):
    for k in path:
        d = d[k]
    return d


cells = {json.dumps(p): v for p, v in CELLS}
def cell(*path):
    return cells.get(json.dumps(list(path)))


# arithmetic: recompute headline cells from the per-model facts
for e in ("v4.3", "v4.5"):
    for c in ("a", "b"):
        rows = PER[e]
        st = {s: 0 for s in STATUSES}
        for f_, r in rows.items():
            st[r["endpoint"][c]["status"]] += 1
        w = cell(*TB(e, c, ALG, "status", "P1"))
        if w is not None and not w == st:
            problems.append(f"status P1 {e} {c}: typed {w} recomputed {st}")
        for r_ in (ALG, ABS):
            pp = {Y: 0, N: 0, U: 0}
            for f_, x in rows.items():
                pp[x["P4"][c][r_]] += 1
            w = cell(*TB(e, c, r_, "populations", "P4"))
            if w is not None and not w == pp:
                problems.append(f"P4 {e} {c} {r_}: typed {w} recomputed {pp}")
            rc = {k: 0 for k in RCLS}
            for f_, x in rows.items():
                rc[x["R_class"][c][r_]] += 1
            w = cell(*TB(e, c, r_, "R_classes", "P1"))
            if w is not None and not w == rc:
                problems.append(f"R classes {e} {c} {r_}: typed {w} recomputed {rc}")
            # pooled over P1
            lo = hi = d = n = 0; exc = {"projected dimension 0": [0, 0, 0], "no admissible configuration": [0, 0, 0], "not computed": [0, 0, 0]}
            for f_, x in rows.items():
                m = f_[:-9]; s = x["endpoint"][c]["status"]; i = 0 if r_ == ALG else 1
                if s == MISS:
                    dd = x["P3"][r_]["d"]; exc["not computed"][0] += 1
                    if dd is None:
                        exc["not computed"][2] += 1
                    else:
                        exc["not computed"][1] += dd
                elif s == NAC:
                    exc["no admissible configuration"][0] += 1; exc["no admissible configuration"][1] += D[m][i]
                elif T[m][c][i] is None:
                    exc["projected dimension 0"][0] += 1
                else:
                    a_, b_, d_ = T[m][c][i]; lo += a_; hi += b_; d += d_; n += 1
            want = cell(*TB(e, c, r_, "pooled", "P1"))
            if want is not None:
                got = pool(n, lo, hi, d, [str(Q(lo, d)), str(Q(hi, d))], pd0=tuple(exc["projected dimension 0"]),
                           nac=tuple(exc["no admissible configuration"]), nc=tuple(exc["not computed"]))
                if not got == want:
                    problems.append(f"pooled {e} {c} {r_}: typed {want} recomputed {got}")
    sr = {str(k): 0 for k in range(1, 9)}
    for f_, x in PER[e].items():
        sr[str(x["summary_row"])] += 1
    if not sr == cell("summary_rows", e):
        problems.append(f"summary rows {e}: typed {cell('summary_rows', e)} recomputed {sr}")
# percentages: exact range formula on the typed strata
def prange(nx, n, ux, unx):
    lo = Q(nx, n + unx) if n + unx else None; hi = Q(nx + ux, n + ux) if n + ux else None
    return [str(lo), str(hi)]
x = PER["v4.3"]
for strat, keep in (("P2", lambda f_: x[f_]["endpoint"]["a"]["scope_class"] == IN), ("P2 not established", lambda f_: x[f_]["endpoint"]["a"]["scope_class"] == NE)):
    for what, key in (("status", lambda f_: x[f_]["endpoint"]["a"]["status"]), ("R_classes", lambda f_: x[f_]["R_class"]["a"][ALG])):
        want = cell(*TB("v4.3", "a", ALG, what, strat))
        if want is None:
            continue
        got = {k: 0 for k in want}
        for f_ in x:
            if keep(f_):
                got[key(f_)] += 1
        if not got == want:
            problems.append(f"{what} {strat}: typed {want} recomputed {got}")
nx = sum(1 for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == IN and x[f_]["R_class"]["a"][ALG] == LT1)
ux = sum(1 for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == NE and x[f_]["R_class"]["a"][ALG] == LT1)
nn = sum(1 for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == IN); nu = sum(1 for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == NE)
got = {"value": str(Q(nx, nn)), "range": [str(Q(nx, nn + nu - ux)), str(Q(nx + ux, nn + ux))]}
if not got == cell(*TB("v4.3", "a", ALG, "R_percent", "P2", LT1)):
    problems.append(f"percent P2 R<1: typed {cell(*TB('v4.3', 'a', ALG, 'R_percent', 'P2', LT1))} recomputed {got}")
P2y = [f_ for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == IN]; P2u = [f_ for f_ in x if x[f_]["endpoint"]["a"]["scope_class"] == NE]
for s_, cellv in ((CC, cell(*TB("v4.3", "a", ALG, "status_percent", "P2", CC))), (UN, cell(*TB("v4.3", "a", ALG, "status_percent", "P2", UN)))):
    nx = sum(1 for f_ in P2y if x[f_]["endpoint"]["a"]["status"] == s_); ux = sum(1 for f_ in P2u if x[f_]["endpoint"]["a"]["status"] == s_)
    got = {"value": str(Q(nx, len(P2y))), "range": prange(nx, len(P2y), ux, len(P2u) - ux)}
    if not got == cellv:
        problems.append(f"percent P2 {s_}: typed {cellv} recomputed {got}")
P4y = [f_ for f_ in x if x[f_]["P4"]["a"][ALG] == Y]; P4u = [f_ for f_ in x if x[f_]["P4"]["a"][ALG] == U]
nx = sum(1 for f_ in P4y if x[f_]["R_class"]["a"][ALG] == LT1); ux = sum(1 for f_ in P4u if x[f_]["R_class"]["a"][ALG] == LT1)
got = {"value": str(Q(nx, len(P4y))), "range": prange(nx, len(P4y), ux, len(P4u) - ux)}
if not got == cell(*TB("v4.3", "a", ALG, "R_percent", "P4", LT1)):
    problems.append(f"percent P4 R<1: typed {cell(*TB('v4.3', 'a', ALG, 'R_percent', 'P4', LT1))} recomputed {got}")

# populations P2 and P3, scope cross-table, pooled strata, recomputed from the per-model facts
for e in ("v4.3", "v4.5"):
    x = PER[e]
    for c in ("a", "b"):
        want = cell(*TB(e, c, ALG, "populations", "P2"))
        if want is not None:
            got = {Y: 0, N: 0, U: 0}
            for f_ in x:
                got[p2(x[f_]["endpoint"][c]["scope_class"])] += 1
            if not got == want:
                problems.append(f"P2 {e} {c}: typed {want} recomputed {got}")
        want = cell(*TB(e, c, ALG, "status_by_scope"))
        if want is not None:
            got = {s_: {k: 0 for k in SCOPES} for s_ in STATUSES}
            for f_ in x:
                got[x[f_]["endpoint"][c]["status"]][x[f_]["endpoint"][c]["scope_class"]] += 1
            if not got == want:
                problems.append(f"status by scope {e} {c}: typed {want} recomputed {got}")
        for r_ in (ALG, ABS):
            for key in ("P3",):
                want = cell(*TB(e, c, r_, "populations", "P3"))
                if want is None:
                    continue
                got = {Y: 0, N: 0, U: 0}; srcs = {"reconstruction": 0, "saved record": 0, "none": 0}
                for f_ in x:
                    got[x[f_]["P3"][r_]["member"]] += 1; srcs[x[f_]["P3"][r_]["source"] or "none"] += 1
                if not (all(want[k] == got[k] for k in got) and want["source"] == srcs):
                    problems.append(f"P3 {e} {c} {r_}: typed {want} recomputed {got} {srcs}")
            for strat in ("P2", "P2 not established", "P4", "P4 not established"):
                want = cell(*TB(e, c, r_, "pooled", strat))
                if want is None:
                    continue
                i = 0 if r_ == ALG else 1
                def keep(f_):
                    if strat.startswith("P2"):
                        v = p2(x[f_]["endpoint"][c]["scope_class"])
                    else:
                        v = x[f_]["P4"][c][r_]
                    return v == (U if strat.endswith("not established") else Y)
                lo = hi = d = n = 0; exc = {"projected dimension 0": [0, 0, 0], "no admissible configuration": [0, 0, 0], "not computed": [0, 0, 0]}
                for f_ in x:
                    if not keep(f_):
                        continue
                    m = f_[:-9]; s_ = x[f_]["endpoint"][c]["status"]
                    if s_ == MISS:
                        dd = x[f_]["P3"][r_]["d"]; exc["not computed"][0] += 1
                        exc["not computed"][2 if dd is None else 1] += (1 if dd is None else dd)
                    elif s_ == NAC:
                        exc["no admissible configuration"][0] += 1; exc["no admissible configuration"][1] += D[m][i]
                    elif T[m][c][i] is None:
                        exc["projected dimension 0"][0] += 1
                    else:
                        a_, b_, d_ = T[m][c][i]; lo += a_; hi += b_; d += d_; n += 1
                got = pool(n, lo, hi, d, ([str(Q(lo, d)), str(Q(hi, d))] if d else None), pd0=tuple(exc["projected dimension 0"]),
                           nac=tuple(exc["no admissible configuration"]), nc=tuple(exc["not computed"]))
                if not got == want:
                    problems.append(f"pooled {e} {c} {r_} {strat}: typed {want} recomputed {got}")

OUT = dict(version="aggregation expectations v1", date="2026-12-12", status="hand-derived; hashed before any aggregation code exists",
           specification="AGGREGATION_SPECIFICATION_v0.2.md", synthetic=dict(inventory="synthetic_v1/SYNTHETIC_INVENTORY_v1.json", records="synthetic_v1/SYNTHETIC_RECORDS_v1.jsonl",
           per_model=PER, cells=[dict(path=p, value=v) for p, v in CELLS]), inventory=INVENTORY, ranks=RANKS,
           input_mutations=[dict(m, expect=dict(m["expect"], cells=[dict(path=p, value=v) for p, v in m["expect"].get("cells", [])])) for m in INPUT_MUTATIONS],
           output_mutations=OUTPUT_MUTATIONS, criterion=CRITERION,
           checks=dict(triples_cross_checked=checked, arithmetic_problems=problems))
json.dump(OUT, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print("per-model facts:", {e: len(v) for e, v in PER.items()}, "| cells:", len(CELLS), "| input mutations:", len(INPUT_MUTATIONS), "| output mutations:", len(OUTPUT_MUTATIONS))
print("triples cross-checked:", checked, "| problems:", problems if problems else "none")
