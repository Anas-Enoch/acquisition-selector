#!/usr/bin/env python3
"""TORUS-BM3 Part A on the reduced pool: post hoc recomputation.
Protocol: BM3_PARTA_REDUCED_POSTHOC_SPEC.md (SHA-256 766cb490a04758f7ed2db514b3642e6b2e19a39f07ec03f1884cc44b2f9f7cf5).

  run:     bm3_partA_reduced.py run --repo REPO --records V45.jsonl --out OUT.jsonl [--only F1,F2] [--jobs 2] [--tmp DIR]
  test:    bm3_partA_reduced.py test --repo REPO --out OUT.jsonl --json TEST.json
  summary: bm3_partA_reduced.py summary --repo REPO --records V45.jsonl --out OUT.jsonl --json S.json --txt S.txt

REPO holds the frozen BM3 modules at their repository paths (lie/bm3/bm3.py and bm3_A.jsonl, biomodels_torus.py v4.4,
torus_paper/review_2026-11-30/exact_census.py, torus_paper/review_2026-12-01/ode_scaling.py and its results) and the
SBML files in biomodels_cache_ebi_full/. The frozen bm3.py is imported, never modified; only the steady
concentration-plus-flux branch of bm3.run_model is re-implemented, with the reduced panel and the reduced pool.
"""
import argparse, hashlib, importlib.util, json, multiprocessing as mp, os, sys, time
from collections import Counter

SPEC_SHA256 = "766cb490a04758f7ed2db514b3642e6b2e19a39f07ec03f1884cc44b2f9f7cf5"
FROZEN = {
    "lie/bm3/bm3.py": "76129efb668292ba1acc49154c28cce178fcbdd18343b977d8fe2ca133ee7c46",
    "lie/bm3/bm3_A.jsonl": "14f01c865b7e262124223f54f6e81af5fee02ead714671ce897c22226b43ddea",
    "biomodels_torus.py": "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170",
    "torus_paper/review_2026-11-30/exact_census.py": "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470",
    "torus_paper/review_2026-12-01/ode_scaling.py": "94003284d48bbd424ceca37b6375b02c5513293498e8c23413814d179b88709d",
    "torus_paper/review_2026-12-01/ode_scaling_results.jsonl": "32af2c28136c3b4a37ab7557c058cdd8c88c80466a6c42a7f3accceb8406b604",
}
RECORDS_SHA256 = "502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be"
KEY = "steady|param_selection_conc_flux"
RED, FORM = "param_selection_conc_flux_excl_blocked", "param_selection_conc_flux"
MODE = "steady"
TIMEOUT, MEM = 900, 3 * 2 ** 30
TEST_FILES = ("BIOMD0000000003.xml", "BIOMD0000000004.xml", "BIOMD0000000005.xml")
SHARED = ("panel", "size", "d_pi", "d_pi_panel", "floor", "A1_pass", "moved_by_residual", "A2", "ode_dim_residual",
          "ode_d_pi_panel", "A2_equal", "ode_moved_params", "item3_equal")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check_frozen(repo):
    bad = {rel: sha(os.path.join(repo, rel)) for rel, h in FROZEN.items() if sha(os.path.join(repo, rel)) != h}
    if bad:
        sys.exit(f"frozen file changed: {bad}")


