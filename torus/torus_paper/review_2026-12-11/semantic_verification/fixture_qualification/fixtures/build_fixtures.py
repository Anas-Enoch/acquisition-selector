#!/usr/bin/env python3
"""Builds the SBML fixtures of the TORUS semantic-verification qualification, with hand-derived expected results.

Every expected rate and derivative below was written by hand from the SBML semantics of the fixture, in terms of SBML
identifiers. Species values are concentrations, except for hasOnlySubstanceUnits species, whose value is an amount.
A local parameter k of reaction r1 is written r1__k. Rates are substance per time; `ddt` is the rate of change of the
species value (concentration rate, or amount rate for hasOnlySubstanceUnits species).

Writes <id>_<level>.xml, expected.json, the hand-written Julia fixtures and mutations.json. No TORUS code is used.
usage: python build_fixtures.py OUTDIR"""
import json, os, sys
import libsbml

OUT = sys.argv[1]
LEVELS = {"L2V4": (2, 4), "L3V1": (3, 1), "L3V2": (3, 2)}
FX = {}


def fx(fid, levels=("L2V4", "L3V1"), **kw):
    kw["levels"] = list(levels); FX[fid] = kw


MOD = dict(  # two independent modules: dx1/dt = p1 - k1*x1, dx2/dt = p2 - k2*x2 (compartment size 1)
    comps={"c1": dict(size=1.0)},
    species={"x1": dict(comp="c1", conc=1.0), "x2": dict(comp="c1", conc=2.0)},
    params={"p1": 0.3, "k1": 0.5, "p2": 0.6, "k2": 0.7},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1"),
               "r3": dict(P={"x2": 1}, law="c1*p2"), "r4": dict(R={"x2": 1}, law="c1*k2*x2")},
    expected=dict(states=["x1", "x2"], removed=[], rates={"r1": "c1*p1", "r2": "c1*k1*x1", "r3": "c1*p2", "r4": "c1*k2*x2"},
                  ddt={"x1": "(r1-r2)/c1", "x2": "(r3-r4)/c1"}))
ONE = dict(  # one module: dx1/dt = p1 - k1*x1
    comps={"c1": dict(size=1.0)}, species={"x1": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "k1": 0.5},
    reactions={"r1": dict(P={"x1": 1}, law="c1*p1"), "r2": dict(R={"x1": 1}, law="c1*k1*x1")},
    expected=dict(states=["x1"], removed=[], rates={"r1": "c1*p1", "r2": "c1*k1*x1"}, ddt={"x1": "(r1-r2)/c1"}))


def variant(base, **kw):
    d = json.loads(json.dumps(base)); d.update(kw); return d


# ----------------------------------------------------------------------------------- layer 1 transformation fixtures
fx("F01_assembly_volume",
   comps={"c1": dict(size=2.0), "c2": dict(size=5.0)},
   species={"A": dict(comp="c1", conc=1.0), "B": dict(comp="c2", conc=0.5)},
   params={"k1": 0.3, "k2": 0.7, "k3": 1.1},
   reactions={"r1": dict(R={"A": 1}, P={"B": 1}, law="c1*k1*A"), "r2": dict(R={"B": 1}, law="c2*k2*B"),
              "r3": dict(R={"A": 2}, P={"B": 1}, law="c1*k3*A*A")},
   targeted=[{"A": 0.0, "B": 0.0}],
   expected=dict(states=["A", "B"], removed=[], rates={"r1": "c1*k1*A", "r2": "c2*k2*B", "r3": "c1*k3*A*A"},
                 ddt={"A": "(-r1-2*r3)/c1", "B": "(r1+r3-r2)/c2"}))
fx("F02_amount_species",
   comps={"c1": dict(size=3.0)},
   species={"A": dict(comp="c1", amount=2.0, hosu=True), "B": dict(comp="c1", conc=0.5)},
   params={"k1": 0.3, "k2": 0.7},
   reactions={"r1": dict(R={"A": 1}, P={"B": 1}, law="k1*A"), "r2": dict(R={"B": 1}, law="c1*k2*B")},
   expected=dict(states=["A", "B"], removed=[], rates={"r1": "k1*A", "r2": "c1*k2*B"},
                 ddt={"A": "-r1", "B": "(r1-r2)/c1"}))
