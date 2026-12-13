#!/usr/bin/env python3
"""regress_c1.py — regression test of correction C1 against the qualified aggregation v1 (C1/AGGREGATION_v1_CORRECTION_C1.md, section 3).
usage: regress_c1.py OUT_DIR. Reads only frozen files; writes C1_REGRESSION_RESULTS.json and C1_DECISION.json."""
import copy, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from aggregate import aggregate                                                     # noqa: E402  (corrected code)
from check_output import check, cells, invariants                                   # noqa: E402
import inventory as INV                                                             # noqa: E402
import qualify as Q                                                                 # noqa: E402  (v1 driver functions, unchanged)
AGG = os.path.dirname(HERE)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
J = lambda o: json.dumps(o, sort_keys=True)
FROZEN = {"v1_output": (f"{AGG}/qualification_run/SYNTHETIC_AGGREGATION_OUTPUT.json", "17132b7400f06c96f14af40570cb8f2f05a867f3e481f48e93eaf08a2a624793"),
          "v1_results": (f"{AGG}/qualification_run/qualification_results.json", "27b6313f798ca9777717b657e42046bff07b10a1aaf408cd5b4f62ca71787c1a"),
          "declared": (f"{AGG}/C1/C1_DECLARED.json", "281d7316438c954e5cc09c13e14ae7125f39827ca889d1bf92e8a84f4965d0bb")}


def paths_diff(a, b, pre=()):
    """every path at which a and b differ: added, removed or changed leaves"""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append(("added", list(pre) + [k]))
            elif k not in b:
                out.append(("removed", list(pre) + [k]))
            else:
                out += paths_diff(a[k], b[k], pre + (k,))
    elif J(a) != J(b):
        out.append(("changed", list(pre)))
    return out


def apply_ops(inv, recs, ops):
    plain = [o for o in ops if o["op"] != "delete_key"]
    inv, recs = Q.apply_input(inv, recs, plain) if plain else (copy.deepcopy(inv), copy.deepcopy(recs))
    for o in ops:
        if o["op"] == "delete_key":
            hit = [r for r in recs if Q._matches(r, o["match"])]
            assert hit, o
            for r in hit:
                d = r
                for k in o["path"][:-1]:
                    d = d[k]
                del d[o["path"][-1]]
    return inv, recs


