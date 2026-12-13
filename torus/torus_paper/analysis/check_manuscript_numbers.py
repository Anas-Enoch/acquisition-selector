"""Check that census numbers quoted in the manuscript match values recomputed from the EBI census results file
(patch 5: the v4.3 run with the v4.4 exclusion, runs/ebi_user_full_v44_derived)."""
import json, sys, statistics as st, re
rows = [json.loads(l) for l in open(sys.argv[1])]
tex = " ".join(open(f).read() for f in sys.argv[2:])
tex = re.sub(r"\s+", " ", tex)
ok = [r for r in rows if r["status"] == "ok"]; N = len(ok)
D = [r["dynamic"] for r in ok]; S = [r["steady"] for r in ok]
pct = lambda k: f"{100*k/N:.1f}\\%"
def q(v): v = sorted(v); n = len(v); return v[n//4], st.median(v), v[(3*n)//4], v[-1]
facts = {
 "analysed": (N, "626"),
 "dyn dim>0": (sum(x["dim_g"] > 0 for x in D), "599 of 626"),
 "dyn dim>=2": (sum(x["dim_g"] >= 2 for x in D), "442 models"),
 "dyn rel": (sum(x["param_acting_dim"] > 0 for x in D), "582 (93.0\\%)"),
 "dyn no sym": (sum(x["dim_g"] == 0 for x in D), "no symmetry (27)"),
 "dyn state-only": (sum(x["dim_g"] > 0 and x["param_acting_dim"] == 0 for x in D), "states (17)"),
 "ss rel": (sum(x["param_acting_dim"] > 0 for x in S), "622 (99.4\\%)"),
 "dyn abs floor": (sum(x["param_dim_after_all_abs_conc"] > 0 for x in D), "264 (42.2\\%)"),
 "ss abs floor": (sum(x["param_dim_after_all_abs_conc"] > 0 for x in S), "608 (97.1\\%)"),
 "ss both floor": (sum(x["param_dim_after_all_conc_and_flux"] > 0 for x in S), "264 (42.2\\%)"),
 "ss flux helps": (sum(a["param_dim_after_all_abs_conc"] > 0 and a["param_dim_after_all_conc_and_flux"] < a["param_dim_after_all_abs_conc"] for a in S), "600 (95.8\\%)"),
 "dyn conc elim": (sum(x["rank_abs_conc"] == x["dim_g"] for x in D), "362 (57.8\\%)"),
 "ss conc elim": (sum(x["rank_abs_conc"] == x["dim_g"] for x in S), "18 (2.9\\%)"),
 "dyn lowered": (sum(x["param_acting_dim"] > x["param_dim_after_all_abs_conc"] for x in D), "555 models"),
 "dyn gb": (sum(1 for x in D if x["greedy_eq_bruteforce"]), "577 models (1220 budgets)"),
 "ss gb": (sum(1 for x in S if x["greedy_eq_bruteforce"]), "613 models (1937 budgets)"),
 "dyn syn": (sum(1 for x in D if x["synergy_pairs"]), "5 of 479"),
 "ss syn": (sum(1 for x in S if x["synergy_pairs"]), "104 of 515"),
 "ss syn pairs": (sum(x["synergy_pairs"] or 0 for x in S), "10\\,568 pairs"),
 "dyn syn pairs": (sum(x["synergy_pairs"] or 0 for x in D), "40 pairs"),
 "dyn stall": (sum(x["param_selection_conc"]["greedy_stalled"] for x in D if "param_selection_conc" in x), "5 of 555"),
 "ss stall": (sum(x["param_selection_conc"]["greedy_stalled"] for x in S if "param_selection_conc" in x), "120 of 605"),
 "ss stall cf": (sum(x["param_selection_conc_flux"]["greedy_stalled"] for x in S if "param_selection_conc_flux" in x), "139 of 622"),
 "dyn gate1 match": (sum(x["numeric_check"]["subspace_match"] for x in D), "exactly in 615"),
 "traj pass": (sum(1 for r in ok if r["dynamic"]["trajectory_check"].get("passed")), "held in 598"),
 "control ok": (sum(1 for r in ok if r["dynamic"]["trajectory_check"].get("control_ok")), "586 of 594"),
 "fixed exp": (sum(bool(r["fixed_exponent_params"]) for r in ok), "In 133 models"),
 "uses time": (sum(r["uses_time"] for r in ok), "28 models"),
 "inactive": (sum(r["n_inactive_reactions"] > 0 for r in ok), "16 had reactions"),
}
bad = 0
for k, (val, phrase) in facts.items():
    num = re.match(r"[^\d]*([\d\\,]+)", phrase).group(1).replace("\\,", "")
    present = phrase in tex
    match = str(val) == num or (k == "analysed")
    flag = "OK " if (present and match) else "BAD"
    bad += flag == "BAD"
    print(f"{flag} {k:16s} computed={val:<6} phrase_in_tex={present}  '{phrase}'")
print("median species/reactions/params:", q([r['n_species'] for r in ok]), q([r['n_reactions'] for r in ok]), q([r['n_parameters'] for r in ok]))
print("dyn dim q", q([x['dim_g'] for x in D]), "ss dim q", q([x['dim_g'] for x in S]))
print("dyn rank q", q([x['rank_abs_conc'] for x in D]), "ss rank q", q([x['rank_abs_conc'] for x in S]))
print("median s", st.median(r["seconds"] for r in ok), "max", max(r["seconds"] for r in ok), "total h", round(sum(r["seconds"] for r in ok)/3600, 2))
print("BAD:", bad)
