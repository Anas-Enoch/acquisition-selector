#!/usr/bin/env python3
"""TORUS-BM3: structural measurement benchmark (specification BM3_SPEC_v1.0.md, same folder).

  exact:     python3 bm3.py exact --repo REPO --out bm3_A.jsonl [--jobs N]      Part A (A1, A2), all analysed models
  summary-a: python3 bm3.py summary-a --repo REPO --a bm3_A.jsonl [--out FILE]
  generate:  python3 bm3.py generate --repo REPO --a bm3_A.jsonl --out bm3_sijl  Part B inputs (Julia, predictions)
  compare:   python3 bm3.py compare --out bm3_sijl [--summary FILE]             Part B endpoints from sijl_results.tsv

REPO is the TORUS package folder (engine v4.4 at its root, census results, exact_census.py, item-3 ode_scaling.py).
"""
import argparse, hashlib, importlib.util, json, math, multiprocessing as mp, os, shutil, sys, time
from fractions import Fraction

import flint
import sympy as sp

ODE = "torus_paper/review_2026-12-01/ode_scaling.py"
ODE_RESULTS = "torus_paper/review_2026-12-01/ode_scaling_results.jsonl"
SIJL = "lie/bm2/bm2b_sijl.py"
STRIKE = "lie/bm2/bm2b_strikepy.py"
CENSUS = "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl"
POOLS = ("param_selection_conc", "param_selection_conc_flux")
MODES = ("dynamic", "steady")
TIMEOUT = 900
MEM = 3 * 2 ** 30


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def mods(repo):
    O = load(os.path.join(repo, ODE), "ode_scaling_bm3")
    E, X = O.modules(repo)
    return O, E, X


def records(path):
    return {r["file"]: r for r in map(json.loads, open(path))}


# ------------------------------------------------------------------ exact linear algebra (reaction-wise)
def basis_K(X, S):
    """Exact basis of g (columns of a FLINT nullspace), as a list of N rows of length d."""
    N = S['N']
    uniq = sorted({X.int_row(d) for d in S['A'] if d})
    if not uniq:
        return [[1 if i == j else 0 for j in range(N)] for i in range(N)], N
    M = flint.fmpz_mat([[0] * N for _ in uniq])
    for i, r in enumerate(uniq):
        for k, v in r:
            M[i, k] = v
    Xn, nul = M.nullspace()
    return [[int(Xn[i, j]) for j in range(nul)] for i in range(N)], nul


def proj(K, d, row):
    return [sum(v * K[k][j] for k, v in row.items()) for j in range(d)]


def residual(X, K, d, Lrows, prow):
    """Parameter-acting dimension of {w in g : L w = 0} and an exact basis of that residual algebra (rows of length N)."""
    if d == 0:
        return 0, []
    LK = [proj(K, d, r) for r in Lrows]
    PK = [K[k] for k in prow]
    pd = X.qrank(LK + PK) - X.qrank(LK)
    # basis of ker(LK) in g-coordinates, mapped back to weights
    rows = [r for r in LK if any(r)]
    if rows:
        M = []
        for r in rows:
            l = 1
            for v in r:
                l = math.lcm(l, Fraction(v).denominator)
            M.append([int(Fraction(v) * l) for v in r])
        Z, nz = flint.fmpz_mat(M).nullspace()
        Zc = [[int(Z[i, j]) for i in range(d)] for j in range(nz)]
    else:
        Zc = [[1 if i == j else 0 for i in range(d)] for j in range(d)]
    B = [[sum(K[k][i] * z[i] for i in range(d)) for k in range(len(K))] for z in Zc]
    return pd, B


def moved(B, coords):
    return sorted({k for v in B for k in coords if v[k]})


# ------------------------------------------------------------------ Part A, one model
def comp_subs_of(O, md, path):
    stoich, sizes, ia, level = O.xml_exact(path)
    cs = {}
    for cid in md['comps']:
        if cid in md['sym']:
            q = sizes[cid] if (cid in sizes and cid not in ia) else Fraction(str(md['values'].get(cid, 1.0)))
            cs[md['sym'][cid]] = sp.Rational(q.numerator, q.denominator)
    return cs, stoich, sizes, ia


