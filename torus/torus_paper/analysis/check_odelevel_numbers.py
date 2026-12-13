#!/usr/bin/env python3
"""Checks every number of the ODE-level comparison quoted in the manuscript (patch 7) against the result files.
usage: python3 check_odelevel_numbers.py ODE_RESULTS.jsonl CENSUS_DERIVED.jsonl DESR_CHECK.jsonl TEX [TEX ...]"""
import json, re, sys
from collections import Counter

ode = [json.loads(l) for l in open(sys.argv[1])]
cen = {r["file"]: r for r in map(json.loads, open(sys.argv[2]))}
desr = [json.loads(l) for l in open(sys.argv[3])]
tex = re.sub(r"\s+", " ", " ".join(open(f).read() for f in sys.argv[4:]))
num = lambda f: int(f[5:15])
ok = [r for r in ode if r["status"] == "ok"]
nr = Counter(r["reason"] for r in ode if r["status"] == "nonrational")
t1 = [r for r in ok if r["tier1"] == "done"]
t2 = [r for r in ok if not r["tier1"] == "done"]
eq = {m: [r for r in t1 if r[m]["equal"]] + [r for r in t2 if r[m].get("certified_equal")] for m in ("dynamic", "steady")}
gaps = {m: sorted((num(r["file"]), r[m]["dim_T"], r[m]["dim_F"]) for r in t1 if not r[m]["equal"]) for m in ("dynamic", "steady")}
unres = {m: sorted(num(r["file"]) for r in t2 if not r[m].get("certified_equal")) for m in ("dynamic", "steady")}
flag = lambda r, m: (lambda nc: nc.get("numeric_dim") is not None and not nc["numeric_dim"] == nc["symbolic_dim"])(
    (cen[r["file"]].get(m) or {}).get("numeric_check") or {})
flagged_equal = sorted({num(r["file"]) for r in ok for m in ("dynamic", "steady") if flag(r, m) and r in eq[m]})
gap_flagged = all(flag(r, m) for m in ("dynamic", "steady") for r in t1 if not r[m]["equal"])
bound_eq = sum(1 for r in t1 if all(r["modp"].get(f"{m}_upper") == r[m]["dim_F"] for m in ("dynamic", "steady")))
bound_ne = sum(1 for r in t1 if "status" in r["modp"])
r239 = next(r for r in ode if num(r["file"]) == 239)
dk = Counter((r["status"], r.get("same_lattice")) for r in desr)
dok = [r for r in desr if r["status"] == "ok"]
facts = [
    ("analysed", len(ode), "Of the 626 analysed models"),
    ("rational", len(ok), "487 have rational right-hand sides"),
    ("non-rational", len(ode) - len(ok), "The other 139"),
    ("non-integer power", nr["non-integer power of an unknown"], "non-integer power (96)"),
    ("exp", nr["function exp of an unknown"], "exponential (31)"),
    ("log", nr["function log of an unknown"], "logarithm (8)"),
    ("abs", nr["function Abs of an unknown"], "absolute value (2)"),
    ("tanh", nr["function tanh of an unknown"], "hyperbolic tangent (2)"),
    ("tier 1", len(t1), "computed exactly for 474 of the 487"),
    ("tier 2 settled", sum(1 for r in t2 if r["dynamic"].get("certified_equal") and r["steady"].get("certified_equal")),
     "settled 12 of the other 13"),
    ("equal dynamic", len(eq["dynamic"]), "In 482 of the 487 rational models"),
    ("equal steady", len(eq["steady"]), "In 482 of the 487 rational models"),
    ("inclusion", sum(1 for r in t1 if r["dynamic"]["inclusion"] and r["steady"]["inclusion"]), "held in every model"),
    ("gaps dynamic", gaps["dynamic"], "BIOMD 320, 321, 463 and 863"),
    ("gap dims", [(a, b) for _, a, b in gaps["dynamic"]], "dimension 3 to 6, 2 to 5, 5 to 6 and 4 to 5"),
    ("gaps steady = dynamic", [g[0] for g in gaps["steady"]] == [g[0] for g in gaps["dynamic"]], "in both regimes"),
    ("gate 1 flagged all gaps", gap_flagged, "Gate~1 had flagged all four"),
    ("gate 1 flagged, equal", flagged_equal, "BIOMD 293 and 608"),
    ("unresolved", unres["dynamic"], "BIOMD 239"),
    ("239 unknowns", r239["n_unknowns"], "363 unknowns"),
    ("239 reason", (r239["tier1"], r239["modp"].get("status")), "exceeded 3\\,GiB"),
    ("bound equal", bound_eq, "in all 465 models"),
    ("bound not evaluable", bound_ne, "(not in text)"),
    ("desr", dict(dk), "(see DESR sentence)"),
    ("desr ok all same", all(r["same_lattice"] for r in dok), "same lattice"),
    ("intro/discussion", (len(ok), len(gaps["dynamic"]), len(eq["dynamic"])), "4 of the 487 rational models"),
]
for name, val, phrase in facts:
    found = phrase in tex if not phrase.startswith("(") else None
    print(f"{name:<26} {str(val):<60} {'FOUND' if found else 'not found' if found is False else ''}  [{phrase}]")