def main(out):
    os.makedirs(out, exist_ok=True)
    res = dict(inputs={k: dict(sha256=sha(p), ok=sha(p) == h) for k, (p, h) in FROZEN.items()})
    res["inputs"].update({k: dict(sha256=sha(p), ok=sha(p) == h) for k, (p, h) in Q.FILES.items()})
    D = json.load(open(FROZEN["declared"][0])); X = json.load(open(Q.FILES["expectations"][0]))
    v1o = json.load(open(FROZEN["v1_output"][0])); v1r = json.load(open(FROZEN["v1_results"][0]))
    sinv = json.load(open(Q.FILES["syn_inventory"][0])); srec = [json.loads(l) for l in open(Q.FILES["syn_records"][0])]
    base = aggregate(sinv, srec)
    json.dump(base, open(f"{out}/SYNTHETIC_AGGREGATION_OUTPUT_C1.json", "w"), indent=1, ensure_ascii=False, sort_keys=True)
    # 1. differences
    diff = paths_diff(v1o, base)
    want = [("added", p) for p in D["added_paths"]]
    vals_ok = all(Q._get(base, p) == D["r1_label"] for p in D["added_paths"])
    res["differences"] = dict(found=diff, declared=want, exactly_declared=sorted(map(J, diff)) == sorted(map(J, want)) and vals_ok)
    # 2. check with the amended cells
    XA = copy.deepcopy(X)
    am = {J(c["path"]): c["value"] for c in D["amended_cells"]}
    for c in XA["synthetic"]["cells"]:
        if J(c["path"]) in am:
            c["value"] = am[J(c["path"])]
    res["check"] = check(base, XA)
    # 3. input mutations: same outcome as v1
    v1im = {m["id"]: m for m in v1r["input_mutations"]}; rows = []
    for m in X["input_mutations"]:
        mi, mr = Q.apply_input(sinv, srec, m["ops"]); o = aggregate(mi, mr); v = o["validation"]; ex = m["expect"]
        if "refused" in ex:
            ok = (not v["accepted"]) and v.get("refused_classes") == [ex["refused"]] and v1im[m["id"]]["observed"]["classes"] == v.get("refused_classes")
        else:
            bad = [c["path"] for c in ex.get("cells", []) if J(Q._get(o, c["path"])) != J(c["value"])]
            ident = (J(o) == J(base)) if ex.get("output_identical") else None
            ok = v["accepted"] and not bad and ident is not False and not invariants(o)
        rows.append(dict(id=m["id"], ok=ok, v1_ok=v1im[m["id"]]["ok"]))
    res["input_mutations"] = rows
    # 4. output mutations, plus OM-C1
    om = [dict(id=m["id"], rejected=bool(cells(Q.apply_output(base, m), XA) or invariants(Q.apply_output(base, m)))) for m in X["output_mutations"]]
    mc = D["output_mutation_added"]; mo = Q.apply_output(base, mc)
    om.append(dict(id=mc["id"], rejected=bool(invariants(mo)), by=[p for p in invariants(mo) if p.startswith("I8")]))
    res["output_mutations"] = om; res["unmutated_passes"] = check(base, XA) == []
    # 5. controls
    ctl = []
    for k in D["controls"]:
        mi, mr = apply_ops(sinv, srec, k["ops"]); o = aggregate(mi, mr)
        acc = o["validation"]["accepted"]
        bad = [dict(path=c["path"], expected=c["value"], got=(Q._get(o, c["path"]) if acc else None)) for c in k["expect"]["cells"]
               if not acc or J(Q._get(o, c["path"])) != J(c["value"])]
        inv_p = invariants(o) if acc else ["refused"]
        ctl.append(dict(id=k["id"], accepted=acc, cell_mismatches=bad, invariant_problems=inv_p, ok=acc and not bad and not inv_p))
    res["controls"] = ctl
    # 6. error accounting
    got = INV.historical_error_accounting(Q.INVPATHS)
    res["historical_error_accounting"] = dict(got=got, ok=J(got) == J(D["historical_error_accounting"]))
    # 7. inventory counts and ranks with the corrected code
    inv = INV.build(Q.INVPATHS); c = INV.counts(inv)
    res["inventory_counts_as_v1"] = J(c) == J(v1r["inventory"]["counts"])
    res["ranks_as_v1"] = "agg_ranks.py unchanged: " + str(sha(f"{HERE}/agg_ranks.py") == sha(f"{AGG}/impl/agg_ranks.py"))
    crit = [("inputs frozen", all(v["ok"] for v in res["inputs"].values())),
            ("differences exactly as declared", res["differences"]["exactly_declared"]),
            ("check with amended cells: no problem", res["check"] == []),
            ("input mutations as in v1", all(r["ok"] and r["v1_ok"] for r in rows) and len(rows) == 19),
            ("output mutations and OM-C1 rejected; unmutated passes", all(r["rejected"] for r in om) and len(om) == 13 and res["unmutated_passes"]),
            ("controls K1-K4 as typed", all(k["ok"] for k in ctl) and len(ctl) == 4),
            ("historical error accounting as typed", res["historical_error_accounting"]["ok"]),
            ("inventory counts as v1", res["inventory_counts_as_v1"]),
            ("ranks code unchanged", res["ranks_as_v1"].endswith("True"))]
    dec = dict(decision="PASS" if all(v for _, v in crit) else "FAIL", criteria=[dict(criterion=a, met=b) for a, b in crit])
    json.dump(res, open(f"{out}/C1_REGRESSION_RESULTS.json", "w"), indent=1, ensure_ascii=False)
    json.dump(dec, open(f"{out}/C1_DECISION.json", "w"), indent=1)
    print(dec["decision"], [c["criterion"] for c in dec["criteria"] if not c["met"]])


if __name__ == "__main__":
    main(sys.argv[1])
