#!/usr/bin/env python3
"""qualify.py — qualification of the production aggregation (specification v0.2, section 8). usage: qualify.py OUT_DIR
Parts: (1) inventory builder on the frozen files; (2) exact ranks on every endpoint block of the wrapper v0.3 run of record and the two
input-building payloads, and the empty-domain values; (3) the synthetic population against the hand-derived expectations (with
erratum E1); (4) input mutations; (5) output mutations. It writes results; decide.py applies the criterion."""
import copy, hashlib, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from aggregate import aggregate                                         # noqa: E402
from agg_ranks import projected_ranks                                   # noqa: E402
from check_output import check, cells, invariants                       # noqa: E402
import inventory as INV                                                 # noqa: E402

AGG = os.path.dirname(HERE)
U = "/mnt/user-data/uploads/github.pathway"
FILES = {"expectations": (f"{AGG}/AGGREGATION_EXPECTATIONS_v1.json", "70756d8b2ff823cd27287cfee3b1831adce76e591cacf5b81b9c6fc62635eeec"),
         "erratum": (f"{AGG}/AGGREGATION_EXPECTATIONS_v1_ERRATUM_E1.json", "482e8b58ff1ed972a27d0c591bbcd28f46c6b2477a422342c3a726cdad5226ec"),
         "syn_inventory": (f"{AGG}/synthetic_v1/SYNTHETIC_INVENTORY_v1.json", "7f323222897771f5b07fdc84a8308c0b07fc55e7e8ebe5bf31e4e0bf507e4cdc"),
         "syn_records": (f"{AGG}/synthetic_v1/SYNTHETIC_RECORDS_v1.jsonl", "b0024520d331c8c4b6f496816b54509a5054b57ad83b715f08bd410e1b8d1c89"),
         "run_of_record": ("/home/claude/semver/cohort_wrapper_v0.3/qualification_run/acceptance_results.json", "96848931620ac03feebb68c563a5599238beb908d91a03436c9dcfa4b3181746"),
         "noia": (f"{AGG}/NOIA_PAYLOADS_v1.json", "72fc1ed8768b9500f3dc9742c0082538540ede48110f7cd1f5c026d3be77eaec")}
INVPATHS = dict(tsv=f"{U}/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1/COHORT_SOURCE_INVENTORY_v0.2.tsv",
                populations=f"{U}/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1/COHORT_POPULATIONS_v0.2.json",
                item3="/home/claude/torus_repro/torus/torus_paper/review_2026-12-01/ode_scaling_results.jsonl",
                hist_bm3=f"{U}/bm3_sijl/sijl_results.tsv", hist_bm2b=f"{U}/bm2b_sijl/sijl_results.tsv",
                **{"run_v4.3": f"{U}/lie/runs/ebi_user_full_v43/torus_results.jsonl", "run_v4.5": f"{U}/lie/runs/ebi_user_full_v45/torus_results.jsonl"})
