"""Protocol 2, B5: fixed-input rescoring of the constrained fits of the 52 cohort wells (both thresholds).
python3 -I b05_... <s2csv> <wells> <fits.csv> <curves.csv> <wellsB> <outB>"""
import sys, importlib.util, io, contextlib, numpy as np, pandas as pd
wdB, od = sys.argv[5], sys.argv[6]
spec = importlib.util.spec_from_file_location("s", "/home/claude/p3/code/a06_score.py"); s = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(s)
F15 = s.F15; idx = pd.read_csv(f"{wdB}/index.csv"); D = pd.read_csv(f"{od}/constrained_desc.csv", dtype={"tag": str}); C = pd.read_csv(f"{od}/constrained_curves.csv", dtype={"tag": str})
s.wd = wdB                                             # score() reads the deposited rows of the scored well from here
for pl in idx.plate.unique():
    if pl not in s.PST: s.PST[pl] = s.plate_state(pl)
cls = lambda lo, hi: "non-hit" if lo >= 0.01 else ("hit" if hi < 0.01 else "borderline"); rows = []
for w in idx.itertuples():
    dep = pd.read_csv(f"{wdB}/{w.wid}_dep.csv").set_index("Parameter")
    for tag in ("70.77", "82.1"):
        d = D[(D.wid == w.wid) & (D.tag == tag)].iloc[0]; c = C[(C.wid == w.wid) & (C.tag == tag)].sort_values("Time").fit.values; desc = {k: d[k] for k in F15}
        p3 = s.score(w, desc, c, medians="deposited", three="deposited_p"); pr = s.score(w, desc, c)
        rows.append(dict(wid=w.wid, plate=w.plate, pos=w.pos, name=w.name, tag=tag, hmp_dep=w.hmp_dep, p3_lo=p3["hmp_lo"], p3_hi=p3["hmp_hi"], p3_call=cls(p3["hmp_lo"], p3["hmp_hi"]),
                         primary_lo=pr["hmp_lo"], primary_hi=pr["hmp_hi"], primary_call=cls(pr["hmp_lo"], pr["hmp_hi"]), plate_medians=pr["medians"]))
R = pd.DataFrame(rows); R.to_csv(f"{od}/constrained_scores.csv", index=False)
for tag in ("70.77", "82.1"):
    x = R[R.tag == tag]; print(f"b0 = {tag}: all 52 constrained fits, Paper III rule: {x.p3_call.value_counts().to_dict()} | primary rule: {x.primary_call.value_counts().to_dict()} | plates with reproducible medians: {int((x.plate_medians == 'recomputed').sum())}")
