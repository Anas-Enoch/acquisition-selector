"""Protocol 2, A2-A3: R18 (rectangular) and J (joint deletion) for the three perturbation means together with the 15 medians.
python3 -I a18_domains.py <s2csv> <wells> <fits.csv> <curves.csv> <out_dir> <wid,wid,...|all>"""
import sys, importlib.util, io, contextlib, itertools, time, numpy as np, pandas as pd
od, which = sys.argv[5], sys.argv[6]
spec = importlib.util.spec_from_file_location("e", "/home/claude/p3/code/a09_posthoc_expanded.py"); e = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ["/tmp/_a09_scratch/x.csv"]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(e)
s, idx, F15, P3, ALL, W, wd, DEL = e.s, e.idx, e.F15, e.P3, e.ALL, e.W, sys.argv[2], e.DEL
PH = list(P3); wv = np.array([W[k] for k in ALL]); wl = np.maximum(0.0, wv - DEL); wh = wv + DEL; PMIN, PMAX = s.PMIN, s.PMAX
def brk(k, x):                                        # vectorised null bracket
    xs, p = s.NULL[k]; x = np.asarray(x, float); tol = 1e-9 * np.maximum(1.0, np.abs(x))
    i = np.searchsorted(xs, x + tol, side="right") - 1; j = np.searchsorted(xs, x - tol, side="left")
    return np.where(j < len(xs), p[np.minimum(j, len(xs) - 1)], PMIN), np.where(i >= 0, p[np.maximum(i, 0)], PMAX)
def qint(plo, phi):
    a, b = 2 * np.minimum(plo, 1 - plo), 2 * np.minimum(phi, 1 - phi); return np.minimum(a, b), np.where((plo <= 0.5) & (phi >= 0.5), 1.0, np.maximum(a, b))
def box_min(q):                                       # min over the weight box of sum(w)/sum(w/q), rows of q; exact by threshold enumeration
    o = np.argsort(q, axis=1); qs = np.take_along_axis(q, o, 1); best = np.full(q.shape[0], np.inf)
    for c in range(q.shape[1] + 1):                   # the c smallest q get the high weight, the rest the low weight
        w = np.where(np.arange(q.shape[1])[None, :] < c, wh[o], wl[o]); best = np.minimum(best, w.sum(1) / (w / qs).sum(1))
    return best
def box_max(q):
    o = np.argsort(q, axis=1); qs = np.take_along_axis(q, o, 1); best = np.zeros(q.shape[0])
    for c in range(q.shape[1] + 1):
        w = np.where(np.arange(q.shape[1])[None, :] < c, wl[o], wh[o]); best = np.maximum(best, w.sum(1) / (w / qs).sum(1))
    return best
def second(col, med, side):
    tol = 1e-9 * max(1.0, abs(med)); z = np.sort(col[col < med - tol])[::-1] if side < 0 else np.sort(col[col > med + tol])
    return z[1] if len(z) > 1 else (z[0] if len(z) else med)