def flux_rows(O, E, U, v):
    """ODE-level conditions for an absolute flux v: lowest-terms numerator and denominator weighted-homogeneous, of equal
    degree. Returns integer rows over U, or None if v is not a rational function of U."""
    if v == 0:
        return []
    if not v.is_rational_function(*U):
        return None
    mn, mdn, _ = O.reduced_monomials(v, U, E.TIME)
    if mn is None:
        return []
    n = len(U)
    rows = [[m[j] - mons[0][j] for j in range(n)] for mons in (mn, mdn) for m in mons[1:]]
    rows.append([mn[0][j] - mdn[0][j] for j in range(n)])
    return rows


def run_model(repo, fname, tmpdir, census, item3):
    O, E, X = mods(repo)
    path = os.path.join(repo, O.CACHE, fname)
    t0 = time.time()
    md = O.load_declared(E, X, path, tmpdir)
    rec = census[fname]
    out = dict(file=fname, panels={})
    dyn_ids = list(md['dyn'])
    rxn_ids = [r['id'] for r in md['rxns']]
    U = O.unknown_symbols(md)
    i3 = item3.get(fname, {})
    rational = i3.get('status') == "ok"
    tier1 = rational and i3.get('tier1') == "done"
    ode = None
    if tier1:
        _, F, _ = O.build_ode(E, md, path)
        hom, dyn, why = O.constraints(U, F, E.TIME)
        uidx = {u: i for i, u in enumerate(U)}
        ode = dict(dynamic=list(hom) + [[(r[j] - (1 if j == uidx[md['sym'][sid]] else 0)) for j in range(len(U))]
                                        for sid, r in dyn],
                   steady=list(hom))
        cs = comp_subs_of(O, md, path)[0]
    for mode in MODES:
        S = X.exact_system(E, md, mode)
        K, d = basis_K(X, S)
        prow = S['prow']
        for pool in POOLS:
            sel = rec[mode].get(pool)
            if not sel:
                continue
            names = sel['greedy_set']
            L = []
            for nm in names:
                if nm.startswith("["):
                    L.append(S['Lc'][dyn_ids.index(nm[1:-1])])
                else:
                    L.append(S['Lf'][rxn_ids.index(nm[2:-1])])
            allL = S['Lc'] + (S['Lf'] if pool.endswith("flux") else [])
            pd_panel, B_panel = residual(X, K, d, L, prow)
            pd_floor, _ = residual(X, K, d, allL, prow)
            pd0, _ = residual(X, K, d, [], prow)
            key = f"{mode}|{pool}"
            r = dict(panel=names, size=len(names), d_pi=pd0, d_pi_panel=pd_panel, floor=pd_floor,
                     census_floor=rec[mode]['param_dim_after_all_abs_conc' if pool.endswith("conc") else
                                         'param_dim_after_all_conc_and_flux'],
                     A1_pass=(pd_panel == pd_floor))
            r['moved_by_residual'] = [S['names'][k] for k in moved(B_panel, prow)]
            # A2
            if not rational:
                r['A2'] = "non-rational (outside A2)"
            elif not tier1:
                r['A2'] = ("covered by item-3 certificate" if i3[mode].get('certified_equal') else
                           f"unresolved ({i3.get('tier1')})")
            else:
                n = len(U)
                rows = list(ode[mode])
                ok = True
                for nm in names:
                    if nm.startswith("["):
                        e = [0] * n; e[U.index(md['sym'][nm[1:-1]])] = 1; rows.append(e)
                    else:
                        rr = next(x for x in md['rxns'] if x['id'] == nm[2:-1])
                        fr = flux_rows(O, E, U, rr['expr'].xreplace(cs))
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
                    r['A2'] = "computed"
                    r['ode_dim_residual'] = dimF
                    r['ode_d_pi_panel'] = pdF
                    r['A2_equal'] = (pdF == pd_panel)
                    r['ode_moved_params'] = sorted({md['names'][U[k]] for v in BFr for k in pr_u if v[k]})
                    r['item3_equal'] = bool(i3[mode].get('equal'))
            out['panels'][key] = r
    out['seconds'] = round(time.time() - t0, 2)
    out['status'] = "ok"
    return out


