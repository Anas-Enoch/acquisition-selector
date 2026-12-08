"""Summary of the domain results and a decomposition for VPS21. python3 -I a19_... <s2csv> <wells> <fits.csv> <curves.csv> <out_dir>"""
import sys, importlib.util, io, contextlib, numpy as np, pandas as pd
od = sys.argv[5]
spec = importlib.util.spec_from_file_location("e", "/home/claude/p3/code/a09_posthoc_expanded.py"); e = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch/x.csv"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(e)
s = e.s; D = pd.read_csv(f"{od}/domains_all.csv"); T = pd.read_csv(f"{od}/posthoc_tie_conventions.csv")[["name", "ties_excluded_lo", "ties_excluded_hi"]]
D = D.merge(T, on="name"); D["U15_class"] = np.where(D.ties_excluded_lo >= 0.01, "robust", "borderline")
print("classification under the frozen rule:", D.classification.value_counts().to_dict(), "| borderline:", list(D[D.classification == "borderline"].name), "| under U15:", D.U15_class.value_counts().to_dict())
print("J (weights box) lower end relative to R18 lower end: max excess", f"{(D.J_box_min_lo / D.R18_lo - 1).max():.2%}", "| nesting violations", int(D.J_nesting_violations.sum()), "| deletion sets evaluated", int(D.J_subsets.sum()))
print("separate-code-path check of the minimising set: max relative difference", f"{max((D.check_fixedw_lo / D.J_fixedw_min_lo - 1).abs().max(), (D.check_box_lo / D.J_box_min_lo - 1).abs().max()):.1e}")
pd.set_option("display.width", 250)
print(D.sort_values("R18_lo")[["name", "well", "n_plate", "k", "point_lo", "ties_excluded_lo", "R15plus3point_lo", "R18_lo", "R18_hi", "J_fixedw_min_lo", "J_box_min_lo", "J_box_n_below", "J_subsets", "classification", "anchor"]].assign(anchor=lambda x: x.anchor.str[:6]).round(5).to_string(index=False))
# VPS21: point with the weights box only (no reference variation)
w = [r for r in s.idx.itertuples() if r.name == "VPS21"][0]; bd, bc, bf = s.get(w.wid, s.best[w.wid]); sc = s.score(w, bd, bc)
print("\nVPS21 decomposition (lower end):"); print("  all 18 recomputed, deposited weights, no reference variation:", round(sc["hmp_lo"], 5))
print("  + weights box only:", round(e.wfrac({k: sc["q"][k][0] for k in sc["q"]}, "lo"), 5))
v = D[D.name == "VPS21"].iloc[0]; print("  + joint deletion only (deposited weights):", round(v.J_fixedw_min_lo, 5)); print("  + joint deletion and weights box:", round(v.J_box_min_lo, 5), "| rectangular R18:", round(v.R18_lo, 5), "| R18 at deposited weights:", round(v.R18_fixedw_lo, 5))
print("  deletion sets below 0.01:", int(v.J_box_n_below), "of", int(v.J_subsets), f"= {v.J_box_n_below / v.J_subsets:.4%}", "| five worst:", v.top5[:400])
D.to_csv(f"{od}/domains_summary.csv", index=False)