J = lambda o: json.dumps(o, sort_keys=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def _get(d, path):
    for k in path:
        d = d[k]
    return d


def _set(d, path, v):
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = v


def _matches(r, m):
    for k, v in m.items():
        if k == "engine":
            if r.get("engine", {}).get("name") != v:
                return False
        elif r.get(k) != v:
            return False
    return True


def _stem(f):
    """model name of a case file: the hand values of the expectations are per model, for every SBML level of its file"""
    for suf in ("_L3V1", "_L2V4"):
        if f.endswith(suf):
            return f[:-len(suf)]
    return f


def apply_input(inv, recs, ops):
    inv, recs = copy.deepcopy(inv), copy.deepcopy(recs)
    for op in ops:
        if op["op"] == "inv_set":
            _set(inv, op["path"], op["value"]); continue
        hit = [i for i, r in enumerate(recs) if _matches(r, op["match"])]
        if not hit:
            raise ValueError(f"mutation op matches no record: {op}")
        if op["op"] == "remove":
            recs = [r for i, r in enumerate(recs) if i not in hit]
        elif op["op"] == "set":
            for i in hit:
                _set(recs[i], op["path"], copy.deepcopy(op["value"]))
        elif op["op"] == "copy_set":
            r = copy.deepcopy(recs[hit[0]]); _set(r, op["path"], copy.deepcopy(op["value"])); recs.append(r)
        elif op["op"] == "set_from":
            src = [r for r in recs if _matches(r, op["source"])][0]
            for i in hit:
                _set(recs[i], op["path"], copy.deepcopy(_get(src, op["path"])))
        elif op["op"] == "duplicate":
            recs.append(copy.deepcopy(recs[hit[0]]))
        else:
            raise ValueError(op)
    return inv, recs


def apply_output(o, m):
    o = copy.deepcopy(o)
    if m["op"] == "set":
        _set(o, m["path"], copy.deepcopy(m["value"]))
    elif m["op"] == "delete":
        del _get(o, m["path"][:-1])[m["path"][-1]]
    elif m["op"] == "add":
        _set(o, m["path"], _get(o, m["path"]) + m["value"])
    else:
        raise ValueError(m)
    return o


def main(out):
    os.makedirs(out, exist_ok=True)
    t0 = time.time(); res = dict(started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    res["inputs"] = {k: dict(path=p, sha256=sha(p), frozen=h, ok=sha(p) == h) for k, (p, h) in FILES.items()}
    if not all(v["ok"] for v in res["inputs"].values()):
        json.dump(res, open(f"{out}/qualification_results.json", "w"), indent=1); sys.exit("an input is not the frozen file")
    X = json.load(open(FILES["expectations"][0])); E = json.load(open(FILES["erratum"][0]))

    # (1) inventory
    inv = INV.build(INVPATHS); got = INV.counts(inv)
    want = dict(X["inventory"]); orig = {}
    for c in E["corrections"]:
        orig[c["key"]] = J(got.get(c["key"])) == J(want[c["key"]])
        want[c["key"]] = c["corrected_value"]
    for a in E["additions"]:
        want[a["key"]] = a["value"]
    res["inventory"] = dict(compared=len(want), mismatches=[k for k in want if J(got.get(k)) != J(want[k])], counts=got,
                            original_typed_cells=orig, unexpected_keys=sorted(set(got) - set(want)))
    json.dump(inv, open(f"{out}/COHORT_INVENTORY_built.json", "w"), indent=1, sort_keys=True)

    # (2) exact ranks
    RUN = json.load(open(FILES["run_of_record"][0])); NOIA = json.load(open(FILES["noia"][0]))["outputs"]
    sections = {"endpoint_acceptance": RUN["endpoint_acceptance"]["outputs"], "targeted": RUN["targeted"]["outputs"],
                "corrective": RUN["corrective"]["outputs"], "input_building": NOIA}
    rk = dict(blocks={}, compared={}, mismatches=[], empty_domain={}, empty_domain_missing=[], empty_domain_unlisted={})
    hand = X["ranks"]["empty_domain"]
    for sec, outs in sections.items():
        rk["blocks"][sec] = len(outs); rk["compared"][sec] = 0
        for key, o in outs.items():
            r = list(projected_ranks(o["g"], o["coordinates"]))
            if o["status"] == "no admissible configuration":
                e, f, c = key.split("|")
                stem = _stem(f)
                hk = next((h for h in hand if h == stem or h == f"{stem}|{c}"), None)
                if hk is None:
                    rk["empty_domain_unlisted"][f"{sec}|{key}"] = r
                else:
                    rk["empty_domain"][f"{sec}|{key}"] = dict(hand=hand[hk], computed=r, ok=r == hand[hk])
                continue
            rk["compared"][sec] += 1
            want_r = [o["regimes"]["O-alg/O-rel"]["pi_common"]["g"], o["regimes"]["O-abs"]["pi_common"]["g"]]
            if r != want_r:
                rk["mismatches"].append(dict(section=sec, key=key, computed=r, record=want_r))
    seen = {_stem(k.split("|")[2]) for k in rk["empty_domain"]} | {f"{_stem(k.split('|')[2])}|{k.split('|')[3]}" for k in rk["empty_domain"]}
    rk["empty_domain_missing"] = [h for h in hand if h not in seen]
    res["ranks"] = rk

    # (3) synthetic population
    sinv = json.load(open(FILES["syn_inventory"][0])); srec = [json.loads(l) for l in open(FILES["syn_records"][0])]
    base = aggregate(sinv, srec)
    json.dump(base, open(f"{out}/SYNTHETIC_AGGREGATION_OUTPUT.json", "w"), indent=1, ensure_ascii=False, sort_keys=True)
    res["synthetic"] = dict(accepted=base["validation"]["accepted"], cells=len(X["synthetic"]["cells"]),
                            per_model_rows=sum(len(v) for v in X["synthetic"]["per_model"].values()), problems=check(base, X))

    # (4) input mutations
    res["input_mutations"] = []
    for m in X["input_mutations"]:
        ex = m["expect"]; row = dict(id=m["id"], what=m["what"], expected=({"refused": ex["refused"]} if "refused" in ex else {"accepted": True}))
        try:
            mi, mr = apply_input(sinv, srec, m["ops"])
            o = aggregate(mi, mr)
        except Exception as err:                                        # a crash is a failure, recorded
            row.update(ok=False, observed=f"exception: {type(err).__name__}: {err}"); res["input_mutations"].append(row); continue
        v = o["validation"]
        if "refused" in ex:
            row["observed"] = dict(accepted=v["accepted"], classes=v.get("refused_classes"), problems=v.get("problems", [])[:4])
            row["ok"] = (not v["accepted"]) and v.get("refused_classes") == [ex["refused"]]
        else:
            bad = []
            for c in ex.get("cells", []):
                try:
                    g = _get(o, c["path"])
                except (KeyError, TypeError):
                    g = "<absent>"
                if J(g) != J(c["value"]):
                    bad.append(dict(path=c["path"], expected=c["value"], got=g))
            ident = None
            if ex.get("output_identical"):
                ident = J(o) == J(base)
            inv_probs = invariants(o) if v["accepted"] else ["refused"]
            row["observed"] = dict(accepted=v["accepted"], cell_mismatches=bad, output_identical=ident, invariant_problems=inv_probs[:4])
            row["ok"] = v["accepted"] and not bad and (ident is not False) and not inv_probs
        res["input_mutations"].append(row)

    # (5) output mutations
    res["output_mutations"] = []
    for m in X["output_mutations"]:
        mo = apply_output(base, m)
        c_probs = cells(mo, X); i_probs = invariants(mo)
        res["output_mutations"].append(dict(id=m["id"], what=m["what"], rejected=bool(c_probs or i_probs),
                                            caught_by_cells=len(c_probs), caught_by_invariants_or_structure=[p.split(":")[0] for p in i_probs][:6]))
    res["unmutated_output_passes"] = check(base, X) == []
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(f"{out}/qualification_results.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(dict(inventory_mismatches=res["inventory"]["mismatches"], ranks={k: len(v) if isinstance(v, (list, dict)) else v for k, v in rk.items()},
                          synthetic_problems=len(res["synthetic"]["problems"]), input_ok=sum(r["ok"] for r in res["input_mutations"]),
                          output_rejected=sum(r["rejected"] for r in res["output_mutations"]), unmutated=res["unmutated_output_passes"], seconds=res["seconds"])))


if __name__ == "__main__":
    main(sys.argv[1])