def _child(repo, f, tmpdir, census, item3, q):
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    try:
        r = run_model(repo, f, tmpdir, census, item3)
    except MemoryError:
        r = dict(file=f, status="error", reason="memory limit (3 GiB)")
    except Exception as e:
        r = dict(file=f, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    q.put(json.dumps(r, default=str))


def exact(a):
    census = records(os.path.join(a.repo, CENSUS))
    item3 = records(os.path.join(a.repo, ODE_RESULTS))
    files = [f for f, r in census.items() if r['status'] == "ok" and any(p in r[m] for m in MODES for p in POOLS)]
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
                p = ctx.Process(target=_child, args=(a.repo, f, a.tmp, census, item3, q)); p.start()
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


def summary_a(a):
    R = [json.loads(l) for l in open(a.a)]
    L = []; P = L.append
    from collections import Counter
    P(f"models with panels: {len(R)}; status {dict(Counter(r['status'] for r in R))}")
    for r in R:
        if not r['status'] == "ok":
            P(f"  {r['file']}: {r['status']} {r.get('reason', '')}")
    ok = [r for r in R if r['status'] == "ok"]
    for mode in MODES:
        for pool in POOLS:
            key = f"{mode}|{pool}"
            pan = [(r['file'], r['panels'][key]) for r in ok if key in r['panels']]
            if not pan:
                continue
            a1 = sum(1 for _, x in pan if x['A1_pass'])
            cf = sum(1 for _, x in pan if x['floor'] == x['census_floor'])
            P(f"\n== {key}: {len(pan)} panels")
            P(f"A1  exact residual d_pi(panel) = exact floor: {a1} of {len(pan)}; exact floor = census floor: {cf} of {len(pan)}")
            for f, x in pan:
                if not x['A1_pass']:
                    P(f"    A1 FAIL {f}: d_pi(panel) {x['d_pi_panel']} vs floor {x['floor']}")
            P(f"    floor 0 (panel removes every targeted direction): {sum(1 for _, x in pan if x['floor'] == 0)}; "
              f"floor > 0: {sum(1 for _, x in pan if x['floor'] > 0)}")
            st = Counter(x['A2'] for _, x in pan)
            P(f"A2  status: {dict(st)}")
            comp = [(f, x) for f, x in pan if x['A2'] == "computed"]
            eqm = [(f, x) for f, x in comp if x['item3_equal']]
            P(f"    models with g_T = g_ODE: ODE-level residual d_pi equals A1 residual in "
              f"{sum(1 for _, x in eqm if x['A2_equal'])} of {len(eqm)}")
            for f, x in eqm:
                if not x['A2_equal']:
                    P(f"    A2 FAIL {f}: ODE-level {x['ode_d_pi_panel']} vs {x['d_pi_panel']}")
            for f, x in comp:
                if not x['item3_equal']:
                    P(f"    gap model {f}: panel {x['panel']}; reaction-wise residual d_pi {x['d_pi_panel']} "
                      f"(floor {x['floor']}); ODE-level residual d_pi {x['ode_d_pi_panel']}; "
                      f"parameters moved at ODE level: {x['ode_moved_params']}")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if a.out:
        open(a.out, "w").write(text)


# ------------------------------------------------------------------ Part B
def qcoeffs(e):
    """True if e has only rational coefficients: no functions, no named or floating constants, integer powers."""
    return (not e.atoms(sp.Function) and not e.atoms(sp.NumberSymbol) and not e.atoms(sp.Float)
            and all(p.exp.is_Integer for p in e.atoms(sp.Pow)))


def cohort(repo):
    census = records(os.path.join(repo, CENSUS))
    item3 = records(os.path.join(repo, ODE_RESULTS))
    out = []
    for f, r in sorted(census.items()):
        if not r['status'] == "ok" or not item3.get(f, {}).get('status') == "ok" or r['uses_time']:
            continue
        if r['n_species'] > 8 or r['n_parameters'] + r['n_boundary'] > 20:
            continue
        sel = r['dynamic'].get('param_selection_conc')
        if not sel or not 0 < len(sel['greedy_set']) < r['n_species']:
            continue
        out.append(f)
    return out


def generate(a):
    O, E, X = mods(a.repo)
    J = load(os.path.join(a.repo, SIJL), "bm2b_sijl_bm3")
    SP = load(os.path.join(a.repo, STRIKE), "bm2b_strikepy_bm3")
    A = {r['file']: r for r in map(json.loads, open(a.a))}
    census = records(os.path.join(a.repo, CENSUS))
    outd = a.out; os.makedirs(outd, exist_ok=True)
    tmpdir = os.path.join(outd, "_tmp"); os.makedirs(tmpdir, exist_ok=True)
    manifest, preds = [], {}
    for fname in cohort(a.repo):
        mid = fname[:-4]
        path = os.path.join(a.repo, O.CACHE, fname)
        md = O.load_declared(E, X, path, tmpdir)
        cs, stoich, sizes, ia = comp_subs_of(O, md, path)
        used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
        params = [s for s in used if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]
        taken, names = set(), {}
        for sid in md['dyn']:
            names[md['sym'][sid]] = SP.safe(sid, "x_", taken)
        for s in params:
            names[s] = SP.safe(md['names'][s], "p_", taken)
        cnames = {sid: SP.safe(sid, "c_", taken) for sid in md['dyn']}
        rename = {s: sp.Symbol(n) for s, n in names.items()}
        f = []
        for sid in md['dyn']:
            spc = md['species'][sid]
            if spc.getHasOnlySubstanceUnits():
                V = sp.Integer(1)
            else:
                c = spc.getCompartment()
                q = sizes[c] if (c in sizes and c not in ia) else Fraction(str(md['values'].get(c, 1.0)))
                V = sp.Rational(q.numerator, q.denominator)
            terms = []
            for r in md['rxns']:
                n = stoich.get(r['id'], {}).get(sid, Fraction(0))
                if n:
                    terms.append(sp.Rational(n.numerator, n.denominator) * r['expr'])
            f.append((sp.Add(*terms) / V).xreplace(cs).xreplace(rename))
        syms = set().union(*[e.free_symbols for e in f]) if f else set()
        assert all(e.is_rational_function(*syms) for e in f), mid
        if not all(qcoeffs(e) for e in f):
            preds[f"{mid}|excluded"] = "right-hand side has a non-rational constant (StructuralIdentifiability.jl needs rational coefficients)"
            continue
        xs = [names[md['sym'][sid]] for sid in md['dyn']]
        tsub = {sp.Symbol(n): sp.Symbol(f"{n}(t)") for n in xs}
        rhs = [J.jl(e.xreplace(tsub)) for e in f]
        # TORUS predictions from the exact residual algebras (dynamic regime)
        S = X.exact_system(E, md, "dynamic")
        K, d = basis_K(X, S)
        U = O.unknown_symbols(md)
        coord = {s: i for i, s in enumerate(U)}
        pcoords = [coord[s] for s in params]
        panel = census[fname]['dynamic']['param_selection_conc']['greedy_set']
        pset = {nm[1:-1] for nm in panel}
        Lp = [S['Lc'][list(md['dyn']).index(sid)] for sid in pset]
        _, B_rel = residual(X, K, d, [], S['prow'])
        _, B_pan = residual(X, K, d, Lp, S['prow'])
        _, B_abs = residual(X, K, d, S['Lc'], S['prow'])
        if d and not B_rel:
            B_rel = [[K[k][j] for k in range(len(K))] for j in range(d)]
        def mv(B):
            ps = {names[params[i]] for i, k in enumerate(pcoords) if any(v[k] for v in B)}
            st = {sid for sid in md['dyn'] if any(v[coord[md['sym'][sid]]] for v in B)}
            return ps, st
        p_rel, st_rel = mv(B_rel); p_pan, st_pan = mv(B_pan); p_abs, _ = mv(B_abs)
        ode_extra = []
        ar = A.get(fname, {}).get('panels', {}).get("dynamic|param_selection_conc", {})
        if ar.get('A2') == "computed" and not ar.get('item3_equal'):
            ode_extra = sorted({names[s] for s in params if md['names'][s] in ar['ode_moved_params']} - p_pan)
        scen = {
            "S_rel": ([f"y{i + 1}(t) = {cnames[sid]} * {xs[i]}(t)" for i, sid in enumerate(md['dyn'])],
                      sorted(p_rel | {cnames[s] for s in st_rel}), sorted(names[md['sym'][s]] for s in st_rel),
                      [names[s] for s in params] + [cnames[s] for s in md['dyn']]),
            "S_panel": ([f"y{i + 1}(t) = {xs[i]}(t)" if sid in pset else f"y{i + 1}(t) = {cnames[sid]} * {xs[i]}(t)"
                         for i, sid in enumerate(md['dyn'])],
                        sorted(p_pan | {cnames[s] for s in st_pan if s not in pset}),
                        sorted(names[md['sym'][s]] for s in st_pan),
                        [names[s] for s in params] + [cnames[s] for s in md['dyn'] if s not in pset]),
            "S_abs": ([f"y{i + 1}(t) = {xs[i]}(t)" for i in range(len(xs))], sorted(p_abs), [],
                      [names[s] for s in params]),
        }
        for sc, (outs, pp, ps, allp) in scen.items():
            body = ",\n    ".join([f"{x}'(t) = {r}" for x, r in zip(xs, rhs)] + outs)
            tag = f"{mid}\t{sc}"
            code = (f"ode = @ODEmodel(\n    {body}\n)\nt0 = time()\nres = assess_identifiability(ode)\n"
                    f"open(OUTFILE, \"a\") do io\n    for (k, v) in res\n        println(io, \"{tag}\\t\", k, \"\\t\", v)\n"
                    f"    end\n    println(io, \"{tag}\\t__seconds__\\t\", round(time() - t0, digits=1))\nend\n")
            fn = f"{mid}_{sc}.jl"
            open(os.path.join(outd, fn), "w").write(code); manifest.append(fn)
            preds[f"{mid}|{sc}"] = dict(pred_params=pp, pred_states=ps, all_params=allp, all_states=xs,
                                        model_params=[names[s] for s in params])
        preds[f"{mid}|meta"] = dict(panel=sorted(pset), targeted=sorted(p_rel - p_pan), ode_extra_pred=ode_extra,
                                    n_species=len(xs), n_params=len(params))
    shutil.rmtree(tmpdir, ignore_errors=True)
    open(os.path.join(outd, "manifest.txt"), "w").write("\n".join(manifest) + "\n")
    open(os.path.join(outd, "predictions.json"), "w").write(json.dumps(preds, indent=1))
    print(f"{len(manifest) // 3} models, {len(manifest)} Julia files; excluded: "
          + json.dumps({k: v for k, v in preds.items() if k.endswith('|excluded')}))


def compare(a):
    preds = json.load(open(os.path.join(a.out, "predictions.json")))
    verdict, secs, errors = {}, {}, {}
    tsv = os.path.join(a.out, "sijl_results.tsv")
    for line in (open(tsv).read().splitlines() if os.path.exists(tsv) else []):
        p = line.split("\t")
        if len(p) >= 3 and p[1] == "__error__":
            mid, sc = p[0].rsplit("_S_", 1); errors[f"{mid}|S_{sc}"] = p[2]; continue
        if len(p) != 4:
            continue
        key = f"{p[0]}|{p[1]}"
        if p[2] == "__seconds__":
            secs[key] = float(p[3]); continue
        verdict.setdefault(key, {})[p[2].replace("(t)", "").strip()] = p[3].strip().lstrip(":")
    models = sorted({k.split("|")[0] for k in preds if not k.endswith("|excluded")})
    L = []; Pr = L.append
    tot = dict(runs=0, done=0, contradictions=[], b2_models=0, b2_equal=0, b2_exceptions=[], targeted=0,
               targeted_id_panel=0, targeted_id_rel=0, b3_checked=0, b3_exceptions=[])
    per = {}
    for m in models:
        meta = preds[f"{m}|meta"]; row = dict(panel=meta['panel'], targeted=meta['targeted'])
        ids = {}
        for sc in ("S_rel", "S_panel", "S_abs"):
            key = f"{m}|{sc}"; tot['runs'] += 1; p = preds[key]
            v = verdict.get(key) if key in secs else None
            if v is None:
                row[sc] = dict(status="no result", error=errors.get(key)); continue
            tot['done'] += 1
            ident = {k for k, s in v.items() if s in ("globally", "locally")}
            contra = sorted((set(p['pred_params']) | set(p['pred_states'])) & ident)
            tot['contradictions'] += [f"{m}|{sc}|{c}" for c in contra]
            ids[sc] = ident & set(p['model_params'])
            row[sc] = dict(status="ok", seconds=secs[key], identifiable_model_params=sorted(ids[sc]),
                           nonidentifiable=sorted(k for k, s in v.items() if s == "nonidentifiable"), contradictions=contra)
        T = set(meta['targeted'])
        if "S_panel" in ids:
            tot['targeted'] += len(T); tot['targeted_id_panel'] += len(T & ids["S_panel"])
            if "S_rel" in ids:
                tot['targeted_id_rel'] += len(T & ids["S_rel"])
            neg = set(preds[f"{m}|S_panel"]['pred_params']) | set(meta['ode_extra_pred'])
            neg &= set(preds[f"{m}|S_panel"]['model_params'])
            tot['b3_checked'] += len(neg)
            bad = sorted(neg & ids["S_panel"])
            tot['b3_exceptions'] += [f"{m}|{x}" for x in bad]
        if "S_panel" in ids and "S_abs" in ids:
            tot['b2_models'] += 1
            if ids["S_panel"] == ids["S_abs"]:
                tot['b2_equal'] += 1
            else:
                tot['b2_exceptions'].append(dict(model=m, only_abs=sorted(ids["S_abs"] - ids["S_panel"]),
                                                 only_panel=sorted(ids["S_panel"] - ids["S_abs"])))
        per[m] = row
    json.dump(dict(totals=tot, models=per), open(os.path.join(a.out, "bm3_comparison.json"), "w"), indent=1)
    Pr(f"models {len(models)}, runs {tot['runs']}, completed {tot['done']}")
    Pr(f"B1 soundness: contradictions {len(tot['contradictions'])} {tot['contradictions'][:10]}  -> "
       f"{'PASS' if not tot['contradictions'] else 'FAIL'}")
    Pr(f"B2 breaking: identifiable model parameters equal under S_panel and S_abs in {tot['b2_equal']} of "
       f"{tot['b2_models']} models  -> {'PASS' if tot['b2_equal'] == tot['b2_models'] else 'FAIL'}")
    for e in tot['b2_exceptions']:
        Pr(f"   {e}")
    Pr(f"   targeted parameters identifiable under S_panel: {tot['targeted_id_panel']} of {tot['targeted']}; "
       f"under S_rel: {tot['targeted_id_rel']}")
    Pr(f"B3 negative control: {len(tot['b3_exceptions'])} exceptions among {tot['b3_checked']} parameters moved by a "
       f"surviving symmetry  -> {'PASS' if not tot['b3_exceptions'] else 'FAIL'} {tot['b3_exceptions'][:10]}")
    nores = [f"{m}|{sc}: {per[m][sc].get('error')}" for m in models for sc in ("S_rel", "S_panel", "S_abs")
             if per[m][sc]['status'] != "ok"]
    Pr(f"incomplete runs: {len(nores)}")
    for x in nores:
        Pr(f"   {x}")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if a.summary:
        open(a.summary, "w").write(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("exact"); e.add_argument("--repo", required=True); e.add_argument("--out", required=True)
    e.add_argument("--jobs", type=int, default=1); e.add_argument("--only")
    e.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_bm3"))
    s = sub.add_parser("summary-a"); s.add_argument("--repo"); s.add_argument("--a", required=True); s.add_argument("--out")
    g = sub.add_parser("generate"); g.add_argument("--repo", required=True); g.add_argument("--a", required=True)
    g.add_argument("--out", required=True)
    c = sub.add_parser("compare"); c.add_argument("--out", required=True); c.add_argument("--summary")
    a = ap.parse_args()
    dict(exact=exact, **{"summary-a": summary_a}, generate=generate, compare=compare)[a.cmd](a)