fx("F03a_unset_size",
   comps={"c1": dict()}, species={"A": dict(comp="c1", conc=1.0)}, params={"k1": 0.3},
   reactions={"r1": dict(R={"A": 1}, law="k1*A")},
   expected=dict(states=["A"], removed=[], rates={"r1": "k1*A"}, ddt={"A": "-r1/1.0"},
                 note="TORUS takes the unset size as 1.0. How each reference treats the file is an open API question; "
                      "a reference that rejects it or returns a non-finite value makes its blocks PARTIAL.",
                 manifest={"c1": dict(transformation="fixed", provision=None, verdict="UNDOCUMENTED")}))
fx("F03b_zero_dimensional",
   comps={"c1": dict(dim=0)}, species={"A": dict(comp="c1", amount=1.0, hosu=True)}, params={"k1": 0.3},
   reactions={"r1": dict(R={"A": 1}, law="k1*A")},
   expected=dict(states=["A"], removed=[], rates={"r1": "k1*A"}, ddt={"A": "-r1"}))
fx("F03c_zero_size",
   comps={"c1": dict(size=0.0)}, species={"A": dict(comp="c1", amount=1.0)}, params={"k1": 0.3},
   reactions={"r1": dict(R={"A": 1}, law="k1*A")},
   expected=dict(states=["A"], removed=[], rates={"r1": "k1*A"}, ddt={"A": None},
                 note="The concentration rate divides by a zero size. Expected: side T cannot form the derivative; "
                      "L1-D is PARTIAL. Nothing is compared for the derivative."))
fx("F04_unchanged_species",
   comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0), "M": dict(comp="c1", conc=0.4)}, params={"k1": 0.3},
   reactions={"r1": dict(R={"A": 1}, M=["M"], law="c1*k1*A*M")},
   expected=dict(states=["A", "M"], removed=[], rates={"r1": "c1*k1*A*M"}, ddt={"A": "-r1/c1", "M": "0.0"},
                 manifest={"M": dict(torus_role="state", provision=None, verdict="UNDOCUMENTED")}))
fx("F05_boundary_constant",
   comps={"c1": dict(size=2.0)},
   species={"A": dict(comp="c1", conc=1.0), "Bd": dict(comp="c1", conc=0.8, boundary=True),
            "Cs": dict(comp="c1", conc=0.6, constant=True)},
   params={"k1": 0.3, "k2": 0.7},
   reactions={"r1": dict(R={"Bd": 1}, P={"A": 1}, law="c1*k1*Bd"), "r2": dict(R={"A": 1}, M=["Cs"], law="c1*k2*A*Cs")},
   expected=dict(states=["A"], removed=[], rates={"r1": "c1*k1*Bd", "r2": "c1*k2*A*Cs"}, ddt={"A": "(r1-r2)/c1"}))
fx("F06_assignment_rules",
   comps={"c1": dict(size=2.0)},
   species={"A": dict(comp="c1", conc=1.0), "Bd": dict(comp="c1", conc=0.8, boundary=True)},
   params={"k1": 0.3, "k2": 0.7, "kc": dict(value=0.0, constant=False), "kd": dict(value=0.0, constant=False)},
   rules={"kc": "k1*k2", "kd": "kc + k1", "Bd": "2*kd"},
   reactions={"r1": dict(R={"Bd": 1}, P={"A": 1}, law="c1*kd*Bd"), "r2": dict(R={"A": 1}, law="c1*kc*A")},
   expected=dict(states=["A"], removed=[], rule_values={"kc": "k1*k2", "kd": "k1*k2+k1", "Bd": "2*(k1*k2+k1)"},
                 rates={"r1": "c1*(k1*k2+k1)*(2*(k1*k2+k1))", "r2": "c1*(k1*k2)*A"}, ddt={"A": "(r1-r2)/c1"}))
