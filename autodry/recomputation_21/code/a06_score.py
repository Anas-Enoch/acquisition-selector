"""S3 scoring and checks C1-C4 of the frozen protocol. My own code; shares nothing with Paper III.
python3 -I a06_score.py <s2csv> <wells_dir> <fits.csv> <curves.csv> <out_dir>"""
import sys, re, numpy as np, pandas as pd
d, wd, fitsp, curvesp, od = sys.argv[1:6]; norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
F15 = ["slope1Param", "slope2Param", "slope1", "slope2", "A_start", "A_max", "A_final", "T50_1", "T50_2", "T_lag_1", "T_lag_2", "T_final_1", "T_final_2", "Dynamic_range_1", "Dynamic_range_2"]
P3 = {"Perturbation_starvation": lambda t: t < 12, "Perturbation_replenishment": lambda t: t >= 12, "Perturbation_overall": lambda t: t > -1}
ALL = F15 + list(P3); GRID = np.arange(0, 20.25, 0.5)
ps = pd.read_csv(f"{d}/Parameter_statistics.csv"); ps["plate"] = ps.Plate.map(norm)
pc = pd.read_csv(f"{d}/Parameter_controls.csv"); pc["plate"] = pc.Plate.map(norm)
vals = pd.concat([ps[["plate", "Position", "Parameter", "Value", "Perturbation"]], pc[["plate", "Position", "Parameter", "Value", "Perturbation"]]]).drop_duplicates(["plate", "Position", "Parameter"])
cf = pd.read_csv(f"{d}/Autophagy_curvefits.csv"); cf["plate"] = cf.Plate.map(norm)
W = ps.groupby("Parameter").w.first().to_dict()
# ---- the null, as deposited: p is a non-increasing step function of the perturbation, known at the deposited points
NULL = {}
for par, x in ps.dropna(subset=["Perturbation", "p_value"]).groupby("Parameter"):
    x = x.sort_values("Perturbation"); NULL[par] = (x.Perturbation.values, x.p_value.values)
PMIN, PMAX = 1 / 10002, 10001 / 10002
def bracket(par, x):
    xs, p = NULL[par]; tol = 1e-9 * max(1.0, abs(x))
    i = np.searchsorted(xs, x + tol, side="right") - 1      # last deposited point <= x  -> upper bound on p
    j = np.searchsorted(xs, x - tol, side="left")           # first deposited point >= x -> lower bound on p
    return (p[j] if j < len(xs) else PMIN), (p[i] if i >= 0 else PMAX)
def q_int(plo, phi):
    q = lambda p: 2 * min(p, 1 - p); lo = min(q(plo), q(phi)); hi = 1.0 if plo <= 0.5 <= phi else max(q(plo), q(phi)); return lo, hi
def hmp(qd):                                                 # qd: {par: (qlo, qhi)}
    sw = sum(W[p] for p in qd); return sw / sum(W[p] / qd[p][0] for p in qd), sw / sum(W[p] / qd[p][1] for p in qd)
idx = pd.read_csv(f"{wd}/index.csv"); fits = pd.read_csv(fitsp); curves = pd.read_csv(curvesp)
named = {(r.plate, r.pos): r.wid for r in idx.itertuples()}
def plate_state(pl):
    v = vals[(vals.plate == pl) & vals.Parameter.isin(F15)].pivot(index="Position", columns="Parameter", values="Value")
    pe = vals[(vals.plate == pl) & vals.Parameter.isin(F15)].pivot(index="Position", columns="Parameter", values="Perturbation")
    c = cf[cf.plate == pl].pivot(index="Position", columns="Time", values="P1_30_fit")
    dep_med = (v - pe).median(); ok15 = bool(((v.median() - dep_med).abs() < 1e-9).all())
    p3 = vals[(vals.plate == pl) & vals.Parameter.isin(list(P3))].pivot(index="Position", columns="Parameter", values="Value")
    medc = c.median(); t = c.columns.values.astype(float); err = 0.0
    for nm, sel in P3.items():
        mine = (c.loc[:, sel(t)] - medc[sel(t)]).mean(axis=1); err = max(err, (mine - p3[nm]).abs().max())
    return dict(v=v, c=c, dep_med=dep_med, ok=ok15 and err < 1e-8, err3=err, t=t)
