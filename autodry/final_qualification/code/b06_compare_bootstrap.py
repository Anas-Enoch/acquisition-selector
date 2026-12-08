"""Protocol 2, B4 comparison: my bootstrap against the values in PAPER_III_STRENGTHENING_RESULTS_2026-12-06.md (42 wells listed there).
python3 -I b06_... <outB> <b0: 70.77|82.1>"""
import sys, glob, numpy as np, pandas as pd
def wilson(k, n, z=1.959963984540054):
    ph = k / n; c = (ph + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
def bh(p):
    p = np.asarray(p, float); o = np.argsort(p); r = p[o] * len(p) / np.arange(1, len(p) + 1); r = np.minimum.accumulate(r[::-1])[::-1]; q = np.empty(len(p)); q[o] = np.minimum(r, 1); return q
od, tag = sys.argv[1:3]
REC = """KO Mix 7 / E02|RIM20|0.0001|0.001|0.001
KO Mix 3 / B07|DOG2|0.0001|0.001|0.001
KO Mix 6 / F10|ISY1|0.0001|0.002|0.003
KO Mix 7 / G11|APT2|0.0007|0.007|0.038
KO 72 / D06|YDR524W-A|0.0007|0.004|0.042
KO Mix 3 / D11|YLR171W|0.0009|0.003|0.036
KO Mix 3 / D04|YLR152C|0.0014|0.007|0.051
KO Mix 3 / E11|LHS1|0.0016|0.006|0.036
KO Mix 3 / F10|YGR035C|0.0016|0.009|0.060
KO 72 / C08|YDR034W-B|0.0025|0.010|0.048
KO Mix 1 / B10|CNE1|0.0030|0.011|0.070
KO Mix 7 / E07|LSP1|0.0038|0.007|0.076
KO Mix 7 / B05|PRM5|0.0045|0.015|0.075
KO Mix 3 / C09|SET5|0.0048|0.013|0.065
KO Mix 3 / B05|RRF1|0.0048|0.017|0.087
KO Mix 3 / E10|STB6|0.0054|0.016|0.062
KO Mix 3 / G08|PDR5|0.0064|0.013|0.064
KO Mix 7 / F10|HDR1|0.0068|0.012|0.043
KO Mix 7 / D07|SNT1|0.0083|0.021|0.084
KO Mix 7 / G08|THI74|0.0094|0.013|0.080
KO Mix 3 / G11|NFI1|0.0110|0.027|0.094
KO Mix 3 / G09|SLP1|0.0115|0.022|0.071
KO Mix 7 / D10|ARE1|0.0123|0.025|0.058
KO Mix 6 / F06|HUL4|0.0157|0.034|0.116
KO Mix 7 / E10|YPL034W|0.0261|0.033|0.148
KO Mix 3 / D06|SHH4|0.0292|0.050|0.170
KO Mix 7 / B10|AYR1|0.0346|0.061|0.152
KO 3 / H10|EIS1|0.0366|0.016|0.016
KO 3 / C12|YML048W-A|0.0398|0.045|0.085
KO 17 / B10|SWI6|0.0433|0.042|0.060
KO 72 / E08|YGL007C-A|0.0443|0.081|0.188
KO Mix 6 / G08|IDP3|0.0648|0.112|0.222
KO 16 / F06|RVS161|0.0664|0.082|0.110
KO 3 / C10|AIM32|0.0685|0.059|0.086
KO 3 / C08|SUR7|0.0751|0.059|0.076
KO Mix 3 / F08|TIM21|0.0767|0.122|0.253
KO 3 / E11|ERG6|0.0800|0.035|0.047
KO 24 / D11|ADH4|0.1013|0.170|0.285
KO 3 / H09|YMR031W-A|0.1233|0.084|0.097
KO Mix 6 / C05|TDA5|0.1340|0.183|0.238
KO 3 / G12|UBC7|0.1608|0.139|0.172
KO Mix 1 / G01|YNL276C|0.1732|0.179|0.273"""
rec = pd.DataFrame([r.split("|") for r in REC.split("\n")], columns=["well", "rname", "rec_asym", "rec_7077", "rec_821"]).astype({"rec_asym": float, "rec_7077": float, "rec_821": float})
B = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{od}/bootstrap_{tag}_shard*.csv"))]); B["well"] = B.plate + " / " + B.pos; print("wells with a bootstrap result:", len(B), "of 52")
lo, hi = wilson(B.k_ge.values + 1, 1000); B["ci_lo"], B["ci_hi"] = lo, hi; B["q_bh"] = bh(B.p_boot.values)
B["cls"] = np.where(B.ci_hi < 0.05, "clear rejection", np.where(B.ci_lo > 0.05, "clear non-rejection", "within MC error of 0.05"))
S = pd.read_csv(f"{od}/constrained_scores.csv", dtype={"tag": str}); S = S[S.tag == tag]; B = B.merge(S[["plate", "pos", "p3_lo", "p3_hi", "p3_call", "primary_lo", "primary_call"]], on=["plate", "pos"])
col = "rec_7077" if tag == "70.77" else "rec_821"; M = B.merge(rec, on="well", how="left"); M["rec"] = M[col]
m = M.dropna(subset=["rec"]).copy(); pbar = (m.p_boot + m.rec) / 2; m["tol"] = 3 * np.sqrt(2 * pbar * (1 - pbar) / 999); m["agree"] = (m.p_boot - m.rec).abs() <= m.tol + 5e-4   # recorded values are rounded to 3 decimals
print(f"b0 = {tag}. mine: p<0.05 {int((B.p_boot < 0.05).sum())}; p<0.01 {int((B.p_boot < 0.01).sum())}; at the floor 0.001 {int((B.p_boot <= 0.001).sum())}; BH q<0.05 {int((B.q_bh < 0.05).sum())}; "
      f"classes {B.cls.value_counts().to_dict()}; median boot/asym {np.median(B.p_boot / B.p_asym):.2f}; median simulated 95th percentile {B.sim_q95.median():.2f}; non-rejected {int((B.p_boot >= 0.05).sum())}")
print(f"   procedure statistic vs deep-search statistic: max abs difference {(B.stat_proc - B.stat_deep).abs().max():.2e}")
print(f"   per-well agreement with the record (frozen rule), {len(m)} wells listed there: {int(m.agree.sum())} agree; asymptotic p agrees to 4 decimals in {int(((m.p_asym.round(4) - m.rec_asym).abs() <= 1.01e-4).sum())}")
print("   disagreements:", m[~m.agree][["well", "name", "p_boot", "rec", "tol"]].round(4).values.tolist())
z = (m.p_boot - m.rec) / np.sqrt(2 * pbar * (1 - pbar) / 999); print(f"   standardised differences: mean {z.mean():+.2f}, sd {z.std():.2f}, max |z| {z.abs().max():.2f}; sign test: mine larger in {int((m.p_boot > m.rec).sum())}, smaller in {int((m.p_boot < m.rec).sum())}")
side = m[(m.p_boot < 0.05) != (m.rec < 0.05)]; print("   wells on a different side of 0.05 than recorded:", side[["well", "name", "p_boot", "ci_lo", "ci_hi", "rec", "cls"]].round(3).values.tolist())
nr = B[B.p_boot >= 0.05]; print(f"   my non-rejected set: {len(nr)} wells; constrained rescoring, Paper III rule: {nr.p3_call.value_counts().to_dict()} (smallest lower end {nr.p3_lo.min():.4f}); primary rule: {nr.primary_call.value_counts().to_dict()}")
if tag == "70.77":
    names = set(nr.name); print("   contains SHH4, AYR1, YGL007C-A:", [x in names for x in ("SHH4", "AYR1", "YGL007C-A")], "| excludes ERG6:", "ERG6" not in names)
    recnr = set(rec[rec.rec_7077 >= 0.05].well) | (set(B.well) - set(rec.well)); mine = set(nr.well); print("   recorded non-rejected set (listed wells with p >= 0.05 plus the ten unlisted):", len(recnr), "| in mine not recorded:", sorted(mine - recnr), "| recorded not in mine:", sorted(recnr - mine))
    print(B[B.name.isin(["SHH4", "AYR1", "YGL007C-A", "ERG6", "YML048W-A", "SWI6", "AIM32", "SUR7"])][["well", "name", "p_asym", "k_ge", "p_boot", "ci_lo", "ci_hi", "cls"]].round(4).to_string(index=False))
M.to_csv(f"{od}/bootstrap_{tag}_all.csv", index=False)
