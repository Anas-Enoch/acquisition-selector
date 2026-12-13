#!/usr/bin/env python3
"""qualify_driver_S1.py — supplement S1 to the driver qualification (DRIVER_QUALIFICATION_SUPPLEMENT_S1.md).
usage: qualify_driver_S1.py RUN_DIR OUT_JSON      (RUN_DIR is read only; OUT_JSON must lie outside it)"""
import ast, hashlib, json, multiprocessing as mp, os, sys

S1 = os.path.dirname(os.path.abspath(__file__)); DV = os.path.join(os.path.dirname(os.path.dirname(S1)), "driver_v1"); SETUP = f"{DV}/qsetup"; IMPL = os.path.join(os.path.dirname(S1), "impl")
BQ = f"{DV}/B_QUAL_E2.json"; BP = f"{DV}/B_PROD_TEMPLATE.json"
HARNESS_MAN = "/home/claude/semver/v3/HARNESS_v3.sha256"
RESULTS_V3 = ("/home/claude/semver/v3/results/results_v3.json", "9254103a1da9be12e29c1ac7dce5b53c1cbf29dd252b68993f29bbcd0b7c49e7")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
J = lambda o: json.dumps(o, sort_keys=True)
jround = lambda o: json.loads(json.dumps(o, default=str))
L3B = ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H")

B = json.load(open(BQ)); FB = B["files"]
rel = lambda p: p if p.startswith("/") else os.path.join(SETUP, p)
for r_ in ("harness_sv_core", "harness_run_qualification_v3", "engine_v45", "case_table", "extraction_FIXTURE", "inventory"):
    if sha(rel(FB[r_]["path"])) != FB[r_]["sha256"]:
        sys.exit(f"{r_}: hash differs from the bindings")
sys.path.insert(0, os.path.dirname(FB["harness_sv_core"]["path"]))
import numpy as np, sympy as sp                                         # noqa: E402
import sv_core as sv, sv_contract as sc, sv_export as sx               # noqa: E402

E45 = sv.load_engine(FB["engine_v45"]["path"], FB["engine_v45"]["sha256"], "s1_engine_v45")
INV = json.load(open(rel(FB["inventory"]["path"]))); CASES = json.load(open(rel(FB["case_table"]["path"])))["cases"]
NS = dict(sv=sv, sc=sc, sx=sx, sp=sp, np=np, hashlib=hashlib)
for node in ast.parse(open(FB["harness_run_qualification_v3"]["path"]).read()).body:
    if (isinstance(node, ast.FunctionDef) and node.name in ("numeric", "eval_case")) or \
            (isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) == "JULIA_BLOCKS"):
        exec(compile(ast.Module(body=[node], type_ignores=[]), "run_qualification_v3.py", "exec"), NS)
assert {"numeric", "eval_case", "JULIA_BLOCKS"} <= set(NS)
ENV, RECS = sx.read_extraction(rel(FB["extraction_FIXTURE"]["path"]))
OFREC = bool(ENV) and ENV.get("julia") != "EMULATED" and ENV.get("script_sha256") == INV["extraction_script_sha256"] and ENV.get("active_project") not in (None, "none")


def direct_l3(path):
    """specification §4, comparator: arguments written again from its text"""
    case = CASES[path]; ci = INV["comparator"][path]; D = B["dirs"]
    rec = RECS.get(os.path.basename(case["file"])) if OFREC else None
    def F(name):
        if name == case["model"] + "_L2V4.xml":
            return os.path.join(rel(D["models"]), case["model"] + "_L2V4.xml")
        if name == case["map"]:
            return os.path.join(rel(D["maps"]), name)
        return os.path.join(rel(D["comparator_sources"]), name)
    NS.update(EXP={"julia_cases": {path: case}}, F=F, SHA={case["intended"]: ci.get("intended_sha256", ci["sha256"])},
              JREC=({case["file"]: rec} if rec else {}), JENV=(ENV if OFREC else None), E=E45)
    out = jround(NS["eval_case"](path))
    return dict(role=ci["role"], extraction=rec, L3={b: out[b] for b in L3B}, domain_flag=bool(out.get("L3-E flags")), layer3_detail=out)


def in_child(fn, *a):
    ctx = mp.get_context("fork"); r_, w_ = ctx.Pipe(duplex=False)
    def t():
        try:
            w_.send(("ok", fn(*a)))
        except BaseException as e:
            w_.send(("err", f"{type(e).__name__}: {e}"))
    p = ctx.Process(target=t); p.start(); w_.close(); res = r_.recv(); p.join()
    return res