PST = {pl: plate_state(pl) for pl in idx.plate.unique()}
def score(w, desc, curve, medians="rule", three="recomputed", others=None):
    """desc: 15 values; curve: 41 values. medians: 'rule' (recomputed if the plate is reproducible, else deposited) or 'deposited'.
    three: 'recomputed' or 'deposited_p'. others: {position: (desc, curve)} for other named wells changed at the same time."""
    st = PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); out = {}; qd = {}
    recompute = medians == "rule" and st["ok"]
    v = st["v"].copy(); c = st["c"].copy()
    if recompute:
        v.loc[w.pos, F15] = [desc[k] for k in F15]; c.loc[w.pos, :] = np.interp(st["t"], GRID, curve)
        for pos, (d2, c2) in (others or {}).items(): v.loc[pos, F15] = [d2[k] for k in F15]; c.loc[pos, :] = np.interp(st["t"], GRID, c2)
    for k in F15:
        med = v[k].median() if recompute else dep.Value[k] - dep.Perturbation[k]
        out[k] = (desc[k], desc[k] - med)
    t = st["t"]; cw = np.interp(t, GRID, curve); cdep = st["c"].loc[w.pos].values
    for nm, sel in P3.items():
        if recompute: x = float((cw[sel(t)] - c.median().values[sel(t)]).mean())
        else: x = float(cw[sel(t)].mean() - (cdep[sel(t)].mean() - dep.Value[nm]))     # implied mean of the deposited plate-median curve
        out[nm] = (x, x)
    for k in ALL:
        if k in P3 and three == "deposited_p": qd[k] = (dep.p_value_2t[k], dep.p_value_2t[k]); continue
        plo, phi = bracket(k, out[k][1]); qd[k] = q_int(plo, phi)
    lo, hi = hmp(qd)
    return dict(hmp_lo=lo, hmp_hi=hi, values={k: out[k][0] for k in ALL}, perts={k: out[k][1] for k in ALL}, q=qd, medians="recomputed" if recompute else "deposited (held)")
def get(wid, tag):
    f = fits[(fits.wid == wid) & (fits.tag == tag)].iloc[0]; c = curves[(curves.wid == wid) & (curves.tag == tag)].sort_values("Time").fit.values
    return {k: f[k] for k in F15}, c, f
LBv = np.array([0, .3, .01, -.52, .01, .04]); UBv = np.array([1, 1.5, 180, 1.15, 180, .63]); PNn = [c for c in fits.columns if c.endswith("_N")]
rows = []; drows = []; crows = []; best = {}
for w in idx.itertuples():
    g = fits[(fits.wid == w.wid) & ~fits.tag.str.startswith("posthoc") & (fits.tag != "deposited_recovered")].copy()
    g["adm"] = [bool(np.all(r[PNn].values.astype(float) >= LBv - 1e-9) and np.all(r[PNn].values.astype(float) <= UBv + 1e-9)) for _, r in g.iterrows()]
    best[w.wid] = g[g.adm].sort_values("ll", ascending=False).iloc[0].tag
