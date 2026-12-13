#!/usr/bin/env python3
"""Checks every BM3 number quoted in the manuscript (patch 9) against the BM3 result files.
usage: python3 check_bm3_numbers.py BM3_A.jsonl BM3_SIJL_DIR TEX [TEX ...]"""
import json, os, re, sys

A = [json.loads(l) for l in open(sys.argv[1])]
D = sys.argv[2]
C = json.load(open(os.path.join(D, "bm3_comparison.json")))
P = json.load(open(os.path.join(D, "predictions.json")))
tex = re.sub(r"\s+", " ", " ".join(open(f).read() for f in sys.argv[3:]))
T = C["totals"]
panels = [x for r in A if r["status"] == "ok" for x in r["panels"].values()]
a2 = [x for x in panels if x["A2"] == "computed" and x["item3_equal"]]
gaps = [x for x in panels if x["A2"] == "computed" and not x["item3_equal"]]
models = sorted({k.split("|")[0] for k in P if k.endswith("|meta")})
facts = [
    ("panels", len(panels), "2337 panels"), ("panels (results)", len(panels), "All 2337 panels"),
    ("A1 pass", sum(x["A1_pass"] for x in panels), "All 2337 panels attained"),
    ("A2 pass", f"{sum(x['A2_equal'] for x in a2)} of {len(a2)}", "A2 passed in every evaluable comparison"),
    ("gap panels breaking a missed direction", sum(x["ode_d_pi_panel"] == x["d_pi_panel"] for x in gaps),
     "the panels broke none of the missed directions"),
    ("BM3 models", len(models), "For 150 models"), ("runs", T["runs"], "Of 450 independent-tool runs"),
    ("completed", T["done"], "447 completed"), ("B1 contradictions", len(T["contradictions"]), "B1 passed with zero contradictions"),
    ("B3", f"{len(T['b3_exceptions'])} of {T['b3_checked']}", "zero exceptions among 204 parameters"),
    ("B2", f"{T['b2_equal']} of {T['b2_models']}", "agreed in 124 of 149 evaluable models"),
    ("B2 lost parameters", sum(len(e["only_abs"]) for e in T["b2_exceptions"]), "97 additional parameters"),
    ("B2 exception models", len(T["b2_exceptions"]), "across the other 25 models"),
    ("targeted", f"{T['targeted_id_panel']} of {T['targeted']}; S_rel {T['targeted_id_rel']}", "Of the 674 parameters the panels targeted, 603"),
]
for name, val, phrase in facts:
    print(f"{name:<40} {str(val):<28} {'FOUND' if phrase in tex else 'not found'}  [{phrase}]")
