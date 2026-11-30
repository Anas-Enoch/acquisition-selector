#!/usr/bin/env python3
"""
bm2b_sijl.py — TORUS-BM2-B with StructuralIdentifiability.jl (amendment 1 to BM2B_SPEC.md).

  generate:  python3 bm2b_sijl.py generate --engine biomodels_torus.py --cache cache_all --models 3 4 ... --out bm2b_sijl
             writes one Julia file per (model, scenario), run_bm2b.jl, manifest.txt and predictions.json
  compare:   python3 bm2b_sijl.py compare --out bm2b_sijl --results sijl_results.tsv
             writes bm2b_comparison.json and prints the H1/H2/H3 summary

The translation (states, parameters, ODE, scenarios) and the TORUS predictions are those of bm2b_strikepy.py.
StructuralIdentifiability.jl needs rational right-hand sides; non-rational models are recorded as excluded.
"""
import argparse, importlib.util, json, sys
from pathlib import Path

import sympy as sp
from sympy.printing.str import StrPrinter

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


class JuliaPrinter(StrPrinter):
    def _print_Rational(self, e):
        return f"({e.p}//{e.q})"

    def _print_Integer(self, e):
        return str(e.p)

    def _print_Pow(self, e, rational=False):
        b, x = e.as_base_exp()
        return f"({self._print(b)})^({self._print(x)})"


def jl(expr):
    return JuliaPrinter().doprint(expr)


def generate(a):
    bt = load(a.engine, "torus_engine")
    sp2 = load(HERE / "bm2b_strikepy.py", "bm2b_strikepy")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    manifest, preds = [], {}
    for m in a.models:
        mid = m if (m.startswith("BIOMD") or not m.isdigit()) else f"BIOMD{int(m):010d}"
        try:
            md, alg, params, names, cnames, f = sp2.translate(bt, Path(a.cache) / f"{mid}.xml")
        except Exception as e:
            preds[mid] = dict(excluded=f"translation failed: {e}"[:200]); continue
        f = [sp.nsimplify(e, rational=True) for e in f]
        syms = set().union(*[e.free_symbols for e in f]) if f else set()
        if not all(e.is_rational_function(*syms) for e in f):
            preds[mid] = dict(excluded="non-rational right-hand side"); continue
        xs = [names[md['sym'][sid]] for sid in md['dyn']]
        tsub = {sp.Symbol(n): sp.Symbol(f"{n}(t)") for n in xs}
        rhs = [jl(e.xreplace(tsub)) for e in f]
        pr = sp2.predictions(bt, md, alg, params, names, cnames)
        for scen in ("S_rel", "S_abs"):
            if scen == "S_rel":
                outs = [f"y{i + 1}(t) = {cnames[sid]} * {xs[i]}(t)" for i, sid in enumerate(md['dyn'])]
                allp = [names[s] for s in params] + [cnames[s] for s in md['dyn']]
            else:
                outs = [f"y{i + 1}(t) = {xs[i]}(t)" for i in range(len(xs))]
                allp = [names[s] for s in params]
            body = ",\n    ".join([f"{x}'(t) = {r}" for x, r in zip(xs, rhs)] + outs)
            tag = f"{mid}\t{scen}"
            code = f"""ode = @ODEmodel(
    {body}
)
t0 = time()
res = assess_identifiability(ode)
open(OUTFILE, "a") do io
    for (k, v) in res
        println(io, "{tag}\\t", k, "\\t", v)
    end
    println(io, "{tag}\\t__seconds__\\t", round(time() - t0, digits=1))
end
"""
            fn = f"{mid}_{scen}.jl"
            (out / fn).write_text(code); manifest.append(fn)
            preds[f"{mid}|{scen}"] = dict(pred_params=pr[scen]['params'], pred_states=pr[scen]['states'],
                                          all_params=allp, all_states=xs)
    (out / "manifest.txt").write_text("\n".join(manifest) + "\n")
    (out / "predictions.json").write_text(json.dumps(preds, indent=1))
    (out / "run_bm2b.jl").write_text("""using StructuralIdentifiability
const OUTFILE = "sijl_results.tsv"
for f in readlines("manifest.txt")
    isempty(f) && continue
    println("== ", f); flush(stdout)
    try
        include(f)
    catch e
        open(OUTFILE, "a") do io
            println(io, replace(f, ".jl" => ""), "\\t__error__\\t", first(sprint(showerror, e), 300))
        end
    end
end
println("ALL DONE")
""")
    print(f"{len(manifest)} Julia files; excluded: " + json.dumps({k: v['excluded'] for k, v in preds.items() if 'excluded' in v}))


def compare(a):
    out = Path(a.out)
    preds = json.loads((out / "predictions.json").read_text())
    verdict, secs, errors = {}, {}, {}
    for line in Path(a.results).read_text().splitlines():
        parts = line.split("\t")
        if len(parts) >= 3 and parts[1] == "__error__":
            mid, scen = parts[0].rsplit("_S_", 1); errors[f"{mid}|S_{scen}"] = parts[2]; continue
        if len(parts) != 4:
            continue
        key = f"{parts[0]}|{parts[1]}"
        if parts[2] == "__seconds__":
            secs[key] = float(parts[3]); continue
        name = parts[2].replace("(t)", "").strip()
        verdict.setdefault(key, {})[name] = parts[3].strip().lstrip(":")
    rows, totals = {}, dict(runs=0, contradictions=0, pred=0, sijl_non=0, covered=0)
    for key, p in preds.items():
        if 'excluded' in p:
            rows[key] = dict(excluded=p['excluded']); continue
        v = verdict.get(key)
        if v is None:
            rows[key] = dict(status="no result", error=errors.get(key)); continue
        non = {k for k, s in v.items() if s == "nonidentifiable"}
        ident = {k for k, s in v.items() if s in ("globally", "locally")}
        contra = sorted((set(p['pred_params']) | set(p['pred_states'])) & ident)
        sijl_non_p = non & set(p['all_params'])
        rows[key] = dict(status="ok", seconds=secs.get(key), torus_pred=sorted(set(p['pred_params']) | set(p['pred_states'])),
                         sijl_nonidentifiable=sorted(non), contradictions=contra,
                         sijl_param_non_not_predicted=sorted(sijl_non_p - set(p['pred_params'])),
                         completeness_params=(len(sijl_non_p & set(p['pred_params'])) / len(sijl_non_p)) if sijl_non_p else None)
        totals['runs'] += 1; totals['contradictions'] += len(contra); totals['pred'] += len(p['pred_params'])
        totals['sijl_non'] += len(sijl_non_p); totals['covered'] += len(sijl_non_p & set(p['pred_params']))
    (out / "bm2b_comparison.json").write_text(json.dumps(dict(totals=totals, runs=rows), indent=1))
    print(json.dumps(totals, indent=1))
    for k, r in rows.items():
        if r.get('status') == "ok" and (r['contradictions'] or r['sijl_param_non_not_predicted']):
            print(k, "contradictions:", r['contradictions'], "| SI.jl-nonidentifiable params not predicted:", r['sijl_param_non_not_predicted'])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate"); g.add_argument("--engine", required=True); g.add_argument("--cache", required=True)
    g.add_argument("--models", nargs="+", required=True); g.add_argument("--out", default="bm2b_sijl")
    c = sub.add_parser("compare"); c.add_argument("--out", default="bm2b_sijl"); c.add_argument("--results", required=True)
    a = ap.parse_args()
    generate(a) if a.cmd == "generate" else compare(a)
    sys.exit(0)