for w in idx.itertuples():
    dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter")
    dd, dc, df_ = get(w.wid, "deposited_recovered"); bd, bc, bf = get(w.wid, best[w.wid])
    sd = score(w, dd, dc); sb = score(w, bd, bc); sb2 = score(w, bd, bc, three="deposited_p"); sb3 = score(w, bd, bc, medians="deposited", three="deposited_p")
    sd2 = score(w, dd, dc, three="deposited_p")
    others = {r.pos: get(r.wid, best[r.wid])[:2] for r in idx.itertuples() if r.plate == w.plate and r.wid != w.wid}
    sb4 = score(w, bd, bc, others=others) if others else sb
    # ---- checks
    c1 = abs(df_.ll - w.ll_recorded) <= 0.01
    c2 = (bf.ll - w.ll_recorded > 0.01) and bool(np.all(bf[PNn].values.astype(float) >= LBv - 1e-9) and np.all(bf[PNn].values.astype(float) <= UBv + 1e-9))
    e15 = {k: (abs(sd["values"][k] - dep.Value[k]), abs(sd["values"][k] - dep.Value[k]) / max(abs(dep.Value[k]), 1e-300)) for k in F15}
    ok15 = all(a <= 1e-3 or r <= 1e-3 for a, r in e15.values()); e3 = {k: abs(sd["values"][k] - dep.Value[k]) for k in P3}; ok3 = all(v <= 0.02 for v in e3.values())
    hd = w.hmp_dep; okh = (0.95 * hd <= sd["hmp_lo"]) and (sd["hmp_hi"] <= 1.05 * hd) and sd["hmp_hi"] < 0.01
    okh2 = (0.95 * hd <= sd2["hmp_lo"]) and (sd2["hmp_hi"] <= 1.05 * hd) and sd2["hmp_hi"] < 0.01
    c3 = ok15 and ok3 and okh
    call = lambda s: "LOSS" if s["hmp_lo"] >= 0.01 else ("STILL HIT" if s["hmp_hi"] < 0.01 else "UNRESOLVED")
    if c3: basis, used = "primary (18 recomputed)", sb
    elif ok15 and (not ok3 or not okh) and okh2: basis, used = "secondary (three perturbation means at deposited p)", sb2
    else: basis, used = "none (C3 failed)", sb
    hit = hd < 0.01
    verdict = ("CONFIRMED" if (c1 and c2 and basis.startswith("primary") and call(used) == "LOSS") else
               "CONFIRMED UNDER SECONDARY RULE" if (c1 and c2 and basis.startswith("secondary") and call(used) == "LOSS") else "NOT CONFIRMED") if hit else "(non-hit: descriptive)"
    rows.append(dict(wid=w.wid, well=f"{w.plate} / {w.pos}", name=w.name, n_obs=w.n, ll_recorded=w.ll_recorded, ll_recovered=df_.ll, curve_recovery=df_.note, ll_improved=bf.ll, d_ll=bf.ll - w.ll_recorded,
                     improved_from=best[w.wid], hmp_deposited=hd, hmp_dep_recomputed_lo=sd["hmp_lo"], hmp_dep_recomputed_hi=sd["hmp_hi"], plate_medians=sb["medians"],
                     max_err15_rel=max(min(a, r) for a, r in e15.values()), max_err3_abs=max(e3.values()),
                     primary_lo=sb["hmp_lo"], primary_hi=sb["hmp_hi"], secondary_lo=sb2["hmp_lo"], secondary_hi=sb2["hmp_hi"], table2like_lo=sb3["hmp_lo"], table2like_hi=sb3["hmp_hi"],
                     joint_lo=sb4["hmp_lo"], joint_hi=sb4["hmp_hi"], C1=c1, C2=c2, C3_desc15=ok15, C3_three=ok3, C3_hmp=okh, C3=c3, scoring_basis=basis, C4=call(used), verdict=verdict,
                     call_primary=call(sb), call_secondary=call(sb2), call_table2like=call(sb3), call_joint=call(sb4)))
    for k in ALL:
        drows.append(dict(wid=w.wid, name=w.name, Parameter=k, w=W[k], dep_value=dep.Value[k], rec_value=sd["values"][k], dep_pert=dep.Perturbation[k], rec_pert=sd["perts"][k], dep_q=dep.p_value_2t[k],
                          rec_q_lo=sd["q"][k][0], rec_q_hi=sd["q"][k][1], imp_value=sb["values"][k], imp_pert=sb["perts"][k], imp_q_lo=sb["q"][k][0], imp_q_hi=sb["q"][k][1],
                          dep_share=(W[k] / dep.p_value_2t[k]) if W[k] > 0 else 0.0, imp_share_lo=(W[k] / sb["q"][k][1]) if W[k] > 0 else 0.0))
    # ---- every protocol candidate, scored (descriptive)
    g = fits[(fits.wid == w.wid) & (fits.tag != "deposited_recovered")]
    for r in g.itertuples():
        d_, c_, f_ = get(w.wid, r.tag); adm = bool(np.all(f_[PNn].values.astype(float) >= LBv - 1e-9) and np.all(f_[PNn].values.astype(float) <= UBv + 1e-9)); s = score(w, d_, c_)
        crows.append(dict(wid=w.wid, name=w.name, tag=r.tag, ll=r.ll, d_ll=r.ll - w.ll_recorded, admissible=adm, hmp_lo=s["hmp_lo"], hmp_hi=s["hmp_hi"], call=call(s)))
R = pd.DataFrame(rows); D = pd.DataFrame(drows); C = pd.DataFrame(crows)
R.to_csv(f"{od}/evidence_table.csv", index=False); D.to_csv(f"{od}/descriptor_detail.csv", index=False); C.to_csv(f"{od}/all_candidates_scored.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.float_format", lambda x: f"{x:.5g}")
print("plates: medians reproducible from the deposit ->", {pl: (s["ok"], f"{s['err3']:.1e}") for pl, s in PST.items()})
print(R[["wid", "name", "ll_recorded", "ll_recovered", "ll_improved", "d_ll", "improved_from", "plate_medians"]].to_string(index=False))
print(R[["wid", "name", "hmp_deposited", "hmp_dep_recomputed_lo", "hmp_dep_recomputed_hi", "max_err15_rel", "max_err3_abs", "C1", "C2", "C3_desc15", "C3_three", "C3_hmp"]].to_string(index=False))
print(R[["wid", "name", "primary_lo", "primary_hi", "secondary_lo", "secondary_hi", "table2like_lo", "table2like_hi", "joint_lo", "joint_hi", "scoring_basis", "C4", "verdict"]].to_string(index=False))
print("\nverdicts:", R.verdict.value_counts().to_dict())
