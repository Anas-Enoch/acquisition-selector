#!/usr/bin/env python3
"""TORUS item 3: the exact diagonal scaling algebra of each model's ODE (Hubert & Labahn 2013) versus the
reaction-wise algebra of the census. Specification: ODE_SCALING_SPEC_v0.1.md (same folder).

usage:
  python3 ode_scaling.py --repo REPO --out OUT.jsonl [--only F1,F2] [--resume] [--jobs N]
  python3 ode_scaling.py --repo REPO --summarize OUT.jsonl [--summary-out FILE]
"""
import argparse, hashlib, importlib.util, json, multiprocessing as mp, os, sys, time
from fractions import Fraction
import xml.etree.ElementTree as ET

import flint
import sympy as sp

ENGINE_V44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
RESULTS = "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl"
RESULTS_SHA = "7a3cfdfc9ad429751a0eac4af4ab6edba2fb45d67eff5733f962a9be6745cb29"
EXACT = "torus_paper/review_2026-11-30/exact_census.py"
CACHE = "biomodels_cache_ebi_full"
TIMEOUT = 900
MODES = ("dynamic", "steady")


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_module(path, name, sha=None):
    if sha and not sha_file(path) == sha:
        sys.exit(f"hash mismatch: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def modules(repo):
    E = load_module(os.path.join(repo, "biomodels_torus.py"), "torus_engine_v44", ENGINE_V44)
    X = load_module(os.path.join(repo, EXACT), "exact_census_v01")
    return E, X


# ------------------------------------------------------------------ the declared model, exact from the file
def xml_exact(path):
    """Exact stoichiometries per reaction and exact compartment sizes, from the XML text."""
    loc = lambda t: t.rsplit("}", 1)[-1]
    root = ET.parse(path).getroot()
    level = int(root.attrib.get("level", "2"))
    model = next(e for e in root if loc(e.tag) == "model")
    stoich, sizes, ia = {}, {}, set()
    for ch in model:
        tag = loc(ch.tag)
        if tag == "listOfCompartments":
            for c in ch:
                v = c.attrib.get("size", c.attrib.get("volume"))
                if v is not None:
                    sizes[c.attrib["id"]] = Fraction(v.strip())
        elif tag == "listOfInitialAssignments":
            ia |= {a.attrib.get("symbol") for a in ch}
        elif tag == "listOfReactions":
            for r in ch:
                d = {}
                for lst in r:
                    sign = {"listOfReactants": -1, "listOfProducts": 1}.get(loc(lst.tag))
                    if sign is None:
                        continue
                    for s in lst:
                        st = s.attrib.get("stoichiometry")
                        q = Fraction(st.strip()) if st is not None else Fraction(1)
                        d[s.attrib["species"]] = d.get(s.attrib["species"], Fraction(0)) + sign * q
                stoich[r.attrib["id"]] = d
    return stoich, sizes, ia, level


def load_declared(E, X, path, tmpdir):
    raw = open(path, "rb").read()
    new, st = X.rewrite_literals(raw)
    tmp = os.path.join(tmpdir, f"{os.getpid()}_{os.path.basename(path)}")
    with open(tmp, "wb") as f:
        f.write(new)
    try:
        md = E.load(tmp)
    finally:
        os.remove(tmp)
    vals, ia = X.xml_parameter_values(path)
    for key, s in vals.items():
        if key in ia or key not in md['values']:
            continue
        try:
            q = Fraction(s.strip())
        except ValueError:
            continue
        md['values'][key] = sp.Rational(q.numerator, q.denominator)
    E.fix_exponents(md)
    return md


def unknown_symbols(md):
    """The unknowns of the reaction-wise algebra, in the engine's order (as in algebra())."""
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk = [s for s in used if not md['kinds'][md['names'][s]] == "compartment"]
    unk += [x for x in states if x not in unk]
    return unk


def build_ode(E, md, path):
    """f_i for every dynamic species, exact. Returns (U, F, notes) with F a list of (species id, f_i)."""
    stoich, sizes, ia, level = xml_exact(path)
    notes = {}
    bad = []
    for r in md['rxns']:
        ex = stoich.get(r['id'], {})
        for sid, v in r['stoich'].items():
            if not float(ex.get(sid, 0)) == float(v):
                bad.append([r['id'], sid, str(ex.get(sid)), v])
    notes['stoich_mismatch'] = bad[:5]
    comp_subs = {}
    for cid in md['comps']:
        if cid in md['sym']:
            if cid in sizes and cid not in ia:
                q = sizes[cid]
            else:
                q = Fraction(str(md['values'].get(cid, 1.0)))
                notes.setdefault('compartment_value_from_engine', []).append(cid)
            comp_subs[md['sym'][cid]] = sp.Rational(q.numerator, q.denominator)
    U = unknown_symbols(md)
    F = []
    for sid in md['dyn']:
        terms = []
        for r in md['rxns']:
            n = stoich.get(r['id'], {}).get(sid, Fraction(0))
            if n:
                terms.append(sp.Rational(n.numerator, n.denominator) * r['expr'])
        F.append((sid, sp.Add(*terms).xreplace(comp_subs)))
    return U, F, notes


def nonrational_reason(f, U):
    Us = set(U)
    for p in f.atoms(sp.Pow):
        if p.free_symbols & Us and not (p.exp.is_Integer):
            return "non-integer power of an unknown"
    for g in f.atoms(sp.Function):
        if g.free_symbols & Us:
            return f"function {type(g).__name__} of an unknown"
    return "other"


def constraints(U, F):
    """Integer constraint rows (Hubert-Labahn). Returns homogeneity rows, dynamic rows, or a non-rational reason."""
    idx = {u: i for i, u in enumerate(U)}
    n = len(U)
    hom, dyn = [], []
    for sid, f in F:
        if f == 0:
            continue
        if not f.is_rational_function(*U):
            return None, None, nonrational_reason(f, U)
        g = sp.cancel(sp.together(f))
        if g == 0:
            continue
        num, den = sp.fraction(g)
        if not (num.is_polynomial(*U) and den.is_polynomial(*U)):
            return None, None, nonrational_reason(g, U)
        mn = sp.Poly(num, *U).monoms()
        mdn = sp.Poly(den, *U).monoms()
        for mons in (mn, mdn):
            b = mons[0]
            for m in mons[1:]:
                hom.append([m[j] - b[j] for j in range(n)])
        row = [mn[0][j] - mdn[0][j] for j in range(n)]
        dyn.append((sid, row))
    return hom, dyn, None


def kernel(rows, n):
    """Integer kernel lattice of an integer matrix, in row Hermite normal form (FLINT)."""
    uniq = sorted({tuple(r) for r in rows if any(r)})
    if not uniq:
        return flint.fmpz_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)]).hnf(), n
    K = flint.fmpz_mat([list(r) for r in uniq])
    rk = K.rank()
    H, T = K.transpose().hnf(transform=True)
    keep = [i for i in range(H.nrows()) if all(H[i, j] == 0 for j in range(H.ncols()))]
    if not keep:
        return None, 0
    B = flint.fmpz_mat([[T[i, j] for j in range(n)] for i in keep])
    KB = K * B.transpose()
    assert len(keep) == n - rk and all(KB[i, j] == 0 for i in range(KB.nrows()) for j in range(KB.ncols()))
    return B.hnf(), n - rk