fx("F08_local_shadow",
   comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=0.5)}, params={"k": 0.7},
   reactions={"r1": dict(R={"A": 1}, P={"B": 1}, law="c1*k*A", local={"k": 0.2}), "r2": dict(R={"B": 1}, law="c1*k*B")},
   expected=dict(states=["A", "B"], removed=[], rates={"r1": "c1*r1__k*A", "r2": "c1*k*B"},
                 ddt={"A": "-r1/c1", "B": "(r1-r2)/c1"}))
fx("F09_time",
   comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0)}, params={"k1": 0.3, "k2": 0.7, "w": 1.3},
   reactions={"r1": dict(P={"A": 1}, law="c1*k1*(2 + sin(w*time))"), "r2": dict(R={"A": 1}, law="c1*k2*A")},
   times=[0.0, 0.3, 1.7, 12.5],
   expected=dict(states=["A"], removed=[], rates={"r1": "c1*k1*(2+sin(w*time))", "r2": "c1*k2*A"}, ddt={"A": "(r1-r2)/c1"}))
fx("F10_inactive_exponent",
   comps={"c1": dict(size=2.0)},
   species={"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=0.5),
            "Bd1": dict(comp="c1", conc=0.8, boundary=True), "Bd2": dict(comp="c1", conc=0.1, boundary=True)},
   params={"Vm": 1.5, "K": 0.8, "n": 2.5, "k2": 0.4, "k3": 0.9},
   reactions={"r1": dict(R={"A": 1}, P={"B": 1}, law="c1*Vm*A^n/(K^n + A^n)"), "r2": dict(R={"B": 1}, law="c1*k2*B"),
              "r3": dict(R={"Bd1": 1}, P={"Bd2": 1}, law="c1*k3*Bd1")},
   fixed=["n"], targeted=[{"A": 0.0}],
   expected=dict(states=["A", "B"], removed=["r3"], fixed=["n"],
                 rates={"r1": "c1*Vm*A**2.5/(K**2.5+A**2.5)", "r2": "c1*k2*B"}, ddt={"A": "-r1/c1", "B": "(r1-r2)/c1"}))
fx("FBRa_abs",
   comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0), "B": dict(comp="c1", conc=0.5)},
   params={"k1": 0.3, "k5": 1.0, "k6": 0.7, "k7": 0.4},
   reactions={"r0": dict(P={"A": 1}, law="c1*k1"), "r3": dict(R={"A": 1}, P={"B": 1}, law="c1*abs(k5 - A)*k6"),
              "r4": dict(R={"B": 1}, law="c1*k7*B")},
   targeted=[{"A": 0.2, "k5": 1.0}, {"A": 3.0, "k5": 1.0}, {"A": 1.0, "k5": 1.0}, {"A": 0.5, "k5": -2.0}, {"A": 0.0, "k5": 1.0}],
   expected=dict(states=["A", "B"], removed=[], rates={"r0": "c1*k1", "r3": "c1*abs(k5-A)*k6", "r4": "c1*k7*B"},
                 ddt={"A": "(r0-r3)/c1", "B": "(r3-r4)/c1"}))
fx("FBRb_max_min", levels=("L3V2",),
   comps={"c1": dict(size=2.0)}, species={"A": dict(comp="c1", conc=1.0)},
   params={"k1": 0.5, "k2": 0.5, "k3": 0.5, "k4": 0.5},
   reactions={"r1": dict(P={"A": 1}, law="c1*max(k1, k2*A)"), "r2": dict(R={"A": 1}, law="c1*min(k3*A, k4)")},
   targeted=[{"A": 0.2, "k1": 0.5, "k2": 0.5, "k3": 0.5, "k4": 0.5}, {"A": 4.0, "k1": 0.5, "k2": 0.5, "k3": 0.5, "k4": 0.5},
             {"A": 0.0, "k1": 0.5, "k2": 0.5, "k3": 0.5, "k4": 0.5}],
   expected=dict(states=["A"], removed=[], rates={"r1": "c1*max(k1,k2*A)", "r2": "c1*min(k3*A,k4)"}, ddt={"A": "(r1-r2)/c1"},
                 note="max and min exist only from Level 3 Version 2; a reference that rejects the file makes its blocks PARTIAL."))

