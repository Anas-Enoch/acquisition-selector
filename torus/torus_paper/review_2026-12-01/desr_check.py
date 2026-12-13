#!/usr/bin/env python3
"""Cross-check of ode_scaling.py (dynamic regime) with desr, Tanburn's implementation of Hubert-Labahn.
Both compute the maximal scaling lattice of the same ODE right-hand sides; the check is equality of the lattices
(identical FLINT Hermite normal forms). desr is given f_i/x_i for every species with f_i != 0 (Hubert-Labahn with
time weight 0) plus time itself when it occurs, which forces its weight to 0.
usage: python3 desr_check.py --repo REPO --desr DESR_DIR --scaling OUT_OF_ODE_SCALING.jsonl --out OUT.jsonl"""
import argparse, json, multiprocessing as mp, os, sys, time
import flint, sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ode_scaling as O

TIMEOUT = 120


def check(repo, desr_dir, fname, tmpdir):
    sys.path.insert(0, desr_dir)
    import ode_system as D
    E, X = O.modules(repo)
    path = os.path.join(repo, O.CACHE, fname)
    md = O.load_declared(E, X, path, tmpdir)
    U, F, _ = O.build_ode(E, md, path)
    hom, dyn, why = O.constraints(U, F)
    if why:
        return dict(file=fname, status="nonrational")
    idx = {u: i for i, u in enumerate(U)}
    rows = list(hom)
    for sid, r in dyn:
        r = list(r); r[idx[md['sym'][sid]]] -= 1; rows.append(r)
    mine, dim = O.kernel(rows, len(U))
    exprs = [f / md['sym'][sid] for sid, f in F if not f == 0]
    variables = list(U)
    uses_t = any(E.TIME in f.free_symbols for _, f in F)
    if uses_t:
        exprs.append(E.TIME); variables.append(E.TIME)
    t0 = time.time()
    M = D.maximal_scaling_matrix(exprs, variables=variables)
    secs = round(time.time() - t0, 2)
    R = [[int(M[i, j]) for j in range(M.shape[1])] for i in range(M.shape[0])]
    if uses_t:
        assert all(r[-1] == 0 for r in R)
        R = [r[:-1] for r in R]
    R = [r for r in R if any(r)]
    theirs = flint.fmpz_mat(R).hnf() if R else None
    same = (dim == 0 and not R) or (theirs is not None and mine is not None and theirs == mine)
    return dict(file=fname, status="ok", dim_mine=dim, dim_desr=len(R), same_lattice=bool(same), desr_seconds=secs)


def _child(repo, desr_dir, f, tmpdir, q):
    try:
        r = check(repo, desr_dir, f, tmpdir)
    except Exception as e:
        r = dict(file=f, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    q.put(json.dumps(r))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--desr", required=True)
    ap.add_argument("--scaling", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_desr_check"))
    a = ap.parse_args()
    files = [json.loads(l)['file'] for l in open(a.scaling) if json.loads(l)['status'] == "ok"]
    done = {json.loads(l)['file'] for l in open(a.out)} if os.path.exists(a.out) else set()
    todo = [f for f in files if f not in done]
    os.makedirs(a.tmp, exist_ok=True)
    ctx = mp.get_context("fork"); active = []
    with open(a.out, "a") as fo:
        while todo or active:
            while todo and len(active) < a.jobs:
                f = todo.pop(0); q = ctx.Queue()
                p = ctx.Process(target=_child, args=(a.repo, a.desr, f, a.tmp, q)); p.start()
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
                            line = json.dumps(dict(file=f, status="error", reason=f"exit {p.exitcode}"))
                    elif time.time() - t0 > TIMEOUT:
                        p.kill(); line = json.dumps(dict(file=f, status="timeout"))
                if line is None:
                    still.append((p, q, f, t0)); continue
                p.join(2)
                if p.is_alive():
                    p.kill()
                fo.write(line + "\n"); fo.flush()
            active = still
            time.sleep(0.05)