def rows_of(M):
    return [[int(M[i, j]) for j in range(M.ncols())] for i in range(M.nrows())] if M is not None else []


def rank_of(rows):
    rows = [r for r in rows if any(r)]
    return flint.fmpz_mat(rows).rank() if rows else 0


def torus_basis(X, E, md, mode):
    """Exact integer basis of the reaction-wise algebra (columns of the FLINT nullspace), as rows."""
    S = X.exact_system(E, md, mode)
    N = S['N']
    uniq = sorted({X.int_row(d) for d in S['A'] if d})
    if not uniq:
        B = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
    else:
        M = flint.fmpz_mat([[0] * N for _ in uniq])
        for i, r in enumerate(uniq):
            for k, v in r:
                M[i, k] = v
        Xn, nul = M.nullspace()
        B = [[int(Xn[i, j]) for i in range(N)] for j in range(nul)]
    return S, B


def compare(U, md, hom, dyn, X, E, mode):
    n = len(U)
    S, BT = torus_basis(X, E, md, mode)
    names = S['names']
    prow = S['prow']
    idx = {u: i for i, u in enumerate(U)}
    if mode == "dynamic":
        rows = list(hom)
        for sid, r in dyn:
            r = list(r)
            r[idx[md['sym'][sid]]] -= 1
            rows.append(r)
        BTw = BT
    else:
        rows = list(hom)
        BTw = [v[:n] for v in BT]          # projection on the weights of the unknowns
    assert all(len(v) == n for v in BTw)
    BF, dimF = kernel(rows, n)
    BFr = rows_of(BF)
    dimT = rank_of(BTw)
    incl = all(all(sum(a * b for a, b in zip(r, v)) == 0 for r in rows) for v in BTw)
    pT = rank_of([[v[k] for k in prow] for v in BTw]) if prow else 0
    pF = rank_of([[v[k] for k in prow] for v in BFr]) if prow else 0
    rec = dict(dim_T=dimT, dim_F=dimF, inclusion=incl, equal=(incl and dimF == dimT), pdim_T=pT, pdim_F=pF,
               n_rows=len(rows))
    if not rec['equal']:
        extra, base, r0 = [], list(BTw), rank_of(BTw)
        for v in BFr:
            if rank_of(base + [v]) > r0:
                base.append(v); r0 += 1
                extra.append({names[k]: v[k] for k in range(n) if v[k]})
        moved_T = {k for v in BTw for k in range(n) if v[k]}
        moved_F = {k for v in BFr for k in range(n) if v[k]}
        rec['extra_directions'] = extra
        rec['moved_only_at_ODE_level'] = sorted(names[k] for k in moved_F - moved_T)
    if mode == "dynamic":
        rec['hnf_sha256'] = hashlib.sha256(json.dumps(BFr).encode()).hexdigest()
    return rec