def load_bm3(repo):
    spec = importlib.util.spec_from_file_location("bm3_frozen", os.path.join(repo, "lie/bm3/bm3.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def jl(path):
    return [json.loads(l) for l in open(path)]


# ------------------------------------------------------------------ one model (steady, reduced pool)
def run_model(repo, fname, tmpdir, rec, item3):
    B3 = load_bm3(repo)
    O, E, X = B3.mods(repo)
    path = os.path.join(repo, O.CACHE, fname)
    if sha(path) != rec["sha256"]:
        return dict(file=fname, status="input mismatch", reason="SBML SHA-256 differs from the record")
    t0 = time.time()
    md = O.load_declared(E, X, path, tmpdir)
    dyn_ids = list(md['dyn'])
    rxn_ids = [r['id'] for r in md['rxns']]
    blocked = set(rec['blocked_reactions'])
    U = O.unknown_symbols(md)
    i3 = item3.get(fname, {})
    rational = i3.get('status') == "ok"
    tier1 = rational and i3.get('tier1') == "done"
    ode_rows, cs = None, None
    if tier1:
        _, F, _ = O.build_ode(E, md, path)
        hom, dyn, why = O.constraints(U, F, E.TIME)
        ode_rows = list(hom)                                          # steady: homogeneity rows only, as bm3.run_model
        cs = B3.comp_subs_of(O, md, path)[0]
    S = X.exact_system(E, md, MODE)
    K, d = B3.basis_K(X, S)
    prow = S['prow']
    allL = S['Lc'] + [S['Lf'][i] for i, rid in enumerate(rxn_ids) if rid not in blocked]   # change 2: reduced pool
    pd_floor, _ = B3.residual(X, K, d, allL, prow)
    pd0, _ = B3.residual(X, K, d, [], prow)
    out = dict(file=fname, status="ok", n_blocked=len(blocked), blocked_not_active=sorted(blocked - set(rxn_ids)),
               d_pi=pd0, floor=pd_floor,
               engine_floor_reduced=rec['steady']['param_dim_after_all_conc_and_flux_excl_blocked'])   # change 3
    sel = rec['steady'].get(RED)
    formal = rec['steady'].get(FORM)
    if not sel:
        out.update(panel=None, seconds=round(time.time() - t0, 2))
        return out
    names = sel['greedy_set']                                          # change 1: reduced panel
    L = []
    for nm in names:
        if nm.startswith("["):
            L.append(S['Lc'][dyn_ids.index(nm[1:-1])])
        else:
            L.append(S['Lf'][rxn_ids.index(nm[2:-1])])
    pd_panel, B_panel = B3.residual(X, K, d, L, prow)
    r = dict(panel=names, size=len(names), d_pi_panel=pd_panel, A1_pass=(pd_panel == pd_floor),
             moved_by_residual=[S['names'][k] for k in B3.moved(B_panel, prow)],
             panel_blocked_fluxes=[nm for nm in names if not nm.startswith("[") and nm[2:-1] in blocked],  # change 4
             equal_to_formal_panel=bool(formal) and set(names) == set(formal['greedy_set']))
    # A2, as bm3.run_model for the steady regime
    if not rational:
        r['A2'] = "non-rational (outside A2)"
    elif not tier1:
        r['A2'] = ("covered by item-3 certificate" if i3[MODE].get('certified_equal') else
                   f"unresolved ({i3.get('tier1')})")
    else:
        n = len(U)
        rows = list(ode_rows)
        ok = True
        for nm in names:
            if nm.startswith("["):
                e = [0] * n; e[U.index(md['sym'][nm[1:-1]])] = 1; rows.append(e)
            else:
                rr = next(x for x in md['rxns'] if x['id'] == nm[2:-1])
                fr = B3.flux_rows(O, E, U, rr['expr'].xreplace(cs))
                if fr is None:
                    ok = False; break
                rows += fr
        if not ok:
            r['A2'] = "panel flux not rational"
        else:
            BF, dimF = O.kernel(rows, n)
            BFr = O.rows_of(BF)
            pr_u = [U.index(s) for s in U if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]
            pdF = O.rank_of([[v[k] for k in pr_u] for v in BFr]) if (BFr and pr_u) else 0
            r.update(A2="computed", ode_dim_residual=dimF, ode_d_pi_panel=pdF, A2_equal=(pdF == pd_panel),
                     ode_moved_params=sorted({md['names'][U[k]] for v in BFr for k in pr_u if v[k]}),
                     item3_equal=bool(i3[MODE].get('equal')))
    out.update(r, seconds=round(time.time() - t0, 2))
    return out


def _child(repo, f, tmpdir, rec, item3, q):
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    try:
        r = run_model(repo, f, tmpdir, rec, item3)
    except MemoryError:
        r = dict(file=f, status="error", reason="memory limit (3 GiB)")
    except Exception as e:
        r = dict(file=f, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    q.put(json.dumps(r, default=str))


def cohort(records):
    ok = [r for r in records if r["status"] == "ok"]
    return [r for r in ok if r["steady"].get(RED) or r["steady"].get(FORM)]


def run(a):
    check_frozen(a.repo)
    if sha(a.records) != RECORDS_SHA256:
        sys.exit("records file differs from the protocol")
    recs = {r["file"]: r for r in cohort(jl(a.records))}
    item3 = {r["file"]: r for r in jl(os.path.join(a.repo, "torus_paper/review_2026-12-01/ode_scaling_results.jsonl"))}
    files = list(recs)
    if a.only:
        files = [f for f in files if f in a.only.split(",")]
    done = {json.loads(l)['file'] for l in open(a.out)} if os.path.exists(a.out) else set()
    todo = [f for f in files if f not in done]
    os.makedirs(a.tmp, exist_ok=True)
    ctx = mp.get_context("fork"); active = []
    with open(a.out, "a") as fo:
        while todo or active:
            while todo and len(active) < a.jobs:
                f = todo.pop(0); q = ctx.Queue()
                p = ctx.Process(target=_child, args=(a.repo, f, a.tmp, recs[f], item3, q)); p.start()
                active.append((p, q, f, time.time()))
            still = []
            for p, q, f, t0 in active:
                line = None
                try:
                    line = q.get(timeout=0.05)
                except Exception:
                    if not p.is_alive():
                        try:
                            line = q.get(timeout=2)
                        except Exception:
                            line = json.dumps(dict(file=f, status="error", reason=f"process exit {p.exitcode}"))
                    elif time.time() - t0 > TIMEOUT:
                        p.kill(); line = json.dumps(dict(file=f, status="timeout"))
                if line is None:
                    still.append((p, q, f, t0)); continue
                p.join(2)
                if p.is_alive():
                    p.kill()
                fo.write(line + "\n"); fo.flush()
                print(f, json.loads(line)['status'], flush=True)
            active = still
            time.sleep(0.05)


# ------------------------------------------------------------------ test before the freeze
def test(a):
    check_frozen(a.repo)
    frozen = {r["file"]: r for r in jl(os.path.join(a.repo, "lie/bm3/bm3_A.jsonl"))}
    new = {r["file"]: r for r in jl(a.out)}
    res, allok = {}, True
    for f in TEST_FILES:
        n, o = new.get(f), frozen[f]["panels"].get(KEY)
        if n is None or o is None:
            res[f] = dict(equal=False, why="missing"); allok = False; continue
        diff = {k: [o.get(k), n.get(k)] for k in SHARED if o.get(k) != n.get(k)}
        res[f] = dict(equal=not diff, n_blocked=n.get("n_blocked"), equal_to_formal_panel=n.get("equal_to_formal_panel"),
                      differences=diff, fields_compared=[k for k in SHARED if k in o or k in n])
        allok &= not diff and n.get("n_blocked") == 0
    R = dict(mode="test before the freeze (models with no blocked reaction; must reproduce bm3_A.jsonl)",
             all_equal=allok, models=res, script_sha256=sha(__file__), spec_sha256=SPEC_SHA256)
    json.dump(R, open(a.json, "w"), indent=1)
    print(json.dumps(R, indent=1))


# ------------------------------------------------------------------ summary, beside the frozen result
def summary(a):
    check_frozen(a.repo)
    recs = {r["file"]: r for r in jl(a.records) if r["status"] == "ok"}
    frozen = {r["file"]: r for r in jl(os.path.join(a.repo, "lie/bm3/bm3_A.jsonl"))}
    new = {r["file"]: r for r in jl(a.out)}
    T = []; P = T.append
    st = Counter(r["status"] for r in new.values())
    notok = [dict(file=f, status=r["status"], reason=r.get("reason")) for f, r in new.items() if r["status"] != "ok"]
    red = {f: r for f, r in new.items() if r["status"] == "ok" and r.get("panel") is not None}
    nopanel = {f: r for f, r in new.items() if r["status"] == "ok" and r.get("panel") is None}
    a1_fail = [dict(file=f, d_pi_panel=r["d_pi_panel"], floor=r["floor"]) for f, r in red.items() if not r["A1_pass"]]
    floor_eng = [dict(file=f, exact=r["floor"], engine=r["engine_floor_reduced"]) for f, r in red.items()
                 if r["floor"] != r["engine_floor_reduced"]]
    with_blocked_flux = [dict(file=f, fluxes=r["panel_blocked_fluxes"]) for f, r in red.items() if r["panel_blocked_fluxes"]]
    a2st = Counter(r["A2"] for r in red.values())
    comp = {f: r for f, r in red.items() if r["A2"] == "computed"}
    eqm = {f: r for f, r in comp.items() if r["item3_equal"]}
    a2_fail = [dict(file=f, ode=r["ode_d_pi_panel"], reaction_wise=r["d_pi_panel"]) for f, r in eqm.items() if not r["A2_equal"]]
    gap = [dict(file=f, panel=r["panel"], d_pi_panel=r["d_pi_panel"], floor=r["floor"], ode_d_pi_panel=r["ode_d_pi_panel"],
                ode_moved_params=r["ode_moved_params"]) for f, r in comp.items() if not r["item3_equal"]]
    diff = {f: r for f, r in red.items() if not r["equal_to_formal_panel"]}
    # frozen BM3, same models: the 625 completed v4.5 records
    fz = {f: frozen[f]["panels"][KEY] for f in recs if f in frozen and KEY in frozen[f].get("panels", {})}
    fz_a2 = Counter(x["A2"] for x in fz.values())
    fz_eq = {f: x for f, x in fz.items() if x["A2"] == "computed" and x["item3_equal"]}
    fz_gap = sorted(f for f, x in fz.items() if x["A2"] == "computed" and not x["item3_equal"])
    paired = sorted(set(fz) & set(red))
    pair_rows = [dict(file=f, formal_size=fz[f]["size"], reduced_size=red[f]["size"], formal_floor=fz[f]["floor"],
                      reduced_floor=red[f]["floor"], formal_A1=fz[f]["A1_pass"], reduced_A1=red[f]["A1_pass"],
                      formal_A2=fz[f]["A2"], reduced_A2=red[f]["A2"],
                      formal_A2_equal=fz[f].get("A2_equal"), reduced_A2_equal=red[f].get("A2_equal"))
                 for f in paired if f in diff]
    S = dict(
        protocol_sha256=SPEC_SHA256, script_sha256=sha(__file__), records_sha256=sha(a.records),
        runs=len(new), run_status=dict(st), not_ok=notok,
        reduced=dict(panels=len(red), A1r_pass=len(red) - len(a1_fail), A1r_failures=a1_fail,
                     exact_floor_equals_engine_reduced_floor=len(red) - len(floor_eng), floor_differences=floor_eng,
                     panels_with_blocked_flux=with_blocked_flux, A2r_status=dict(a2st),
                     A2r_models_gT_eq_gODE=len(eqm), A2r_equal=len(eqm) - len(a2_fail), A2r_failures=a2_fail,
                     gap_models=gap, panels_differing_from_formal=len(diff),
                     A1r_pass_among_differing=sum(1 for r in diff.values() if r["A1_pass"]),
                     A2r_computed_among_differing=sum(1 for r in diff.values() if r["A2"] == "computed"),
                     A2r_equal_among_differing_gT_eq_gODE=sum(1 for r in diff.values() if r["A2"] == "computed" and r["item3_equal"] and r["A2_equal"]),
                     A2r_gT_eq_gODE_among_differing=sum(1 for r in diff.values() if r["A2"] == "computed" and r["item3_equal"])),
        no_reduced_panel=[dict(file=f, d_pi=r["d_pi"], floor=r["floor"], engine_floor_reduced=r["engine_floor_reduced"])
                          for f, r in nopanel.items()],
        frozen_bm3_same_models=dict(panels=len(fz), A1_pass=sum(1 for x in fz.values() if x["A1_pass"]),
                                    A2_status=dict(fz_a2), A2_models_gT_eq_gODE=len(fz_eq),
                                    A2_equal=sum(1 for x in fz_eq.values() if x["A2_equal"]), gap_models=fz_gap,
                                    excluded_from_both_sides=["BIOMD0000000579.xml"]),
        paired=dict(models=len(paired), differing_panels=len(pair_rows),
                    reduced_floor_greater=sum(1 for p in pair_rows if p["reduced_floor"] > p["formal_floor"]),
                    reduced_floor_equal=sum(1 for p in pair_rows if p["reduced_floor"] == p["formal_floor"]),
                    reduced_floor_smaller=sum(1 for p in pair_rows if p["reduced_floor"] < p["formal_floor"]),
                    size_formal_total=sum(p["formal_size"] for p in pair_rows),
                    size_reduced_total=sum(p["reduced_size"] for p in pair_rows), rows=pair_rows),
        max_seconds=max(((r.get("seconds") or 0), f) for f, r in new.items()))
    json.dump(S, open(a.json, "w"), indent=1)
    P(f"runs {len(new)}; status {dict(st)}")
    for x in notok:
        P(f"  not ok: {x}")
    P(f"A1r: {S['reduced']['A1r_pass']} of {len(red)} reduced panels reach the exact reduced floor")
    for x in a1_fail:
        P(f"  A1r FAIL {x}")
    P(f"    exact reduced floor = engine reduced floor: {S['reduced']['exact_floor_equals_engine_reduced_floor']} of {len(red)}")
    P(f"    panels containing a blocked flux: {len(with_blocked_flux)}")
    P(f"A2r status: {dict(a2st)}")
    P(f"    models with g_T = g_ODE: ODE-level residual equals A1r residual in {S['reduced']['A2r_equal']} of {len(eqm)}")
    for x in a2_fail:
        P(f"  A2r FAIL {x}")
    for g in gap:
        P(f"    gap model {g['file']}: reaction-wise residual {g['d_pi_panel']} (floor {g['floor']}); ODE-level {g['ode_d_pi_panel']}")
    P(f"no reduced panel: {S['no_reduced_panel']}")
    P(f"frozen BM3, same models: {S['frozen_bm3_same_models']}")
    P(f"paired (differing panels): {len(pair_rows)}; reduced floor > formal {S['paired']['reduced_floor_greater']}, "
      f"= {S['paired']['reduced_floor_equal']}, < {S['paired']['reduced_floor_smaller']}")
    text = "\n".join(T) + "\n"
    open(a.txt, "w").write(text); print(text, end="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--repo", required=True); r.add_argument("--records", required=True)
    r.add_argument("--out", required=True); r.add_argument("--only"); r.add_argument("--jobs", type=int, default=2)
    r.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_bm3r"))
    t = sub.add_parser("test"); t.add_argument("--repo", required=True); t.add_argument("--out", required=True)
    t.add_argument("--json", required=True)
    s = sub.add_parser("summary"); s.add_argument("--repo", required=True); s.add_argument("--records", required=True)
    s.add_argument("--out", required=True); s.add_argument("--json", required=True); s.add_argument("--txt", required=True)
    a = ap.parse_args()
    {"run": run, "test": test, "summary": summary}[a.cmd](a)
