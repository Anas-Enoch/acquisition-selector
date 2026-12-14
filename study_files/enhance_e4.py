"""E-D  Does the frozen floor (alpha >= 0.05) leave a regret plateau?  Saved G1-R aggregates only.
usage: python3 -I enhance_e4.py S2_Table.csv g1r_result.json"""
import csv, sys, json, collections, statistics as st
rows = list(csv.DictReader(open(sys.argv[1], newline=""))); by = collections.defaultdict(dict)
for r in rows: by[r["condition"]][r["arm"]] = (float(r["mean_regret"]), float(r["p_optimal"]), int(r["n_train"]), float(r["relative_top_two_gap"]))
ns = sorted({v["A0"][2] for v in by.values()})
print("n_train  alpha_A0  | conditions where A0 is 'stuck' (p_opt < 0.2 while unregularised A2' > 0.5) | share of A0 total regret from them | A0 / A3 / A2' mean regret x1e3")
for n in ns:
    cs = [v for v in by.values() if v["A0"][2] == n]; stuck = [v for v in cs if v["A0"][1] < 0.2 and v["A2p"][1] > 0.5]
    tot = sum(v["A0"][0] for v in cs); a = max(0.05, 60 / (60 + n))
    print(f"{n:7d}  {a:7.4f}   | {len(stuck):3d} of {len(cs)} | {100*sum(v['A0'][0] for v in stuck)/tot:5.1f}% | {1e3*st.mean(v['A0'][0] for v in cs):.3f} / {1e3*st.mean(v['A3'][0] for v in cs):.3f} / {1e3*st.mean(v['A2p'][0] for v in cs):.3f}")
big = [v for v in by.values() if v["A0"][2] == 3280 and v["A0"][1] < 0.2 and v["A2p"][1] > 0.5]
print("stuck conditions at n = 3280: top-two gaps", sorted({v["A0"][3] for v in big}), "| A0 p_opt range", min(v["A0"][1] for v in big), "-", max(v["A0"][1] for v in big), "| A3 p_opt median", st.median(v["A3"][1] for v in big))
d = json.load(open(sys.argv[2]))["conditions"]
lam = [c["lambda_c_median"] for c in d]; print("\nGCV ridge chosen by A2 (median per condition): min", min(lam), "median", st.median(lam), "max", max(lam), "| conditions with median lambda_c == 0:", sum(x == 0 for x in lam))
