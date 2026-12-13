#!/usr/bin/env python3
"""decide_driver_v1_1.py — decision of the driver v1.1 qualification (correction specification v1.1 §6). usage: RESULTS OUT.
PASS only if the frozen inputs are as pinned and V1–V14 all meet their expectations. No partial pass."""
import json, sys
r = json.load(open(sys.argv[1]))
crit = [("inputs are the frozen files", all(v["ok"] for v in r["inputs"].values()))] + [(f"V{i}", bool(r[f"V{i}"]["ok"])) for i in range(1, 15)]
ok = all(v for _, v in crit) and len(crit) == 15
out = dict(decision="PASS" if ok else "FAIL", criteria=[dict(criterion=c, met=v) for c, v in crit], left_processes=r.get("left_processes"), seconds=r.get("seconds"),
           V13=dict(decision=r["V13"]["decision"], criteria=r["V13"]["criteria"], s1_ok=r["V13"]["s1_ok"]))
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(out["decision"], [c for c, v in crit if not v])
