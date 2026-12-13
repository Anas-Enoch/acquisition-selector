#!/usr/bin/env python3
"""TORUS exact census v0.2, remainder: steady rank and floor on the reduced pool, in exact arithmetic, against the
v4.5 records. Specification: EXACT_CENSUS_v0_2_REDUCED_SPEC.md
(SHA-256 62016e0962179f2e563588247325b3450490982be595cd6af51779553b298728).

  test:    exact_census_v0_2_reduced.py test    --repo REPO --fixtures DIR --r3 R3.jsonl --json OUT.json
  run:     exact_census_v0_2_reduced.py run     --repo REPO --records V45.jsonl --r3 R3.jsonl --out OUT.jsonl [--jobs 2]
  summary: exact_census_v0_2_reduced.py summary --records V45.jsonl --out OUT.jsonl --json S.json --txt S.txt

REPO holds engine v4.4 (biomodels_torus.py), torus_paper/review_2026-11-30/exact_census.py (census v0.1, frozen) and
the SBML files in biomodels_cache_ebi_full/. The frozen functions exact_system and exact_counts do all the algebra:
the reduced integers are exact_counts applied to the same system with the flux rows of blocked reactions left out.
"""
import argparse, hashlib, importlib.util, json, multiprocessing as mp, os, sys, time
from collections import Counter
from fractions import Fraction

SPEC_SHA256 = "62016e0962179f2e563588247325b3450490982be595cd6af51779553b298728"
ENGINE_V44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
CENSUS_V01 = "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470"
RECORDS_SHA256 = "502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be"
R3_SHA256 = "9bba3d03c3185dc08d02c9f1e91e419ffa457984a1ba147aefcbe8b163a82caf"
X_PATH = "torus_paper/review_2026-11-30/exact_census.py"
CACHE = "biomodels_cache_ebi_full"
SIX = ("dim_g", "param_acting_dim", "rank_abs_conc", "rank_conc_and_flux", "param_dim_after_all_abs_conc",
       "param_dim_after_all_conc_and_flux")
RED = ("rank_conc_and_flux", "param_dim_after_all_conc_and_flux")           # computed on the reduced pool
ENG_RED = ("rank_conc_and_flux_excl_blocked", "param_dim_after_all_conc_and_flux_excl_blocked")
TIMEOUT, MEM = 900, 3 * 2 ** 30
# pre-freeze test: blocked set; floors after concentrations, with all fluxes, without blocked fluxes
TOYS = {"TOY_A.xml": (["R1"], (0, 0, 0)), "TOY_B.xml": (["R3"], (1, 0, 0)), "TOY_C.xml": (["R3"], (1, 0, 1)),
        "TOY_D.xml": ([], (1, 0, 0)), "TOY_E.xml": ([], (1, 0, 0))}
BIOMD_TEST = {"BIOMD0000000060.xml": (3, 2, 3), "BIOMD0000000113.xml": (2, 0, 1), "BIOMD0000000150.xml": (1, 0, 1)}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def jl(p):
    return [json.loads(l) for l in open(p)]


