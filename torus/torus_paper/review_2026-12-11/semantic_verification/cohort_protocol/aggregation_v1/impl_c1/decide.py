#!/usr/bin/env python3
"""decide.py — applies the frozen criterion (AGGREGATION_EXPECTATIONS_v1.json, `criterion`; erratum E1) to qualification_results.json.
usage: decide.py RESULTS_JSON OUT_JSON. Hashed before the run of record. No partial pass."""
import json, sys

r = json.load(open(sys.argv[1]))
crit = []
crit.append(("inputs are the frozen files", all(v["ok"] for v in r["inputs"].values())))
crit.append(("1. inventory builder reproduces every frozen count (with erratum E1)", r["inventory"]["mismatches"] == [] and r["inventory"]["unexpected_keys"] == []))
rk = r["ranks"]
crit.append(("2. exact ranks equal the record on every regular block", rk["mismatches"] == [] and sum(rk["compared"].values()) > 0))
crit.append(("2. empty-domain blocks at their hand values, every hand value found", bool(rk["empty_domain"]) and all(v["ok"] for v in rk["empty_domain"].values())
             and rk["empty_domain_missing"] == [] and rk["empty_domain_unlisted"] == {}))
s = r["synthetic"]
crit.append(("3. synthetic set accepted; every cell, per-model fact, invariant and structural rule as expected", s["accepted"] and s["problems"] == []))
crit.append(("4. every input mutation as expected", len(r["input_mutations"]) == 19 and all(m["ok"] for m in r["input_mutations"])))
crit.append(("5. every output mutation rejected", len(r["output_mutations"]) == 12 and all(m["rejected"] for m in r["output_mutations"])))
crit.append(("5. the unmutated output passes the check", r["unmutated_output_passes"] is True))
ok = all(v for _, v in crit)
out = dict(decision=("PASS" if ok else "FAIL"), criteria=[dict(criterion=c, met=v) for c, v in crit],
           counts=dict(inventory_counts_compared=r["inventory"]["compared"], rank_blocks_compared=rk["compared"], rank_blocks_total=sum(rk["compared"].values()),
                       empty_domain_blocks=len(rk["empty_domain"]), synthetic_cells=s["cells"], synthetic_per_model_rows=s["per_model_rows"],
                       input_mutations_as_expected=sum(m["ok"] for m in r["input_mutations"]), output_mutations_rejected=sum(m["rejected"] for m in r["output_mutations"])),
           erratum_E1_original_typed_cells=r["inventory"]["original_typed_cells"],
           note="Under the expectations as originally typed, the cell(s) with value false in erratum_E1_original_typed_cells fail; erratum E1 was recorded and frozen before any aggregation code existed.")
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(out["decision"], json.dumps(out["counts"]))
