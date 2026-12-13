#!/usr/bin/env python3
"""build_case_table.py — the cohort case table for Layer 3 (driver specification v1, section 4, with erratum E1). Frozen data only:
the dry-run symbol maps, BM3 predictions.json, the populations record and the inventory. It reads no Julia source and runs nothing.
usage: build_case_table.py --bindings B_PROD --out CASES.json --maps DIR"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROLE_RULE = {"state": "states", "global parameter": "parameters", "species value used as a parameter (boundaryCondition)": "parameters",
             "species value used as a parameter (constant)": "parameters", "local parameter": "parameters", "observation gain of species": "gains"}
SCEN = re.compile(r"_(S_abs|S_rel|S_panel)(_local)?\.jl$")


class CaseError(Exception):
    pass


def convert_map(entry):
    """dry-run entry -> harness map {states, parameters, gains}: [sid, julia name] pairs; local parameter r|p -> r::p"""
    for k in ("ambiguous", "many_to_one"):
        if entry.get(k):
            raise CaseError(f"{k} entries")
    for k in ("missing", "unrecognised"):
        if entry.get(k):
            raise CaseError(f"{k} entries")
    out = {"states": [], "parameters": [], "gains": []}
    for j, (role, sid) in sorted(entry["bound"].items()):
        if role not in ROLE_RULE:
            raise CaseError(f"unknown role {role!r} for {j}")
        if role == "local parameter":
            if sid.count("|") != 1:
                raise CaseError(f"local parameter {sid!r}")
            sid = sid.replace("|", "::")
        out[ROLE_RULE[role]].append([sid, j])
    names = [j for v in out.values() for _, j in v]
    if len(names) != len(set(names)):
        raise CaseError("a Julia name bound twice")
    for role, v in out.items():
        sids = [s for s, _ in v]
        if len(sids) != len(set(sids)):
            raise CaseError(f"an SBML symbol bound twice in {role}")
    return out


def scenario_of(path):
    m = SCEN.search(os.path.basename(path))
    if not m:
        raise CaseError(f"no scenario in {path}")
    return m.group(1)


def panel_of(pred, model):
    m = pred.get(f"{model}|meta")
    if not m or "panel" not in m:
        raise CaseError(f"no panel for {model}")
    return list(m["panel"])


def local_original(path, populations):
    """erratum E1, section 2: a local copy takes its original's map, if the frozen populations record says the block is identical"""
    b = os.path.basename(path)
    ident = (populations.get("julia", {}).get("bm2b", {}).get("local863_model_block_identical_to_frozen") or {}).get(b)
    if ident is not True:
        raise CaseError(f"{path}: model block not recorded as identical to its original")
    return path.replace("local863/", "").replace("_local.jl", ".jl")


def build(inv, dryrun, populations, pred_bm3):
    cases, maps = {}, {}
    for p, ci in sorted(inv["comparator"].items()):
        if ci["role"] == "runner":
            continue
        src = p
        if ci["role"] == "local_copy":
            src = local_original(p, populations)
        entry = dryrun["files"].get(src)
        if entry is None:
            raise CaseError(f"no dry-run entry for {src}")
        mname = p.replace("/", "__") + ".map.json"
        maps[mname] = convert_map(entry)
        model = entry["sbml"][:-4]; sc = scenario_of(p)
        case = dict(file=p, intended=p, map=mname, model=model, scenario=sc, map_source=src)
        if sc == "S_panel":
            if ci["family"] != "BM3":
                raise CaseError(f"S_panel outside BM3: {p}")
            case["panel"] = panel_of(pred_bm3, model)
        cases[p] = case
    return cases, maps


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bindings", required=True); ap.add_argument("--out", required=True); ap.add_argument("--maps", required=True)
    A = ap.parse_args()
    import drv_components as dc
    from cohort_driver import Driver
    D = Driver(A.bindings); F = D.B["files"]
    probs = dc.verify_bindings(D.B, roles=["symbol_maps", "inventory_populations", "predictions_BM3"])
    if probs:
        sys.exit(f"bindings: {probs}")
    cases, maps = build(D.inv, json.load(open(F["symbol_maps"]["path"])), json.load(open(F["inventory_populations"]["path"])),
                        json.load(open(F["predictions_BM3"]["path"])))
    os.makedirs(A.maps, exist_ok=True)
    for n, m in maps.items():
        json.dump(m, open(os.path.join(A.maps, n), "w"), indent=1, sort_keys=True)
    json.dump(dict(label="cohort case table (build_case_table.py)", cases=cases), open(A.out, "w"), indent=1, sort_keys=True)
    print(json.dumps(dict(cases=len(cases), maps=len(maps), local_from_original=sum(1 for c in cases.values() if c["map_source"] != c["file"]))))


if __name__ == "__main__":
    main()
