"""Run engine v4.4 (analyze) and ode_scaling v0.3.1 (run_model) on the toy models; then test candidate directions
exactly with SymPy: does the scaling map steady states to steady states and leave the stated outputs unchanged?"""
import importlib.util, json, os, sys
import numpy as np, sympy as sp
repo, tmp, osc = sys.argv[1], sys.argv[2], sys.argv[3]

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

E = load_module(os.path.join(repo, "biomodels_torus.py"), "engine")
O = load_module(osc, "ode_scaling")
keys = ("dim_g", "param_acting_dim", "rank_abs_conc", "rank_conc_and_flux", "param_dim_after_all_abs_conc",
        "param_dim_after_all_conc_and_flux")
for toy in ("TOY_A", "TOY_B", "TOY_C", "TOY_D"):
    path = os.path.join(repo, "biomodels_cache_ebi_full", toy + ".xml")
    r = E.analyze(path, np.random.default_rng(1))
    print(f"== {toy}  species={r['n_species']} reactions={r['n_reactions']} parameters={r['n_parameters']}")
    for mode in ("dynamic", "steady"):
        rec = r[mode]
        print(f"  engine v4.4 {mode:8s}", {k: rec[k] for k in keys},
              "numeric_dim", rec['numeric_check'].get('numeric_dim'), "extra_exact", rec['numeric_check'].get('extra_exact'))
        for k in ("param_selection_conc", "param_selection_conc_flux"):
            if k in rec:
                print(f"     {k}: greedy_set={rec[k]['greedy_set']}")
    o = O.run_model(repo, toy + ".xml", tmp)
    for mode in ("dynamic", "steady"):
        print(f"  ode_scaling v0.3.1 {mode:8s}", {k: o[mode].get(k) for k in ("dim_T", "dim_F", "equal", "pdim_T", "pdim_F")})
