#!/usr/bin/env python3
"""EXPLORATORY diagnostic for the R1 exception: BIOMD 579 alone under v4.4 and v4.5 on one cloud machine, one job,
limit 1800 s. Not an acceptance run. usage: diag_579_compare.py DIAG_DIR V44_DERIVED.jsonl OUT.json"""
import json, sys
O, MAC, OUT = sys.argv[1:4]
a = json.loads(open(O + "/v44/torus_results.jsonl").readline()); b = json.loads(open(O + "/v45/torus_results.jsonl").readline())
mac = [r for r in map(json.loads, open(MAC)) if r["file"] == "BIOMD0000000579.xml"][0]
GATE = {"numeric_check", "trajectory_check", "parse_check", "gap"}


def walk(x, y, w, out, gate=False):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "seconds": continue
            g = gate or k in GATE
            if not isinstance(y, dict) or k not in y: out.append((w + [k], "missing", g)); continue
            walk(v, y[k], w + [k], out, g)
    elif x != y:
        out.append((w, (str(x)[:60], str(y)[:60]), gate))


R = dict(label="EXPLORATORY, cloud machine, one job, limit 1800 s", status=[a["status"], b["status"]],
         seconds_cloud_v44=a["seconds"], seconds_cloud_v45=b["seconds"], ratio=round(b["seconds"] / a["seconds"], 3),
         seconds_mac_v44_record=mac["seconds"], comparisons={})
for name, x, y in (("cloud v4.4 -> cloud v4.5", a, b), ("Mac v4.4 record -> cloud v4.5", mac, b), ("Mac v4.4 record -> cloud v4.4", mac, a)):
    out = []; walk(x, y, [], out)
    sub = [o for o in out if not o[2]]; gt = [o for o in out if o[2]]
    R["comparisons"][name] = dict(substantive_differences=len(sub), substantive=[[".".join(o[0]), o[1]] for o in sub[:10]],
                                  gate_output_differences=len(gt), gate=[[".".join(o[0]), o[1]] for o in gt[:10]])
s = b["steady"]; g = b["guard_times_ns"]
R["v45_new_fields"] = dict(guard_status=b["guard_status"], guard_pairs=b["guard_pairs"],
                           unsupported=b["exact_stoichiometry_unsupported"], blocked=len(b["blocked_reactions"]),
                           n_reactions=b["n_reactions"],
                           **{k: s[k] for k in ("param_acting_dim", "param_dim_after_all_abs_conc", "rank_conc_and_flux",
                                                "rank_conc_and_flux_excl_blocked", "param_dim_after_all_conc_and_flux",
                                                "param_dim_after_all_conc_and_flux_excl_blocked")},
                           selection_all={k: (v if not isinstance(v, list) else "list of %d" % len(v)) for k, v in (s.get("param_selection_conc_flux") or {}).items()},
                           selection_reduced={k: (v if not isinstance(v, list) else "list of %d" % len(v)) for k, v in (s.get("param_selection_conc_flux_excl_blocked") or {}).items()},
                           synergy_all=s.get("synergy_pairs") if not isinstance(s.get("synergy_pairs"), list) else len(s["synergy_pairs"]),
                           synergy_reduced=s.get("synergy_pairs_excl_blocked") if not isinstance(s.get("synergy_pairs_excl_blocked"), list) else len(s["synergy_pairs_excl_blocked"]),
                           guard_interval_s=(g["ack"] - g["compare_start"]) / 1e9)
json.dump(R, open(OUT, "w"), indent=1); print(json.dumps(R, indent=1))
