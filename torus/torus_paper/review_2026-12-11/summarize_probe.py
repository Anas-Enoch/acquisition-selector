import json, sys, collections
probe = {json.loads(l)['file']: json.loads(l) for l in open(sys.argv[1])}
cen = {json.loads(l)['file']: json.loads(l) for l in open(sys.argv[2])}
cen = {f: r for f, r in cen.items() if r.get('status') == "ok"}
st = collections.Counter(r['status'] for r in probe.values()); print("probe status:", dict(st), "| census analysed:", len(cen))
bad = [f for f in cen if probe.get(f, {}).get('status') != "ok"]; print("not ok in probe:", [(f, probe.get(f, {}).get('status'), probe.get(f, {}).get('reason')) for f in bad][:10])
ok = {f: r for f, r in probe.items() if r['status'] == "ok" and f in cen}
# 1. sanity: probe's T values (exact) against the recorded census (steady regime)
mism = []
for f, r in ok.items():
    s = cen[f]['steady']; T = r['res']['T']
    got = (T['none'][0], T['none'][1], T['conc'][1], T['conc_flux_all'][1])
    exp = (s['dim_g'], s['param_acting_dim'], s['param_dim_after_all_abs_conc'], s['param_dim_after_all_conc_and_flux'])
    if got != exp: mism.append((f, got, exp))
print(f"\n[sanity] probe T algebra reproduces recorded steady (dim_g, d_pi, floor conc, floor conc+flux) in {len(ok)-len(mism)} of {len(ok)}; mismatches: {mism[:5]}")
n = len(ok)
def cnt(pred, pool=None):
    pool = ok if pool is None else pool
    return sum(1 for f, r in pool.items() if pred(f, r))
pct = lambda k, m=n: f"{k} of {m} ({100*k/m:.1f}%)"
print("\n[II] reactions whose flux is zero at every steady state (blocked: v in ker N forces v_r = 0)")
hasb = {f: r for f, r in ok.items() if r['blocked']}
print("  models with at least one blocked reaction:", pct(len(hasb)))
print("  ... all reactions blocked (N has full column rank):", pct(cnt(lambda f, r: len(r['blocked']) == r['n_reactions'])))
print("  blocked reactions in total:", sum(len(r['blocked']) for r in ok.values()), "of", sum(r['n_reactions'] for r in ok.values()))
print("  models with a blocked reaction whose rate law SymPy proves sign-definite (no steady state with all symbols positive):",
      pct(cnt(lambda f, r: any(s in "+-" for s in r['blocked_sign']))))
print("  ... same, among models without explicit time dependence:", cnt(lambda f, r: any(s in "+-" for s in r['blocked_sign']) and not r['uses_time']), "of", cnt(lambda f, r: not r['uses_time']))
rec_surv = cnt(lambda f, r: r['res']['T']['conc_flux_all'][1] > 0)
cor_surv = cnt(lambda f, r: r['res']['T']['conc_flux_nonblocked'][1] > 0)
print("  Table 2, steady, 'absolute concentrations and every flux' (d_pi > 0): as published", pct(rec_surv), "-> counting only fluxes that can be nonzero:", pct(cor_surv))
chg = cnt(lambda f, r: r['res']['T']['conc_flux_nonblocked'][1] != r['res']['T']['conc_flux_all'][1])
print("  models whose steady floor after concentrations and fluxes changes:", pct(chg))
rec_low = cnt(lambda f, r: r['res']['T']['conc_flux_all'][1] < r['res']['T']['conc'][1])
cor_low = cnt(lambda f, r: r['res']['T']['conc_flux_nonblocked'][1] < r['res']['T']['conc'][1])
print("  Table 2, steady, 'fluxes lower the parameter floor': as published", pct(rec_low), "-> corrected", pct(cor_low))
tot_rec = sum(r['res']['T']['conc'][1] - r['res']['T']['conc_flux_all'][1] for r in ok.values())
tot_cor = sum(r['res']['T']['conc'][1] - r['res']['T']['conc_flux_nonblocked'][1] for r in ok.values())
print(f"  parameter-acting dimensions removed by fluxes, summed over models: as published {tot_rec}, corrected {tot_cor}")
elim_rec = cnt(lambda f, r: r['res']['T']['conc_flux_all'][0] == 0); elim_cor = cnt(lambda f, r: r['res']['T']['conc_flux_nonblocked'][0] == 0)
print("  models where concentrations + fluxes leave no detected symmetry at all: as published", elim_rec, "-> corrected", elim_cor)
# recorded greedy conc+flux panels that contain a blocked flux
pan = 0; panm = []
for f, r in ok.items():
    sel = (cen[f]['steady'].get('param_selection_conc_flux') or {}).get('greedy_set') or []
    b = {f"v({x})" for x in r['blocked']}
    if any(x in b for x in sel): pan += 1; panm.append(f)
print("  recorded steady greedy panels (concentration + flux pool) that include a blocked reaction's flux:", pct(pan), "of", cnt(lambda f, r: 'param_selection_conc_flux' in cen[f]['steady']), "panels")
print("\n[I] steady algebra: reaction-wise (T) versus the sound flux-component extension (F)")
print("  models with more matroid components than graph components or with blocked reactions:", pct(cnt(lambda f, r: r['n_matroid_components'] > r['n_graph_components'] or r['blocked'])))
big = {f: r for f, r in ok.items() if r['res']['F']['none'][0] > r['res']['T']['none'][0]}
print("  dim F > dim T:", pct(len(big)), "| extra dimensions: total", sum(r['res']['F']['none'][0] - r['res']['T']['none'][0] for r in big.values()),
      "median", sorted(r['res']['F']['none'][0] - r['res']['T']['none'][0] for r in big.values())[len(big)//2] if big else None)
print("  parameter-acting dimension larger in F, no measurement:", pct(cnt(lambda f, r: r['res']['F']['none'][1] > r['res']['T']['none'][1])))
print("  parameter-acting residual larger in F after all concentrations:", pct(cnt(lambda f, r: r['res']['F']['conc'][1] > r['res']['T']['conc'][1])))
print("  d_pi > 0 after all concentrations: T", cnt(lambda f, r: r['res']['T']['conc'][1] > 0), " F", cnt(lambda f, r: r['res']['F']['conc'][1] > 0))
print("  d_pi > 0 after all concentrations and all non-blocked fluxes: T(as published, all fluxes)", rec_surv, " T(non-blocked)", cor_surv, " F", cnt(lambda f, r: r['res']['F']['conc_flux_nonblocked'][1] > 0))
print("  inclusion check, dim F >= dim T in every model:", all(r['res']['F'][k][0] >= r['res']['T'][k][0] for r in ok.values() for k in ('none', 'conc', 'conc_flux_nonblocked')))
print("\n[time] models with explicit time dependence:", cnt(lambda f, r: r['uses_time']))
json.dump(dict(blocked_panel_models=panm, dimF_gt_dimT=sorted(big)), open("probe_lists.json", "w"))