# ------------------------------------------------------------------------------- initial-assignment fixtures (layer 2)
IAROW = dict(constraint="initial assignment", torus_role="free parameter", transformation="relaxed", provision=None,
             verdict="UNDOCUMENTED")
fx("FIA1_sum", comps={"c1": dict(size=1.0)}, species={"x": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "p2": 0.6},
   ia={"p2": "2*p1"}, reactions={"r1": dict(R={"x": 1}, law="c1*(p1+p2)*x")},
   expected=dict(states=["x"], removed=[], rates={"r1": "c1*(p1+p2)*x"}, ddt={"x": "-r1/c1"}, ia_values={"p2": "2*p1"},
                 manifest={"p2": dict(IAROW, depends=["p1"], klass="P-P")},
                 l2c=dict(d=1, compatible=1, dpi=0, dpi_compatible=0, support=[], support_compatible=[],
                          status="certified compatible")))
fx("FIA2_certificate", comps={"c1": dict(size=1.0)}, species={"x": dict(comp="c1", conc=1.0)}, params={"p1": 0.3, "p2": 0.6},
   ia={"p2": "2*p1"}, reactions={"r1": dict(P={"x": 1}, law="c1*p1"), "r2": dict(R={"x": 1}, law="c1*p2*x")},
   expected=dict(states=["x"], removed=[], rates={"r1": "c1*p1", "r2": "c1*p2*x"}, ddt={"x": "(r1-r2)/c1"},
                 ia_values={"p2": "2*p1"}, manifest={"p2": dict(IAROW, depends=["p1"], klass="P-P")},
                 l2c=dict(d=1, compatible=0, dpi=1, dpi_compatible=0, support=["p1"], support_compatible=[],
                          status="demonstrated reduction")))
fx("FIA3_state", comps={"c1": dict(size=1.0)}, species={"x": dict(comp="c1", conc=1.0)}, params={"p": 0.3},
   ia={"p": "x"}, reactions={"r1": dict(R={"x": 1}, law="c1*p*x")},
   expected=dict(states=["x"], removed=[], rates={"r1": "c1*p*x"}, ddt={"x": "-r1/c1"}, ia_values={"p": "x"},
                 manifest={"p": dict(IAROW, depends=["x"], klass="P-S")},
                 l2c=dict(d=1, compatible=0, dpi=0, dpi_compatible=0, support=[], support_compatible=[],
                          status="demonstrated reduction")))
fx("FBD_basis", **variant(MOD, ia={"p2": "2*p1"}),
   )
FX["FBD_basis"]["expected"].update(ia_values={"p2": "2*p1"}, manifest={"p2": dict(IAROW, depends=["p1"], klass="P-P")},
    l2c=dict(d=2, compatible=1, dpi=2, dpi_compatible=1, support=["p1", "p2"], support_compatible=["p1", "p2"],
             status="demonstrated reduction", vectorwise_original_basis=0, vectorwise_changed_basis=1))
fx("FIA4_chain_mixed", **variant(MOD, ia={"q": "c1*p1", "p2": "q + p1"}))
FX["FIA4_chain_mixed"]["params"]["q"] = 0.3
FX["FIA4_chain_mixed"]["expected"].update(ia_values={"q": "c1*p1", "p2": "c1*p1+p1"},
    manifest={"p2": dict(IAROW, depends=["p1", "q"], klass="chained"), "q": dict(constraint="initial assignment", torus_role="absent", klass="mixed")},
    l2c=dict(d=2, compatible=1, dpi=2, dpi_compatible=1, support=["p1", "p2"], support_compatible=["p1", "p2"],
             status="demonstrated reduction", diagonal_extension_compatible=1))
