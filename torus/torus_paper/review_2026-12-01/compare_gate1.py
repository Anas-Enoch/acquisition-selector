#!/usr/bin/env python3
"""Post-hoc comparison (written after the item-3 run): exact ODE-level gaps versus the census's numeric gate 1 and
the BM2-A labels. usage: python3 compare_gate1.py ODE_RESULTS.jsonl CENSUS_DERIVED.jsonl [OUT.txt]"""
import json, sys
from collections import Counter

BM2A = {"320": "exact missed", "321": "exact missed", "463": "exact missed", "863": "exact missed",
        "217": "near-symmetry", "293": "near-symmetry", "426": "near-symmetry", "608": "near-symmetry",
        "1022": "near-symmetry", "246": "artefact of the check", "385": "artefact of the check",
        "1042": "unresolved"}
ode = {r["file"]: r for r in map(json.loads, open(sys.argv[1]))}
cen = {r["file"]: r for r in map(json.loads, open(sys.argv[2]))}
num = lambda f: str(int(f[5:15]))
L = []; P = L.append
for mode in ("dynamic", "steady"):
    P(f"== {mode}")
    tab = Counter()
    for f, r in sorted(ode.items()):
        if not r["status"] == "ok":
            continue
        x = r[mode]
        if x.get("dim_F") is not None:
            ode_state = "gap" if x["dim_F"] > x["dim_T"] else "equal"
        else:
            ode_state = "equal (tier 2)" if x.get("certified_equal") else "unresolved"
        nc = (cen[f].get(mode) or {}).get("numeric_check") or {}
        flagged = nc.get("numeric_dim") is not None and not nc.get("numeric_dim") == nc.get("symbolic_dim")
        tab[(ode_state, "gate 1 flagged" if flagged else "gate 1 not flagged")] += 1
        if ode_state in ("gap", "unresolved") or flagged:
            P(f"  BIOMD {num(f)}: ODE-level {ode_state}"
              + (f" ({x['dim_T']} -> {x['dim_F']})" if ode_state == "gap" else "")
              + f"; gate 1 numeric {nc.get('numeric_dim')} vs {nc.get('symbolic_dim')}"
              + f", extra exact {nc.get('extra_exact')}; BM2-A: {BM2A.get(num(f), '-')}")
    for k, v in sorted(tab.items()):
        P(f"  {k[0]:>15} | {k[1]:<20} {v}")
nr = [f for f, r in ode.items() if not r["status"] == "ok"]
P(f"non-rational or failed: {len(nr)}; BM2-A models among them: "
  + str(sorted(num(f) for f in nr if num(f) in BM2A)))
text = "\n".join(L) + "\n"
print(text, end="")
if len(sys.argv) > 3:
    open(sys.argv[3], "w").write(text)