def load_module(path, name, want):
    if sha(path) != want:
        sys.exit(f"hash mismatch: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def modules(repo):
    E = load_module(os.path.join(repo, "biomodels_torus.py"), "torus_engine_v44", ENGINE_V44)
    X = load_module(os.path.join(repo, X_PATH), "exact_census_v01", CENSUS_V01)
    return E, X


def both_interpretations(E, X, path, tmpdir):
    """The two model readings of census v0.1, built as its run_model builds them."""
    import sympy as sp
    md_e = E.load(path); E.fix_exponents(md_e)
    new, _st = X.rewrite_literals(open(path, "rb").read())
    tmp = os.path.join(tmpdir, f"{os.getpid()}_{os.path.basename(path)}")
    with open(tmp, "wb") as f:
        f.write(new)
    try:
        md_d = E.load(tmp)
    finally:
        os.remove(tmp)
    vals, ia = X.xml_parameter_values(path)
    for key, s in vals.items():
        if key in ia or key not in md_d['values']:
            continue
        try:
            q = Fraction(s.strip())
        except ValueError:
            continue
        md_d['values'][key] = sp.Rational(q.numerator, q.denominator)
    E.fix_exponents(md_d)
    return dict(engine_interp=md_e, declared=md_d)


def one_model(E, X, path, blocked, tmpdir):
    out, bset = {}, set(blocked)
    for name, md in both_interpretations(E, X, path, tmpdir).items():
        rxn_ids = [r['id'] for r in md['rxns']]
        if not bset <= set(rxn_ids):
            return dict(status="not evaluated", reason=f"blocked reaction not active ({name}): {sorted(bset - set(rxn_ids))[:5]}")
        S = X.exact_system(E, md, "steady")
        if S['nonrational']:
            return dict(status="not evaluated", reason=f"non-rational coefficient ({name}): {S['nonrational'][:3]}")
        formal = X.exact_counts(S)
        S2 = dict(S, Lf=[row for row, rid in zip(S['Lf'], rxn_ids) if rid not in bset])
        reduced = X.exact_counts(S2)
        out[name] = dict(formal={k: formal[k] for k in SIX}, reduced={k: reduced[k] for k in RED},
                         n_flux_formal=len(S['Lf']), n_flux_reduced=len(S2['Lf']))
        if any(formal[k] != reduced[k] for k in SIX[:3] + SIX[4:5]):          # quantities that do not involve fluxes
            return dict(status="not evaluated", reason=f"internal: flux-free integers changed ({name})")
    out.update(status="ok", n_blocked=len(bset))
    return out


def _child(repo, f, path, blocked, want_sha, tmpdir, q):
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    t0 = time.time()
    try:
        if want_sha is not None and sha(path) != want_sha:
            r = dict(status="not evaluated", reason="SBML SHA-256 differs from the record")
        else:
            E, X = modules(repo)
            r = one_model(E, X, path, blocked, tmpdir)
    except MemoryError:
        r = dict(status="not evaluated", reason="memory limit (3 GiB)")
    except Exception as e:
        r = dict(status="not evaluated", reason=f"{type(e).__name__}: {e}"[:300])
    r.update(file=f, seconds=round(time.time() - t0, 2))
    q.put(json.dumps(r))


def pool(repo, jobs_list, jobs, tmpdir, sink):
    """jobs_list: (file, path, blocked, sha or None). One process per model."""
    os.makedirs(tmpdir, exist_ok=True)
    ctx = mp.get_context("fork"); todo, active = list(jobs_list), []
    while todo or active:
        while todo and len(active) < jobs:
            f, path, blocked, want = todo.pop(0); q = ctx.Queue()
            p = ctx.Process(target=_child, args=(repo, f, path, blocked, want, tmpdir, q)); p.start()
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
                        line = json.dumps(dict(file=f, status="not evaluated", reason=f"process exit {p.exitcode}"))
                elif time.time() - t0 > TIMEOUT:
                    p.kill(); line = json.dumps(dict(file=f, status="not evaluated", reason=f"more than {TIMEOUT} s"))
            if line is None:
                still.append((p, q, f, t0)); continue
            p.join(2)
            if p.is_alive():
                p.kill()
            sink(json.loads(line))
        active = still
        time.sleep(0.02)


# ------------------------------------------------------------------ test before the freeze
def test(a):
    if sha(a.r3) != R3_SHA256:
        sys.exit("R3 results file differs from the specification")
    r3 = {r["file"]: r["census_blocked"] for r in jl(a.r3)}
    jobs = [(f, os.path.join(a.fixtures, f), b, None) for f, (b, _e) in TOYS.items()]
    jobs += [(f, os.path.join(a.repo, CACHE, f), r3[f], None) for f in BIOMD_TEST]
    got = {}
    pool(a.repo, jobs, 2, a.tmp, lambda r: got.__setitem__(r["file"], r))
    res, allok = {}, True
    for f, want in list((k, v[1]) for k, v in TOYS.items()) + list(BIOMD_TEST.items()):
        r = got[f]
        if r["status"] != "ok":
            res[f] = dict(equal=False, **r); allok = False; continue
        row = {}
        for name in ("declared", "engine_interp"):
            x = r[name]
            row[name] = [x["formal"]["param_dim_after_all_abs_conc"], x["formal"]["param_dim_after_all_conc_and_flux"],
                         x["reduced"]["param_dim_after_all_conc_and_flux"]]
        ok = all(tuple(v) == tuple(want) for v in row.values())
        res[f] = dict(equal=ok, expected=list(want), n_blocked=r["n_blocked"],
                      reduced_rank=r["declared"]["reduced"]["rank_conc_and_flux"],
                      formal_rank=r["declared"]["formal"]["rank_conc_and_flux"], **row)
        allok &= ok
    R = dict(mode="test before the freeze (floors after concentrations, with all fluxes, without blocked fluxes)",
             all_equal=allok, models=res, script_sha256=sha(__file__), spec_sha256=SPEC_SHA256)
    json.dump(R, open(a.json, "w"), indent=1); print(json.dumps(R, indent=1))


# ------------------------------------------------------------------ cohort run
def run(a):
    if sha(a.records) != RECORDS_SHA256 or sha(a.r3) != R3_SHA256:
        sys.exit("input file differs from the specification")
    recs = [r for r in jl(a.records) if r["status"] == "ok"]
    r3 = {r["file"]: r for r in jl(a.r3)}
    done = {json.loads(l)["file"] for l in open(a.out)} if os.path.exists(a.out) else set()
    jobs = []
    for r in recs:
        f = r["file"]
        if f in done:
            continue
        x = r3.get(f)
        if x is None or x["status"] != "match":
            with open(a.out, "a") as fo:
                fo.write(json.dumps(dict(file=f, status="not evaluated", reason="no matching census blocked set")) + "\n")
            continue
        jobs.append((f, os.path.join(a.repo, CACHE, f), x["census_blocked"], r["sha256"]))
    with open(a.out, "a") as fo:
        def sink(row):
            fo.write(json.dumps(row) + "\n"); fo.flush()
            print(row["file"], row["status"], row.get("reason", ""), flush=True)
        pool(a.repo, jobs, a.jobs, a.tmp, sink)


# ------------------------------------------------------------------ summary
def summary(a):
    recs = {r["file"]: r for r in jl(a.records) if r["status"] == "ok"}
    rows = {r["file"]: r for r in jl(a.out)}
    ok = {f: r for f, r in rows.items() if r["status"] == "ok"}
    notev = [dict(file=f, reason=r.get("reason")) for f, r in rows.items() if r["status"] != "ok"]
    missing = sorted(set(recs) - set(rows))

    def diffs(interp, exact_key, fields_exact, fields_engine):
        out = []
        for f, r in ok.items():
            s = recs[f]["steady"]
            for ke, kg in zip(fields_exact, fields_engine):
                ex = r[interp][exact_key][ke]
                if kg not in s or ex != s[kg]:
                    out.append(dict(file=f, field=kg, exact=ex, engine=s.get(kg, "absent"), gap=s.get("gap"),
                                    n_blocked=r["n_blocked"]))
        return out

    c1 = diffs("declared", "reduced", RED, ENG_RED)
    c2 = diffs("engine_interp", "reduced", RED, ENG_RED)
    c3 = diffs("declared", "formal", SIX, SIX)
    c3e = diffs("engine_interp", "formal", SIX, SIX)
    c4 = []
    for f, r in ok.items():
        for name in ("declared", "engine_interp"):
            fo, re_ = r[name]["formal"], r[name]["reduced"]
            if r["n_blocked"] == 0 and any(fo[k] != re_[k] for k in RED):
                c4.append(dict(file=f, interp=name, why="no blocked reaction but reduced differs"))
            if re_["rank_conc_and_flux"] > fo["rank_conc_and_flux"] or \
               re_["param_dim_after_all_conc_and_flux"] < fo["param_dim_after_all_conc_and_flux"]:
                c4.append(dict(file=f, interp=name, why="monotonicity violated"))
    interp_diff = [f for f, r in ok.items() if r["declared"] != r["engine_interp"]]

    D = {}
    for label, pick in (("formal", lambda d: d["formal"]["param_dim_after_all_conc_and_flux"]),
                        ("reduced", lambda d: d["reduced"]["param_dim_after_all_conc_and_flux"])):
        fl = {f: pick(r["declared"]) for f, r in ok.items()}
        conc = {f: r["declared"]["formal"]["param_dim_after_all_abs_conc"] for f, r in ok.items()}
        D[label] = dict(D1_floor_positive=sum(1 for f in fl if fl[f] > 0),
                        D2_fluxes_lower_conc_floor=sum(1 for f in fl if conc[f] > fl[f]),
                        floor_zero=sum(1 for f in fl if fl[f] == 0), models=len(fl))
    d3_floor = sorted(f for f, r in ok.items() if r["declared"]["reduced"]["param_dim_after_all_conc_and_flux"] >
                      r["declared"]["formal"]["param_dim_after_all_conc_and_flux"])
    d3_rank = sorted(f for f, r in ok.items() if r["declared"]["reduced"]["rank_conc_and_flux"] <
                     r["declared"]["formal"]["rank_conc_and_flux"])
    files = lambda L: sorted({x["file"] for x in L})
    S = dict(spec_sha256=SPEC_SHA256, script_sha256=sha(__file__), records=len(recs), rows=len(rows), evaluated=len(ok),
             not_evaluated=notev, missing=missing,
             C1_declared_reduced=dict(models_equal=len(ok) - len(files(c1)), models=len(ok), differences=c1),
             C2_engine_interp_reduced=dict(models_equal=len(ok) - len(files(c2)), models=len(ok), differences=c2),
             C3_declared_formal_six=dict(models_equal=len(ok) - len(files(c3)), models=len(ok), differences=c3),
             C3_engine_interp_formal_six=dict(models_equal=len(ok) - len(files(c3e)), models=len(ok), differences=c3e),
             C4_internal_violations=c4, interpretations_differ=interp_diff,
             models_with_blocked=sum(1 for r in ok.values() if r["n_blocked"]),
             descriptive=dict(D, D3_reduced_floor_above_formal=len(d3_floor), D3_reduced_rank_below_formal=len(d3_rank),
                              D3_floor_files=d3_floor, D3_rank_files=d3_rank,
                              floor_increase_distribution=dict(Counter(
                                  r["declared"]["reduced"]["param_dim_after_all_conc_and_flux"] -
                                  r["declared"]["formal"]["param_dim_after_all_conc_and_flux"] for r in ok.values()))),
             max_seconds=max(((r.get("seconds") or 0), f) for f, r in rows.items()),
             total_seconds=round(sum((r.get("seconds") or 0) for r in rows.values()), 1))
    json.dump(S, open(a.json, "w"), indent=1)
    T = [f"records {len(recs)}; rows {len(rows)}; evaluated {len(ok)}; not evaluated {len(notev)}; missing {len(missing)}"]
    for x in notev:
        T.append(f"  not evaluated: {x}")
    for name, key in (("C1 declared, reduced rank and floor = engine", "C1_declared_reduced"),
                      ("C2 engine interpretation, reduced rank and floor = engine", "C2_engine_interp_reduced"),
                      ("C3 declared, six formal steady integers = engine", "C3_declared_formal_six"),
                      ("C3 engine interpretation, six formal steady integers = engine", "C3_engine_interp_formal_six")):
        T.append(f"{name}: {S[key]['models_equal']} of {S[key]['models']} models")
        for d in S[key]["differences"][:40]:
            T.append(f"    {d['file']} {d['field']}: exact {d['exact']}, engine {d['engine']} (blocked {d['n_blocked']})")
    T.append(f"C4 internal violations: {len(c4)}; models where the two interpretations differ: {len(interp_diff)}")
    T.append(f"models with a blocked reaction: {S['models_with_blocked']}")
    T.append(f"descriptive, formal pool:  {D['formal']}")
    T.append(f"descriptive, reduced pool: {D['reduced']}")
    T.append(f"reduced floor above formal: {len(d3_floor)} models; reduced rank below formal: {len(d3_rank)} models; "
             f"floor increase distribution {S['descriptive']['floor_increase_distribution']}")
    text = "\n".join(T) + "\n"
    open(a.txt, "w").write(text); print(text, end="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("test"); t.add_argument("--repo", required=True); t.add_argument("--fixtures", required=True)
    t.add_argument("--r3", required=True); t.add_argument("--json", required=True)
    t.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_census_v02"))
    r = sub.add_parser("run"); r.add_argument("--repo", required=True); r.add_argument("--records", required=True)
    r.add_argument("--r3", required=True); r.add_argument("--out", required=True); r.add_argument("--jobs", type=int, default=2)
    r.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_census_v02"))
    s = sub.add_parser("summary"); s.add_argument("--records", required=True); s.add_argument("--out", required=True)
    s.add_argument("--json", required=True); s.add_argument("--txt", required=True)
    a = ap.parse_args()
    {"test": test, "run": run, "summary": summary}[a.cmd](a)