fx("FIA5_value_setting", **variant(ONE, ia={"p1": "2*c1"}))
FX["FIA5_value_setting"]["expected"].update(ia_values={"p1": "2*c1"},
    manifest={"p1": dict(IAROW, depends=["c1"], klass="value-setting")},
    l2c=dict(d=1, compatible=1, dpi=1, dpi_compatible=1, support=["p1"], support_compatible=["p1"], status="certified compatible",
             variant_b=dict(compatible=0, dpi_compatible=0, support_compatible=[])))
fx("FIA5z_value_zero", **variant(ONE, ia={"p1": "0*c1"}))
FX["FIA5z_value_zero"]["expected"].update(ia_values={"p1": "0*c1"},
    manifest={"p1": dict(IAROW, depends=["c1"], klass="value-setting")},
    l2c=dict(d=1, compatible=1, dpi=1, dpi_compatible=1, support=["p1"], support_compatible=["p1"], status="certified compatible",
             variant_b=dict(compatible=1, dpi_compatible=1, support_compatible=["p1"])))
fx("FIA6_nonrational", **variant(MOD, ia={"p2": "exp(p1)"}))
FX["FIA6_nonrational"]["expected"].update(ia_values={"p2": "exp(p1)"},
    manifest={"p2": dict(IAROW, depends=["p1"], klass="P-P")},
    l2c=dict(d=2, compatible=0, dpi=2, dpi_compatible=0, support=["p1", "p2"], support_compatible=[],
             status="unresolved", true_dimension_interval=[0, 1], witness_required=True))
fx("FIA7_chain_elimination", **variant(MOD, ia={"q": "p1 + 1", "p2": "q - 1"}))
FX["FIA7_chain_elimination"]["params"]["q"] = 1.3
FX["FIA7_chain_elimination"]["expected"].update(ia_values={"q": "p1+1", "p2": "p1"},
    manifest={"p2": dict(IAROW, depends=["q"], klass="chained")},
    l2c=dict(d=2, compatible=1, dpi=2, dpi_compatible=1, support=["p1", "p2"], support_compatible=["p1", "p2"],
             status="demonstrated reduction", diagonal_extension_compatible=0))

# --------------------------------------------------------------------------------------- export fixtures (layer 3)
# Hand-written Julia source in the syntax of the historical input files. FX1 is F01 (compartment sizes 2 and 5 inlined);
# FX2 is F08 (a local parameter).
JL = {
 "FX1_S_abs.jl": ("F01_assembly_volume", "S_abs", """ode = @ODEmodel(
    x_A'(t) = -p_k1*x_A(t) - 2*p_k3*x_A(t)^2,
    x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t) + 2*p_k3*x_A(t)^2/5,
    y1(t) = x_A(t),
    y2(t) = x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
"""),
 "FX1_S_rel.jl": ("F01_assembly_volume", "S_rel", """ode = @ODEmodel(
    x_A'(t) = -p_k1*x_A(t) - 2*p_k3*x_A(t)^2,
    x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t) + 2*p_k3*x_A(t)^2/5,
    y1(t) = c_A * x_A(t),
    y2(t) = c_B * x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
"""),
 "FX1_S_panel.jl": ("F01_assembly_volume", "S_panel", """ode = @ODEmodel(
    x_A'(t) = -p_k1*x_A(t) - 2*p_k3*x_A(t)^2,
    x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t) + 2*p_k3*x_A(t)^2/5,
    y1(t) = x_A(t),
    y2(t) = c_B * x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
"""),
 "FX2_S_abs.jl": ("F08_local_shadow", "S_abs", """ode = @ODEmodel(
    x_A'(t) = -p_r1__k*x_A(t),
    x_B'(t) = p_r1__k*x_A(t) - p_k*x_B(t),
    y1(t) = x_A(t),
    y2(t) = x_B(t)
)
t0 = time()
res = assess_identifiability(ode)
"""),
}
JL_EXPECT = {
 "FX1": dict(model="F01_assembly_volume", states=["A", "B"], parameters=["k1", "k2", "k3"], panel=["A"],
             rhs={"A": "(-(c1*k1*A) - 2*(c1*k3*A*A))/c1", "B": "((c1*k1*A) + (c1*k3*A*A) - (c2*k2*B))/c2"},
             known={"c1": "2", "c2": "5"}),
 "FX2": dict(model="F08_local_shadow", states=["A", "B"], parameters=["k", "r1::k"],
             rhs={"A": "-(c1*r1__k*A)/c1", "B": "((c1*r1__k*A) - (c1*k*B))/c1"}, known={"c1": "2"}),
}

