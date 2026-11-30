#!/usr/bin/env python3
"""
bm2b_strikepy.py — TORUS-BM2-B: compare TORUS scaling-symmetry predictions with StrikePy (FISPO) verdicts.
See BM2B_SPEC.md. TORUS runs under this interpreter; StrikePy runs in a separate Python 3.11 process.

Usage:
  python3 bm2b_strikepy.py --engine biomodels_torus.py --cache cache_all --strikepy StrikePy/StrikePy \
      --models 3 4 5 ... --out bm2b_out [--py311 python3.11] [--jobs 2] [--timeout 600]
"""
import argparse, concurrent.futures as cf, importlib.util, json, re, subprocess, time
from pathlib import Path

import numpy as np
import sympy as sp

OPTIONS = """import sympy as sym
from math import inf
modelname = '{model}'
checkObser = 1
maxLietime = 60
nnzDerU = [inf]
nnzDerW = [inf]
prev_ident_pars = []
"""


def load_engine(path):
    spec = importlib.util.spec_from_file_location("torus_engine", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def safe(name, prefix, taken):
    s = prefix + re.sub(r"[^0-9A-Za-z_]", "_", name)
    base, k = s, 1
    while s in taken:
        k += 1; s = f"{base}_{k}"
    taken.add(s)
    return s


def translate(bt, path):
    md = bt.load(path); bt.fix_exponents(md)
    if any(bt.TIME in r['expr'].free_symbols for r in md['rxns']):
        raise ValueError("explicit time dependence")
    alg = bt.algebra(md, "dynamic")
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    kinds = {s: md['kinds'][md['names'][s]] for s in used}
    params = [s for s in used if kinds[s] in ("parameter", "local", "boundary")]
    comps = {s: md['values'][md['names'][s]] for s in used if kinds[s] == "compartment"}
    taken, names = set(), {}
    for sid in md['dyn']:
        names[md['sym'][sid]] = safe(sid, "x_", taken)
    for s in params:
        names[s] = safe(md['names'][s], "p_", taken)
    cnames = {sid: safe(sid, "c_", taken) for sid in md['dyn']}
    rename = {s: sp.Symbol(n) for s, n in names.items()}
    csub = {s: sp.nsimplify(v, rational=True) for s, v in comps.items()}
    f = []
    for sid in md['dyn']:
        sp_ = md['species'][sid]
        V = 1 if sp_.getHasOnlySubstanceUnits() else md['values'][sp_.getCompartment()]
        rhs = sp.Add(*[r['stoich'].get(sid, 0) * r['expr'] for r in md['rxns'] if r['stoich'].get(sid, 0)])
        f.append((rhs / sp.nsimplify(V, rational=True)).xreplace(csub).xreplace(rename))
    return md, alg, params, names, cnames, f


def predictions(bt, md, alg, params, names, cnames):
    G = alg['G']
    def support(Gx):
        if Gx.shape[1] == 0:
            return set(), set()
        tol = 1e-9 * max(np.abs(Gx).max(), 1e-300)
        prm = {names[s] for s in params if np.abs(Gx[alg['idx'][alg['wv'][s]], :]).max() > tol}
        st = {sid for sid in md['dyn'] if np.abs(Gx[alg['idx'][alg['wv'][md['sym'][sid]]], :]).max() > tol}
        return prm, st
    p_rel, st_rel = support(G)
    conc, _ = bt.candidates(md, alg)
    if conc and G.shape[1]:
        N, _ = bt.nullspace(np.vstack(list(conc.values())))
        Gs = G @ N
    else:
        Gs = G
    p_abs, _ = support(Gs)
    return dict(
        S_rel=dict(params=sorted(p_rel | {cnames[s] for s in st_rel}), states=sorted(names[md['sym'][s]] for s in st_rel)),
        S_abs=dict(params=sorted(p_abs), states=[]))


def write_model(sp_dir, model, md, params, names, cnames, f, scenario):
    xs = [names[md['sym'][sid]] for sid in md['dyn']]
    ps = [names[s] for s in params] + ([cnames[sid] for sid in md['dyn']] if scenario == "S_rel" else [])
    lines = ["from sympy import *"]
    lines += [f"{n} = Symbol('{n}')" for n in xs + ps]
    lines.append("x = [" + ", ".join(f"[{n}]" for n in xs) + "]")
    if scenario == "S_rel":
        lines.append("h = [" + ", ".join(f"{cnames[sid]}*{names[md['sym'][sid]]}" for sid in md['dyn']) + "]")
    else:
        lines.append("h = [" + ", ".join(xs) + "]")
    lines += ["u = []", "w = []", "p = [" + ", ".join(f"[{n}]" for n in ps) + "]"]
    lines.append("f = [" + ", ".join(f"[{sp.sstr(e)}]" for e in f) + "]")
    lines.append("variables_locales = locals().copy()")
    (Path(sp_dir) / "models" / f"{model}.py").write_text("\n".join(lines) + "\n")
    (Path(sp_dir) / "custom_options" / f"opt_{model}.py").write_text(OPTIONS.format(model=model))


LISTS = {"identifiable": r"These parameters are identifiable:\s*\n\s*\[(.*?)\]",
         "unidentifiable": r"These parameters are unidentifiable:\s*\n\s*\[(.*?)\]",
         "observable": r"These states are observable[^\n]*:\s*\n\s*\[(.*?)\]",
         "unobservable": r"These states are unobservable[^\n]*:\s*\n\s*\[(.*?)\]",
         "measured": r"These states are directly measured:\s*\n\s*\[(.*?)\]"}


def parse(out, all_params, all_states):
    res = {}
    for k, pat in LISTS.items():
        m = re.findall(pat, out, flags=re.S)
        res[k] = sorted({t.strip() for t in m[-1].split(",") if t.strip()}) if m else []
    if "All its parameters are structurally identifiable" in out or "Fully Input-State-Parameter Observable" in out:
        res['identifiable'] = sorted(all_params)
    if "Fully Input-State-Parameter Observable" in out:
        res['observable'] = sorted(all_states)
    res['complete'] = ("structurally unidentifiable" in out or "structurally identifiable" in out
                       or "Fully Input-State-Parameter Observable" in out)
    res['more_lie_needed'] = "More Lie derivatives would be needed" in out
    return res


def run_one(args, mid, scenario):
    bt = load_engine(args.engine)
    path = Path(args.cache) / f"{mid}.xml"
    rec = dict(model=mid, scenario=scenario)
    try:
        md, alg, params, names, cnames, f = translate(bt, path)
    except Exception as e:
        rec.update(status="translation_failed", reason=f"{type(e).__name__}: {e}"[:200]); return rec
    pred = predictions(bt, md, alg, params, names, cnames)[scenario]
    model = f"bm2b_{mid}_{scenario}"
    write_model(args.strikepy, model, md, params, names, cnames, f, scenario)
    all_params = [names[s] for s in params] + ([cnames[s] for s in md['dyn']] if scenario == "S_rel" else [])
    all_states = [names[md['sym'][s]] for s in md['dyn']]
    t0 = time.time()
    try:
        p = subprocess.run([args.py311, "-c", f"from strike_goldd import strike_goldd; strike_goldd('opt_{model}')"],
                           cwd=args.strikepy, capture_output=True, text=True, timeout=args.timeout)
        out = p.stdout + "\n" + p.stderr
        status = "ok" if p.returncode == 0 else f"exit {p.returncode}"
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        status = "timeout"
    sp_res = parse(out, all_params, all_states)
    ident, unident = set(sp_res['identifiable']), set(sp_res['unidentifiable'])
    obs = set(sp_res['observable']) | set(sp_res['measured'])
    rec.update(status=status, seconds=round(time.time() - t0, 1), n_params=len(all_params), n_states=len(all_states),
               torus_pred_params=pred['params'], torus_pred_states=pred['states'], strikepy=sp_res,
               contradictions_params=sorted(set(pred['params']) & ident),
               contradictions_states=sorted(set(pred['states']) & obs),
               strikepy_unident_not_predicted=sorted(unident - set(pred['params'])),
               stdout_tail=out[-1500:])
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True); ap.add_argument("--cache", required=True)
    ap.add_argument("--strikepy", required=True); ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", default="bm2b_out"); ap.add_argument("--py311", default="python3.11")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    jl = out / "bm2b_results.jsonl"
    done = set()
    if jl.exists():
        for line in jl.read_text().splitlines():
            r = json.loads(line); done.add((r['model'], r['scenario']))
    tasks = [(m if (m.startswith("BIOMD") or not m.isdigit()) else f"BIOMD{int(m):010d}", s) for m in a.models for s in ("S_rel", "S_abs")]
    tasks = [t for t in tasks if t not in done]
    with cf.ProcessPoolExecutor(max_workers=a.jobs) as ex:
        futs = {ex.submit(run_one, a, mid, s): (mid, s) for mid, s in tasks}
        for fu in cf.as_completed(futs):
            mid, s = futs[fu]
            try:
                r = fu.result()
            except Exception as e:
                r = dict(model=mid, scenario=s, status="runner_error", reason=f"{type(e).__name__}: {e}"[:200])
            with jl.open("a") as fh:
                fh.write(json.dumps(r, default=str) + "\n")
            print(f"{mid} {s}: {r.get('status')} {r.get('seconds', '')}s | pred {len(r.get('torus_pred_params', []))} "
                  f"| SP unident {len((r.get('strikepy') or {}).get('unidentifiable', []))} ident {len((r.get('strikepy') or {}).get('identifiable', []))} "
                  f"complete {(r.get('strikepy') or {}).get('complete')} | contradictions {r.get('contradictions_params')} {r.get('contradictions_states')}",
                  flush=True)


if __name__ == "__main__":
    main()