def run(w):
    st = s.PST[w.plate]; dep = pd.read_csv(f"{wd}/{w.wid}_dep.csv").set_index("Parameter"); bd, bc, bf = s.get(w.wid, s.best[w.wid]); t = st["t"]
    P0 = np.hstack([st["v"][F15].values, st["c"].values]); pos = list(st["v"].index); assert pos == list(st["c"].index); iw = pos.index(w.pos)
    Pw = P0.copy(); Pw[iw, :15] = [bd[k] for k in F15]; Pw[iw, 15:] = np.interp(t, s.GRID, bc); n = Pw.shape[0]; own = Pw[iw]
    sel = [P3[nm](t) for nm in PH]; med0 = np.median(P0, axis=0); medw = np.median(Pw, axis=0)
    if st["ok"]: ref0 = np.zeros(56); anchor = "exact (plate reproduced from the deposit)"
    else:                                              # deposited (implied) reference minus the deposited-well reference: constant offset carried through
        ref0 = np.zeros(56); ref0[:15] = [(dep.Value[k] - dep.Perturbation[k]) for k in F15] - med0[:15]; anchor = "approximate (deposited medians not reproducible; displacement carried over)"
        cdep = st["c"].loc[w.pos].values; off3 = [float((cdep[sl].mean() - dep.Value[nm]) - med0[15:][sl].mean()) for nm, sl in zip(PH, sel)]
    def perts(M):                                      # M: (N, 56) medians on the deposited-well scale -> (N, 18) perturbations
        M = np.atleast_2d(M); x = np.empty((M.shape[0], 18)); x[:, :15] = own[:15] - (M[:, :15] + ref0[:15])
        for j, sl in enumerate(sel): x[:, 15 + j] = (own[15:][sl] - M[:, 15:][:, sl]).mean(1) - (0.0 if st["ok"] else off3[j])
        return x
    def score_points(x):                               # (N, 18) -> q_lo, q_hi (N, 18)
        ql = np.empty_like(x); qh = np.empty_like(x)
        for j, k in enumerate(ALL): plo, phi = brk(k, x[:, j]); ql[:, j], qh[:, j] = qint(plo, phi)
        return ql, qh
    # ---- point (all 18 recomputed on P_w) and R18
    x0 = perts(medw); ql0, qh0 = score_points(x0); pt = (float(wv.sum() / (wv / ql0).sum()), float(wv.sum() / (wv / qh0).sum()))
    mlo = np.array([second(Pw[:, c], medw[c], -1) for c in range(56)]); mhi = np.array([second(Pw[:, c], medw[c], +1) for c in range(56)])
    xhi = perts(mlo)[0]; xlo = perts(mhi)[0]; ql = np.empty(18); qh = np.empty(18)
    for j, k in enumerate(ALL): plo = brk(k, xhi[j])[0]; phi = brk(k, xlo[j])[1]; a, b = qint(plo, phi); ql[j], qh[j] = a, b
    r18 = (float(box_min(ql[None, :])[0]), float(box_max(qh[None, :])[0])); r18_fixw = (float(wv.sum() / (wv / ql).sum()), float(wv.sum() / (wv / qh).sum()))
    # ---- R15+3: rectangular over the 15 medians only, three means at their recomputed point (same plate, for the decomposition)
    qlm = ql.copy(); qhm = qh.copy(); qlm[15:] = ql0[0, 15:]; qhm[15:] = qh0[0, 15:]; r15p = (float(box_min(qlm[None, :])[0]), float(box_max(qhm[None, :])[0]))
    # ---- J: delete up to k wells other than w
    kmax = 4 if n % 2 == 1 else 3; others = np.array([i for i in range(n) if i != iw]); order = np.argsort(Pw, axis=0, kind="stable"); sv = np.take_along_axis(Pw, order, 0)
    rk = np.empty((n, 56), np.int16); 
    for c in range(56): rk[order[:, c], c] = np.arange(n)
    best = dict(lo_fix=np.inf, lo_box=np.inf); nS = 0; n_below_fix = 0; n_below_box = 0; n_hit_fix = 0; nest_viol = 0; cols = np.arange(56)[None, :]
    keep = []
    for sz in range(1, kmax + 1):
        combos = np.array(list(itertools.combinations(others, sz)), dtype=np.int16)
        for a in range(0, len(combos), 150000):
            S = combos[a:a + 150000]; N = len(S); R = rk[S]                                  # (N, sz, 56)
            m = n - sz
            def kth(tk):                                                                    # tk-th smallest remaining (1-based)
                j = np.full((N, 56), tk - 1, np.int32)
                for _ in range(sz): j = (tk - 1) + (R <= j[:, None, :]).sum(1)
                return sv[j, cols]
            M = kth((m + 1) // 2) if m % 2 == 1 else 0.5 * (kth(m // 2) + kth(m // 2 + 1))
            nest_viol += int(((M < mlo - 1e-9) | (M > mhi + 1e-9)).any(1).sum())
            x = perts(M); qlS, qhS = score_points(x); lo_fix = wv.sum() / (wv / qlS).sum(1); hi_fix = wv.sum() / (wv / qhS).sum(1); lo_box = box_min(qlS)
            nS += N; n_below_fix += int((lo_fix < 0.01).sum()); n_below_box += int((lo_box < 0.01).sum()); n_hit_fix += int((hi_fix < 0.01).sum())
            for key, arr in (("lo_fix", lo_fix), ("lo_box", lo_box)):
                i = int(np.argmin(arr))
                if arr[i] < best[key]: best[key] = float(arr[i]); best[key + "_S"] = [pos[u] for u in S[i]]; best[key + "_hi"] = float(hi_fix[i])
            ii = np.argsort(lo_box)[:5]; keep += [(float(lo_box[u]), float(lo_fix[u]), [pos[v] for v in S[u]]) for u in ii]
    keep.sort(key=lambda z: z[0])
    # ---- reproduce the minimising configuration by a separate code path (pandas medians, scalar bracket, protocol-1 hmp)
    def slow(Sset, weights="fixed"):
        v = st["v"][F15].copy(); c = st["c"].copy(); v.loc[w.pos, F15] = [bd[k] for k in F15]; c.loc[w.pos, :] = np.interp(t, s.GRID, bc); v = v.drop(Sset); c = c.drop(Sset); qd = {}
        for k in F15:
            med = v[k].median() + (ref0[F15.index(k)] if not st["ok"] else 0.0); qd[k] = s.q_int(*s.bracket(k, bd[k] - med))
        cm = c.median().values; cw = c.loc[w.pos].values
        for j, (nm, sl) in enumerate(zip(PH, sel)): qd[nm] = s.q_int(*s.bracket(nm, float((cw[sl] - cm[sl]).mean() - (0.0 if st["ok"] else off3[j]))))
        return s.hmp(qd) if weights == "fixed" else (e.wfrac({k: qd[k][0] for k in qd}, "lo"), e.wfrac({k: qd[k][1] for k in qd}, "hi"))
    chk_fix = slow(best["lo_fix_S"]); chk_box = slow(best["lo_box_S"], "box")
    cls = "robust" if r18[0] >= 0.01 else ("borderline" if best["lo_box"] < 0.01 else "unresolved")
    return dict(wid=w.wid, name=w.name, well=f"{w.plate} / {w.pos}", n_plate=n, k=kmax, anchor=anchor, point_lo=pt[0], point_hi=pt[1], R15plus3point_lo=r15p[0], R15plus3point_hi=r15p[1],
                R18_lo=r18[0], R18_hi=r18[1], R18_fixedw_lo=r18_fixw[0], J_subsets=nS, J_nesting_violations=nest_viol, J_fixedw_min_lo=best["lo_fix"], J_fixedw_S=" ".join(best["lo_fix_S"]),
                J_fixedw_hi_at_min=best["lo_fix_hi"], J_fixedw_n_lo_below=n_below_fix, J_fixedw_n_whole_interval_below=n_hit_fix, J_box_min_lo=best["lo_box"], J_box_S=" ".join(best["lo_box_S"]),
                J_box_n_below=n_below_box, check_fixedw_lo=chk_fix[0], check_box_lo=chk_box[0], classification=cls, top5=str(keep[:5]))
wids = list(idx.wid[:21]) if which == "all" else which.split(","); rows = []
for w in idx.itertuples():
    if w.wid not in wids: continue
    t0 = time.time(); r = run(w); rows.append(r)
    print(f"{r['wid']} {r['name']:10s} n={r['n_plate']} k={r['k']} | point {r['point_lo']:.5f} | R15+3pt {r['R15plus3point_lo']:.5f} | R18 {r['R18_lo']:.5f}-{r['R18_hi']:.5f} | J fixed-w min {r['J_fixedw_min_lo']:.5f} (S: {r['J_fixedw_S']}; "
          f"n lo<0.01: {r['J_fixedw_n_lo_below']}, whole interval <0.01: {r['J_fixedw_n_whole_interval_below']}) | J box min {r['J_box_min_lo']:.5f} (S: {r['J_box_S']}; n<0.01: {r['J_box_n_below']} of {r['J_subsets']}) | "
          f"nest viol {r['J_nesting_violations']} | check {r['check_fixedw_lo']:.5f}/{r['check_box_lo']:.5f} | {r['classification']} | {r['anchor'][:11]} | {time.time() - t0:.0f}s", flush=True)
pd.DataFrame(rows).to_csv(f"{od}/domains_{which.replace(',', '_')}.csv", index=False)