# -------------------------------------------------------------------------------------------------------- mutations
MUT = [
 dict(n="1", what="volume factor dropped on side T", fixture="F01_assembly_volume", block="L1-D", expect="FAIL"),
 dict(n="2", what="hasOnlySubstanceUnits flipped on side T", fixture="F02_amount_species", block="L1-D", expect="FAIL"),
 dict(n="3", what="boundary species made dynamic on side T", fixture="F05_boundary_constant", block="L1-E", expect="FAIL"),
 dict(n="4", what="assignment rule left unsubstituted on side T", fixture="F06_assignment_rules", block="L1-C", expect="FAIL"),
 dict(n="5", what="local and global parameter swapped on side T", fixture="F08_local_shadow", block="L1-C", expect="FAIL"),
 dict(n="6", what="stoichiometric sign flipped on side T", fixture="F01_assembly_volume", block="L1-D", expect="FAIL"),
 dict(n="7", what="time frozen at 0 on side T", fixture="F09_time", block="L1-C", expect="FAIL"),
 dict(n="8", what="stale assignment-rule value after a dependency changes, side T", fixture="F06_assignment_rules", block="L1-B", expect="FAIL"),
 dict(n="9", what="known compartment size made an unknown on side T", fixture="F01_assembly_volume", block="manifest", expect="INCONSISTENT"),
 dict(n="10", what="unknown parameter fixed at its value on side T", fixture="F01_assembly_volume", block="manifest", expect="INCONSISTENT"),
 dict(n="11", what="initial-assignment dependency removed from the SBML-side record", fixture="FIA2_certificate", block="manifest",
      expect="differs from the expected manifest"),
 dict(n="12", what="initial condition declared known in the call line", fixture="FX1_S_abs.jl", block="L3-H", expect="FAIL"),
 dict(n="13", what="two independent output gains shared", fixture="FX1_S_rel.jl", block="L3-G", expect="FAIL"),
 dict(n="14", what="absolute output made relative", fixture="FX1_S_abs.jl", block="L3-G", expect="FAIL"),
 dict(n="15a", what="two parameters exchanged in one equation of the Julia source", fixture="FX1_S_abs.jl",
      block="L3-A / L3-D / L3-E", expect="L3-A FAIL; L3-D PASS (needs Julia); L3-E FAIL"),
 dict(n="15b", what="two SBML identifiers mapped to one Julia symbol", fixture="FX1_S_abs.jl", block="L3-B / manifest", expect="FAIL"),
 dict(n="15c", what="a parameter replaced by its numerical value in the Julia source", fixture="FX1_S_abs.jl", block="L3-E / manifest", expect="FAIL"),
 dict(n="15d", what="control: consistent one-to-one renaming of every symbol", fixture="FX1_S_abs.jl", block="L3-E", expect="PASS"),
 dict(n="16", what="L2-C computed vector by vector", fixture="FBD_basis", block="L2-C invariance", expect="invariance check fails"),
]


# ------------------------------------------------------------------------------------------------------- SBML writer
def check(code, what):
    if code is None or (isinstance(code, int) and not code == libsbml.LIBSBML_OPERATION_SUCCESS):
        raise RuntimeError(f"libsbml failed: {what} ({code})")


def math(s):
    ast = libsbml.parseL3Formula(s)
    if ast is None:
        raise RuntimeError(f"cannot parse {s}: {libsbml.getLastParseL3Error()}")
    return ast