def main(RUN, OUTJ):
    RUN = os.path.abspath(RUN); OUTJ = os.path.abspath(OUTJ)
    assert not OUTJ.startswith(RUN + os.sep), "S1 writes nothing in the run directory"
    watch = [f"{RUN}/qualification_results.json", f"{RUN}/DRIVER_QUALIFICATION_DECISION.json", f"{RUN}/run_of_record.log"]
    h0 = {p: sha(p) for p in watch if os.path.exists(p)}
    R = dict(run_dir=RUN, watched_before=h0, inputs={"results_v3": dict(sha256=sha(RESULTS_V3[0]), ok=sha(RESULTS_V3[0]) == RESULTS_V3[1])})
    main_recs = {}
    for l in open(f"{RUN}/store_main/records/C.jsonl"):
        r = json.loads(l)["record"]
        if r["kind"] == "comparator":
            main_recs[r["path"]] = r
    v3 = json.load(open(RESULTS_V3[0]))["layer3"]
    a, b = [], []
    for path, r in sorted(main_recs.items()):
        if INV["comparator"][path]["role"] == "runner":
            continue
        tag, v = in_child(direct_l3, path)
        a.append(dict(path=path, call=tag, equal=tag == "ok" and J(v) == J(r["payload"]), error=None if tag == "ok" else v))
        cid = path.split("/", 1)[1]; want = {k: x for k, x in v3[cid].items() if k not in ("expected", "matrix")}
        b.append(dict(path=path, case=cid, equal=J(jround(want)) == J(r["payload"]["layer3_detail"])))
    R["S1-a"] = dict(cases=a, equal=sum(x["equal"] for x in a), of=len(a), ok=len(a) == 14 and all(x["equal"] for x in a))
    R["S1-b"] = dict(cases=b, equal=sum(x["equal"] for x in b), of=len(b), ok=len(b) == 14 and all(x["equal"] for x in b))
    rp = [p for p, c in INV["comparator"].items() if c["role"] == "runner"][0]; rr = main_recs[rp]
    src = os.path.join(B["dirs"]["runner_sources"], os.path.basename(rp))
    hm = [l.split()[0] for l in open(HARNESS_MAN) if l.strip().endswith("julia/extract_models.jl")]
    R["S1-c"] = dict(payload=rr["payload"], record_sha256=rr["sha256"], source_sha256=sha(src), harness_manifest=hm,
                     ok=rr["payload"] == dict(role="runner", extraction=None, L3=None, domain_flag=False) and rr["sha256"] == sha(src) and hm == [rr["sha256"]])
    sys.path.insert(0, IMPL); cwd = os.getcwd(); os.chdir(SETUP)
    from cohort_driver import Driver
    order = {}
    for name, bp in (("production", BP), ("qualification", BQ)):
        C = Driver(bp).plan("C")
        for kind in ("l1g", "comparator"):
            seq = [t[2] for t in C if t[0] == kind]
            order[f"{name}:{kind}"] = dict(n=len(seq), byte_order=seq == sorted(seq, key=lambda s: s.encode("utf-8")),
                                           grouped=[t[0] for t in C] == sorted([t[0] for t in C], key=lambda k: 0 if k == "l1g" else 1))
    os.chdir(cwd)
    R["S1-d"] = dict(order=order, ok=all(v["byte_order"] and v["grouped"] for v in order.values()) and order["production:comparator"]["n"] == 495)
    dups = {}; nlines = 0; stores = 0
    for st in sorted(os.listdir(RUN)):
        rd = f"{RUN}/{st}/records"
        if not os.path.isdir(rd):
            continue
        stores += 1
        for f in sorted(os.listdir(rd)):
            seen = {}
            for i, l in enumerate(open(f"{rd}/{f}"), 1):
                if not l.strip():
                    continue
                nlines += 1
                try:
                    r = json.loads(l)["record"]
                except ValueError:
                    continue
                k = J([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")])
                if k in seen:
                    dups.setdefault(f"{st}/{f}", []).append([k, seen[k], i])
                seen[k] = i
    R["S1-e"] = dict(stores=stores, lines=nlines, duplicates=dups, ok=not dups and stores > 0)
    R["watched_after"] = {p: sha(p) for p in watch if os.path.exists(p)}
    R["run_unchanged"] = R["watched_after"] == h0
    dp = f"{RUN}/DRIVER_QUALIFICATION_DECISION.json"
    R["decision_of_record"] = json.load(open(dp))["decision"] if os.path.exists(dp) else None
    R["all_ok"] = R["inputs"]["results_v3"]["ok"] and R["run_unchanged"] and all(R[k]["ok"] for k in ("S1-a", "S1-b", "S1-c", "S1-d", "S1-e"))
    R["frozen_criterion_met"] = R["decision_of_record"] == "PASS" and R["all_ok"]
    json.dump(R, open(OUTJ, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: R[k]["ok"] for k in ("S1-a", "S1-b", "S1-c", "S1-d", "S1-e")}), "run_unchanged", R["run_unchanged"],
          "decision_of_record", R["decision_of_record"], "frozen_criterion_met", R["frozen_criterion_met"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