def run_model(repo, fname, tmpdir):
    E, X = modules(repo)
    path = os.path.join(repo, CACHE, fname)
    t0 = time.time()
    md = load_declared(E, X, path, tmpdir)
    U, F, notes = build_ode(E, md, path)
    out = dict(file=fname, n_unknowns=len(U), n_species=len(F), notes=notes,
               uses_time=any(E.TIME in f.free_symbols for _, f in F))
    hom, dyn, why = constraints(U, F)
    if why:
        out.update(status="nonrational", reason=why, seconds=round(time.time() - t0, 2))
        return out
    out['zero_rhs_species'] = [sid for sid, f in F if f == 0]
    for mode in MODES:
        out[mode] = compare(U, md, hom, dyn, X, E, mode)
    out.update(status="ok", seconds=round(time.time() - t0, 2))
    return out


def _child(repo, fname, tmpdir, q):
    try:
        r = run_model(repo, fname, tmpdir)
    except Exception as e:
        r = dict(file=fname, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    q.put(json.dumps(r, default=str))


def run(a):
    rp = os.path.join(a.repo, RESULTS)
    if not sha_file(rp) == RESULTS_SHA:
        sys.exit("results hash mismatch")
    modules(a.repo)
    files = [json.loads(l)['file'] for l in open(rp) if json.loads(l)['status'] == "ok"]
    if a.only:
        files = [f for f in files if f in a.only.split(",")]
    done = {json.loads(l)['file'] for l in open(a.out)} if a.resume and os.path.exists(a.out) else set()
    todo = [f for f in files if f not in done]
    os.makedirs(a.tmp, exist_ok=True)
    ctx = mp.get_context("fork")
    active = []
    with open(a.out, "a") as fo:
        while todo or active:
            while todo and len(active) < a.jobs:
                f = todo.pop(0); q = ctx.Queue()
                p = ctx.Process(target=_child, args=(a.repo, f, a.tmp, q)); p.start()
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
                        p.kill(); line = json.dumps(dict(file=f, status="timeout", seconds=TIMEOUT))
                if line is None:
                    still.append((p, q, f, t0)); continue
                p.join(2)
                if p.is_alive():
                    p.kill()
                fo.write(line + "\n"); fo.flush()
                r = json.loads(line)
                print(f"{f} {r['status']} {r.get('seconds')}", flush=True)
            active = still
            time.sleep(0.05)


def summarize(a):
    R = [json.loads(l) for l in open(a.summarize)]
    L = []; P = L.append
    from collections import Counter
    P(f"models {len(R)}: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r['status'] for r in R).items())))
    P("non-rational reasons: " + str(dict(Counter(r.get('reason') for r in R if r['status'] == 'nonrational'))))
    for r in R:
        if r['status'] in ("error", "timeout"):
            P(f"  {r['file']}: {r['status']} {r.get('reason', '')}")
    ok = [r for r in R if r['status'] == "ok"]
    P(f"stoichiometry: exact value equals the engine's double in {sum(1 for r in ok if not r['notes']['stoich_mismatch'])} of {len(ok)} rational models")
    for mode in MODES:
        P(f"\n== {mode}")
        P(f"inclusion g_T in g_F holds in {sum(1 for r in ok if r[mode]['inclusion'])} of {len(ok)}")
        eq = [r for r in ok if r[mode]['equal']]
        P(f"g_T = g_F in {len(eq)} of {len(ok)} rational models")
        gaps = [r for r in ok if not r[mode]['equal']]
        P(f"gaps: {len(gaps)}")
        for r in gaps:
            x = r[mode]
            P(f"  {r['file']}: dim {x['dim_T']} -> {x['dim_F']}, parameter-acting {x['pdim_T']} -> {x['pdim_F']}; "
              f"moved only at ODE level: {x.get('moved_only_at_ODE_level')}")
            for d in x.get('extra_directions', [])[:3]:
                P(f"     extra direction: {d}")
    secs = sorted(r.get('seconds') or 0 for r in R if r['status'] in ("ok", "nonrational"))
    if secs:
        P(f"\nseconds: median {secs[len(secs)//2]}, max {secs[-1]}, total {round(sum(secs), 1)}")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if a.summary_out:
        open(a.summary_out, "w").write(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--out"); ap.add_argument("--only")
    ap.add_argument("--resume", action="store_true"); ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_ode_scaling"))
    ap.add_argument("--summarize"); ap.add_argument("--summary-out")
    a = ap.parse_args()
    if a.summarize:
        summarize(a)
    elif a.out:
        run(a)
    else:
        ap.error("--out or --summarize required")