def build(fid, spec, lname):
    level, version = LEVELS[lname]
    doc = libsbml.SBMLDocument(level, version); m = doc.createModel(); check(m.setId(fid), "model id")
    for cid, c in spec["comps"].items():
        k = m.createCompartment(); check(k.setId(cid), "comp"); k.setConstant(True)
        dim = c.get("dim", 3)
        check(k.setSpatialDimensions(dim), "dim")
        if "size" in c:
            check(k.setSize(c["size"]), "size")
    for sid, s in spec["species"].items():
        x = m.createSpecies(); check(x.setId(sid), "species"); check(x.setCompartment(s["comp"]), "comp of species")
        x.setHasOnlySubstanceUnits(bool(s.get("hosu", False))); x.setBoundaryCondition(bool(s.get("boundary", False)))
        x.setConstant(bool(s.get("constant", False)))
        if "amount" in s:
            check(x.setInitialAmount(s["amount"]), "amount")
        else:
            check(x.setInitialConcentration(s["conc"]), "conc")
    for pid, p in spec["params"].items():
        p = p if isinstance(p, dict) else dict(value=p)
        q = m.createParameter(); check(q.setId(pid), "param"); check(q.setValue(p["value"]), "value")
        q.setConstant(bool(p.get("constant", True)))
    for target, f in spec.get("rules", {}).items():
        r = m.createAssignmentRule(); check(r.setVariable(target), "rule"); check(r.setMath(math(f)), "rule math")
    for target, f in spec.get("ia", {}).items():
        r = m.createInitialAssignment(); check(r.setSymbol(target), "ia"); check(r.setMath(math(f)), "ia math")
    for rid, r in spec["reactions"].items():
        x = m.createReaction(); check(x.setId(rid), "reaction"); x.setReversible(False)
        if level == 3:
            x.setFast(False)
        for sid, n in r.get("R", {}).items():
            sr = x.createReactant(); check(sr.setSpecies(sid), "reactant"); check(sr.setStoichiometry(float(n)), "stoich")
            if level == 3:
                sr.setConstant(True)
        for sid, n in r.get("P", {}).items():
            sr = x.createProduct(); check(sr.setSpecies(sid), "product"); check(sr.setStoichiometry(float(n)), "stoich")
            if level == 3:
                sr.setConstant(True)
        for sid in r.get("M", []):
            mr = x.createModifier(); check(mr.setSpecies(sid), "modifier")
        kl = x.createKineticLaw(); check(kl.setMath(math(r["law"])), "law")
        for lid, v in r.get("local", {}).items():
            lp = kl.createLocalParameter() if level == 3 else kl.createParameter()
            check(lp.setId(lid), "local"); check(lp.setValue(v), "local value")
    return libsbml.writeSBMLToString(doc)


os.makedirs(OUT, exist_ok=True)
for fid, spec in FX.items():
    for lname in spec["levels"]:
        open(os.path.join(OUT, f"{fid}_{lname}.xml"), "w").write(build(fid, spec, lname))
for fn, (_, _, text) in JL.items():
    open(os.path.join(OUT, fn), "w").write(text)
exp = {fid: dict(levels=s["levels"], params={k: (v if not isinstance(v, dict) else v["value"]) for k, v in s["params"].items()},
                 comps=s["comps"], species=s["species"], rules=s.get("rules", {}), ia=s.get("ia", {}),
                 locals={rid: r.get("local", {}) for rid, r in s["reactions"].items() if r.get("local")},
                 fixed=s.get("fixed", []), targeted=s.get("targeted", []), times=s.get("times", [0.0]), expected=s["expected"])
       for fid, s in FX.items()}
json.dump(dict(fixtures=exp, julia={fn: dict(model=a, scenario=b) for fn, (a, b, _) in JL.items()}, julia_expected=JL_EXPECT),
          open(os.path.join(OUT, "expected.json"), "w"), indent=1, sort_keys=True)
json.dump(MUT, open(os.path.join(OUT, "mutations.json"), "w"), indent=1)
print(len(FX), "fixtures,", sum(len(s["levels"]) for s in FX.values()), "SBML files,", len(JL), "Julia files,", len(MUT), "mutations")
