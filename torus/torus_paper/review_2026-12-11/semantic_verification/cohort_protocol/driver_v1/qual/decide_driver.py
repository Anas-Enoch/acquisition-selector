#!/usr/bin/env python3
"""decide_driver.py — the decision of the integrated driver–aggregator qualification (driver specification v1, section 9; errata E1,
E2). usage: decide_driver.py RESULTS_JSON OUT_JSON. Hashed before the run of record. No partial pass."""
import json, sys
r = json.load(open(sys.argv[1]))
crit = [("inputs are the frozen files", all(v["ok"] for v in r["inputs"].values()))]
for q in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11"):
    crit.append((q, bool(r[q]["ok"])))
for k in sorted(r["controls"], key=lambda x: int(x[1:])):
    crit.append((k, bool(r["controls"][k]["ok"])))
ok = all(v for _, v in crit) and len(crit) == 1 + 11 + 14
out = dict(decision="PASS" if ok else "FAIL", criteria=[dict(criterion=c, met=v) for c, v in crit],
           erratum_E1=dict(q11_dry_run_entries_typed=r["Q11"]["expected_entries_typed"], corrected=r["Q11"]["expected_entries_corrected"],
                           found=r["Q11"]["entries"], typed_value_would_fail=r["Q11"]["entries"] != r["Q11"]["expected_entries_typed"]),
           counts=dict(records=r["Q3"]["counts"], direct_calls=r["Q3"]["direct_calls"], endpoint_compared=r["Q4"]["compared"], layer3_cases=r["Q7"]["cases"],
                       l1g_files=r["Q8"]["files"], plan=r["Q2"]["counts"]), seconds=r["seconds"])
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(out["decision"], [c for c, v in crit if not v])
