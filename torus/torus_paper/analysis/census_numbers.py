"""Recompute every census figure reported in the TORUS manuscript from the EBI v4.3 run (read-only)."""
import json, sys, statistics as st
from collections import Counter
path = sys.argv[1]
rows = [json.loads(l) for l in open(path)]
ok = [r for r in rows if r["status"] == "ok"]
print("models", len(rows), "analysed", len(ok))
def q(v): v = sorted(v); n=len(v); return (v[0], v[n//4], st.median(v), v[(3*n)//4], v[-1])
sp = [r["n_species"] for r in ok]; nr=[r["n_reactions"] for r in ok]; npar=[r["n_parameters"] for r in ok]
print("species min/q1/med/q3/max", q(sp)); print("reactions", q(nr)); print("parameters", q(npar))
for mode in ("dynamic", "steady"):
    R = [r[mode] for r in ok]
    dg = [x["dim_g"] for x in R]; pd = [x["param_acting_dim"] for x in R]
    print(f"\n== {mode} ==")
    print("dim_g quartiles", q(dg), "dim_g==0:", sum(d == 0 for d in dg), "dim_g>=2:", sum(d >= 2 for d in dg))
    print("param_acting_dim>0 (relative-only leave param symmetry):", sum(p > 0 for p in pd), "/", len(R),
          " quartiles", q(pd))
    rc = [x["rank_abs_conc"] for x in R]; rb = [x["rank_conc_and_flux"] for x in R]
    print("rank_abs_conc quartiles", q(rc), "median", st.median(rc))
    fc = [x["param_dim_after_all_abs_conc"] for x in R]; fb = [x["param_dim_after_all_conc_and_flux"] for x in R]
    print("floor_conc>0:", sum(f > 0 for f in fc), " floor_both>0:", sum(f > 0 for f in fb))
    print("all symmetries broken by abs conc (rank_conc==dim_g):", sum(x["rank_abs_conc"] == x["dim_g"] for x in R))
    print("all symmetries broken by conc+flux (rank_both==dim_g):", sum(x["rank_conc_and_flux"] == x["dim_g"] for x in R))
    print("flux lowers param floor (among floor_conc>0):", sum(a > 0 and b < a for a, b in zip(fc, fb)), "/", len(R))
    print("flux raises rank:", sum(b > a for a, b in zip(rc, rb)))
    print("param floor reduced by abs conc at all (pd>fc):", sum(p > f for p, f in zip(pd, fc)))
    print("floor_conc==param_acting (abs conc useless for params) among pd>0:", sum(p > 0 and f == p for p, f in zip(pd, fc)))
    gb = [x["greedy_eq_bruteforce"] for x in R if x["greedy_eq_bruteforce"] is not None]
    nchk = sum(x["greedy_checks"] for x in R)
    print("greedy==bruteforce models:", sum(gb), "/", len(gb), " total budget checks:", nchk)
    syn = [x["synergy_pairs"] for x in R if x["synergy_pairs"] is not None]
    print("synergy pair models:", sum(s > 0 for s in syn), "/", len(syn), " total pairs:", sum(syn))
    for key in ("param_selection_conc", "param_selection_conc_flux"):
        P = [x[key] for x in R if key in x]
        stall = sum(p["greedy_stalled"] for p in P)
        hasmin = [p for p in P if p["min_size"] is not None]
        sub = [p for p in hasmin if p["greedy_size"] > p["min_size"]]
        print(f"{key}: run {len(P)}, stalled {stall}, brute-force min found {len(hasmin)}, greedy larger {len(sub)}",
              [(p["greedy_size"], p["min_size"]) for p in sub])
    nc = [x["numeric_check"] for x in R]
    stt = Counter(n.get("status") for n in nc)
    val = [n for n in nc if n.get("status") == "ok"]
    print("numeric status", dict(stt))
    print("subspace match:", sum(n["subspace_match"] for n in val), "/", len(val))
    print("validated (g in H, g finite ok, no extra exact):",
          sum(n["g_subset_of_numeric"] and n["g_finite_ok"] and n["extra_exact"] == 0 for n in val), "/", len(val))
    print("g not subset of H:", [r["file"][5:15].lstrip("0") for r, n in zip(ok, nc) if n.get("status") == "ok" and not n["g_subset_of_numeric"]])
    print("g finite fail:", [(r["file"][5:15].lstrip("0"), n["g_finite_max_residual"]) for r, n in zip(ok, nc) if n.get("status") == "ok" and not n["g_finite_ok"]])
    print("extra exact >0:", [(r["file"][5:15].lstrip("0"), n["extra_exact"]) for r, n in zip(ok, nc) if n.get("status") == "ok" and n["extra_exact"] > 0])
    print("extra not-symmetry >0:", [(r["file"][5:15].lstrip("0"), n["extra_not_symmetry"]) for r, n in zip(ok, nc) if n.get("status") == "ok" and n["extra_not_symmetry"] > 0])
    print("mismatch models:", [r["file"][5:15].lstrip("0") for r, n in zip(ok, nc) if n.get("status") == "ok" and not n["subspace_match"]])
# trajectory
T = [r["dynamic"]["trajectory_check"] for r in ok]
print("\ntrajectory statuses", dict(Counter(t.get("status") for t in T)))
okT = [(r, t) for r, t in zip(ok, T) if t.get("status") == "ok"]
print("passed", sum(t["passed"] for _, t in okT), "/", len(okT), " fails", [(r["file"][5:15].lstrip("0"), t["max_rel_err"]) for r, t in okT if not t["passed"]])
print("max err among passed", max(t["max_rel_err"] for _, t in okT if t["passed"]))
ctl = [(r, t) for r, t in okT if t["control_ok"] is not None]
print("control ok", sum(t["control_ok"] for _, t in ctl), "/", len(ctl), " control None:", sum(t["control_ok"] is None for _, t in okT),
      " control fails", [(r["file"][5:15].lstrip("0"), t["control_err"]) for r, t in ctl if not t["control_ok"]])
print("integrators", dict(Counter(t["integrator"] for _, t in okT)))
pc = [r["parse_check"] for r in ok]
print("parse statuses", dict(Counter(p["status"] for p in pc)), "max", max(p["max_rel_err"] for p in pc if p["status"] == "ok"))
# same 266?
A = {r["file"] for r in ok if r["dynamic"]["param_dim_after_all_abs_conc"] > 0}
B = {r["file"] for r in ok if r["steady"]["param_dim_after_all_conc_and_flux"] > 0}
print("\ndynamic abs-floor>0 set == steady conc+flux floor>0 set:", A == B, len(A), len(B), len(A & B))
print("models with time-dependent rates:", sum(r["uses_time"] for r in ok), " fixed exponents:", sum(bool(r["fixed_exponent_params"]) for r in ok),
      " with inactive reactions:", sum(r["n_inactive_reactions"] > 0 for r in ok))
print("seconds median/max", st.median(r["seconds"] for r in ok), max(r["seconds"] for r in ok), "total h", sum(r["seconds"] for r in ok)/3600)
