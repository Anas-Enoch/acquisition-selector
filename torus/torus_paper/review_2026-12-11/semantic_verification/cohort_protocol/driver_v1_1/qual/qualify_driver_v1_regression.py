#!/usr/bin/env python3
"""qualify_driver.py — integrated driver–aggregator qualification (driver specification v1, section 9; errata E1, E2).
usage: qualify_driver.py OUT_DIR

The driver is run only through its command line, with the setup directory as working directory (B_QUAL_E2.json holds the setup
paths relative to it). Direct calls are made here with this script's own loading code (plain imports and its own extraction of the
frozen e3_hash), each in a forked process, and never through the driver's modules. Mocks are labelled MOCK and touch no component
file. Results go to qualification_results.json; decide_driver.py applies the criterion."""
import ast, copy, hashlib, importlib, importlib.util, json, multiprocessing as mp, os, shutil, subprocess, sys, tempfile, time

Q = os.path.dirname(os.path.abspath(__file__)); DV = os.path.join(os.path.dirname(os.path.dirname(Q)), "driver_v1"); IMPL = os.path.join(os.path.dirname(Q), "impl"); SETUP = f"{DV}/qsetup"
PY = "/home/claude/semver/venv/bin/python"; SV = "/home/claude/semver"
BQ = f"{DV}/B_QUAL_E2.json"; BP = f"{DV}/B_PROD_TEMPLATE.json"
FROZEN = {"expectations": (f"{SETUP}/QUAL_EXPECTATIONS_DRIVER_v1.json", "8d9da42be7b60e44574828299b810a16395ca6db19b53835155ec95878e7f7f3"), "erratum_E1": (f"{DV}/QUAL_EXPECTATIONS_DRIVER_v1_ERRATUM_E1.json", "1fee2967ad2a300f85b56e2463fd98442fc528c9b96390e5d2859efab8335905"),
          "bindings_qual": (BQ, "fc6104c5ae3a1b474e4fe0337219e6f3ea567de36cce7894485642dda781befa"),
          "wrapper_run_of_record": (f"{SV}/cohort_wrapper_v0.3/qualification_run/acceptance_results.json", "96848931620ac03feebb68c563a5599238beb908d91a03436c9dcfa4b3181746"),
          "results_v3": (f"{SV}/v3/results/results_v3.json", "9254103a1da9be12e29c1ac7dce5b53c1cbf29dd252b68993f29bbcd0b7c49e7"),
          "dryrun_maps": ("/mnt/user-data/uploads/github.pathway/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1/SYMBOL_MAPS_DRYRUN_v0.2.json", "09fda7872b86b8ae02f2baf4c5089aabd17072a6508e2660284b956765a42de5"),
          "populations": ("/mnt/user-data/uploads/github.pathway/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1/COHORT_POPULATIONS_v0.2.json", "7d64f424b948b73e159226206f7a209726f52f5463376aaeab5762096009c506")}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
J = lambda o: json.dumps(o, sort_keys=True)
jround = lambda o: json.loads(json.dumps(o, default=str))
OUTC = ("value_scaled", "band_rounding_value_scaled", "band_rounding_term_scaled", "term_scaled_only", "outside_qualified_regime", "not_formed",
        "reference_disagreement", "discrepancy")


def drv(*args, env=None):
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    if env:
        e.update(env)
    p = subprocess.run([PY, "-I", "-B", f"{IMPL}/cohort_driver.py", *args], cwd=SETUP, capture_output=True, text=True, env=e)
    try:
        out = json.loads(p.stdout) if p.stdout.strip() else None
    except ValueError:
        out = p.stdout[-2000:]
    return p.returncode, out, p.stderr[-2000:]


def records(store, pas=None):
    out = {}
    for f in sorted(os.listdir(f"{store}/records")) if os.path.isdir(f"{store}/records") else []:
        if pas and f != f"{pas}.jsonl":
            continue
        for l in open(f"{store}/records/{f}"):
            if l.strip():
                r = json.loads(l)["record"]; out[J([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")])] = r
    return out


def claims(store, pas):
    """claim lines, with the key re-serialised in this script's form J so that it compares with records()"""
    p = f"{store}/claims/{pas}.jsonl"
    return [dict(c, key=J(json.loads(c["key"]))) for c in (json.loads(l) for l in open(p))] if os.path.exists(p) else []


# ------------------------------------------------------------------------------------------ independent loading (direct calls)
B = json.load(open(BQ)); FB = B["files"]
rel = lambda p: p if p.startswith("/") else os.path.join(SETUP, p)
for d in (os.path.dirname(FB["harness_sv_core"]["path"]), os.path.dirname(FB["wrapper_cw_endpoint"]["path"])):
    sys.path.insert(0, d)
import sympy as sp                                                       # noqa: E402
import sv_core as sv, sv_contract as sc, sv_scan as sg                   # noqa: E402
import cw_endpoint as ce                                                 # noqa: E402


def _m(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


ENG = {k: sv.load_engine(FB[r]["path"], FB[r]["sha256"], f"q_engine_{k.replace('.', '')}") for k, r in B["engines"].items()}
X = _m(FB["exact_census"]["path"], "q_exact"); XR = _m(FB["reader_x"]["path"], "q_reader"); O = _m(FB["item3_code"]["path"], "q_item3")
E3NS = dict(sp=sp, hashlib=hashlib, json=json, O=O)
for node in ast.parse(open(FB["wrapper_cw_accept"]["path"]).read()).body:
    if isinstance(node, ast.FunctionDef) and node.name in ("int_rows", "e3_hash"):
        exec(compile(ast.Module(body=[node], type_ignores=[]), "cw_accept.py", "exec"), E3NS)
TABLE = json.load(open(FB["reason_table"]["path"]))["engine_reason_class"]
INV = json.load(open(rel(FB["inventory"]["path"])))
SNAP = rel(B["dirs"]["snapshot"])
SAVED = {k: {json.loads(l)["file"]: json.loads(l) for l in open(rel(FB[k]["path"]))} for k in ("saved_census", "saved_v43", "saved_v45")}
ITEM3 = {json.loads(l)["file"]: json.loads(l) for l in open(rel(FB["item3_results"]["path"]))}


def in_child(fn, *a):
    ctx = mp.get_context("fork"); r_, w_ = ctx.Pipe(duplex=False)
    def t():
        try:
            w_.send(("ok", fn(*a)))
        except BaseException as e:
            w_.send(("err", f"{type(e).__name__}: {e}"))
    p = ctx.Process(target=t); p.start(); w_.close(); res = r_.recv(); p.join()
    return res


def direct_endpoint(eng, f, c):
    return jround(ce.endpoint(ENG[eng], X, f"{SNAP}/{f}", c))


def _md(eng, f):
    E = ENG[eng]; info = sv.sbml_info(f"{SNAP}/{f}"); md = E.load(f"{SNAP}/{f}"); E.fix_exponents(md); return E, info, md


def direct_steady(eng, f, c):
    E, info, md = _md(eng, f); return jround(sc.l2c(E, X, md, info, mode="steady", variant=c))


def direct_manifest(eng, f):
    E, info, md = _md(eng, f); rows = sc.manifest(info, md); s = sc.manifest_summary(rows)
    return dict(CONFORMING=s.get("CONFORMING", 0), UNDOCUMENTED=s.get("UNDOCUMENTED", 0), INCONSISTENT=s.get("INCONSISTENT", 0), domain_flags=[], rows=jround(rows))


class _Q:
    def __init__(self):
        self.m = []

    def put(self, x):
        self.m.append(x)


class _A:
    def wait(self, *a):
        return True


def direct_rerun(eng, f):
    E = ENG[eng]; q = _Q()
    if eng == "v4.5":
        E._worker(f"{SNAP}/{f}", B["seed"], q, _A()); return [m for m in q.m if m.get("type") == "result"][0]["record"]
    E._worker(f"{SNAP}/{f}", B["seed"], q); return q.m[0]


def direct_exact(eng, f):
    E, info, md = _md(eng, f); S = X.exact_system(E, md, "dynamic"); G = sc._nullspace(S["A"], S["N"]); return E3NS["e3_hash"](G, S["N"])


E2A = ("dim_g", "param_acting_dim", "n_constraints", "rank_abs_conc", "rank_conc_and_flux", "param_dim_after_all_abs_conc", "param_dim_after_all_conc_and_flux")


def levels(eng, f, rerun, e3h):
    """the E-level table of the specification, written again here"""
    saved = SAVED["saved_census" if eng == "v4.3" else "saved_v45"].get(f); m = INV["models"][f]
    pan = lambda d: (d.get("abs_panel_theoremA"), (d.get("param_selection_conc") or {}).get("greedy_set"), (d.get("param_selection_conc_flux") or {}).get("greedy_set"))
    out = {"E1": "PASS" if sha(f"{SNAP}/{f}") == saved["sha256"] else "FAIL"}
    same_i = rerun.get("status") == "ok" and all((saved[md] or {}).get(k) == (rerun[md] or {}).get(k) for md in ("dynamic", "steady") for k in E2A)
    same_p = rerun.get("status") == "ok" and all(pan(saved[md]) == pan(rerun[md]) for md in ("dynamic", "steady"))
    out["E2a"] = "PASS" if same_i else "FAIL"; out["E2b"] = "PASS" if same_p else "FAIL"
    out["E3"] = ("PASS" if e3h == (ITEM3.get(f) or {}).get("dynamic", {}).get("hnf_sha256") else "FAIL") if m["e3_applicable"] else "NOT APPLICABLE"
    return out


def direct_layer1(eng, f):
    wd = tempfile.mkdtemp(prefix="q_l1_"); r = jround(sv.run_layer1(ENG[eng], f"{SNAP}/{f}", wd, xreader=XR))
    return r, bool(sv.sbml_info(f"{SNAP}/{f}")["ia"])


def blocks_again(r, has_ia):
    """the Layer 1 transcription rule of specification section 4, written again here from its text"""
    K = {"L1-C": 3.0, "L1-D": 2874.9}; out = {}
    for b in ("L1-A", "L1-B", "L1-C", "L1-D", "L1-E", "L1-F"):
        v = r["blocks"].get(b, "PARTIAL"); oc = dict.fromkeys(OUTC, 0); kap = None; n = nf = 0
        st = (r.get("stat") or {}).get(b)
        if b in ("L1-B", "L1-C", "L1-D") and st and v != "NOT APPLICABLE":
            T = [st["T~R1"], st["T~R2"]]; cn = (r.get("cancellation") or {}).get(b, {})
            ok = T[0]["ok"] + T[1]["ok"]; rnd = (r.get("rounding_labels") or {}).get(b, 0)
            tso = sum(cn.get(p, {}).get("term_scale_only", 0) for p in ("T~R1", "T~R2"))
            over = b in K and any((cn.get(p, {}).get("max_kappa") or 0) > K[b] for p in ("T~R1", "T~R2"))
            oc["discrepancy"] = T[0]["bad"] + T[1]["bad"]; oc["not_formed"] = T[0]["skipped"] + T[1]["skipped"]
            oc["reference_disagreement"] = st["R1~R2"]["bad"] + st["R1~R2"]["band"]
            oc["band_rounding_term_scaled"] = min(rnd, tso); oc["band_rounding_value_scaled"] = rnd - min(rnd, tso)
            oc["outside_qualified_regime" if over else "term_scaled_only"] = tso - min(rnd, tso); oc["value_scaled"] = ok - max(rnd, tso)
            kk = [d["max_kappa"] for d in cn.values() if d.get("max_kappa") is not None]; kap = max(kk) if kk else None
            n = r.get("n_points") or 0; fp = r.get("finite_points") or {}; nf = n - min(fp.values()) if len(fp) == 2 else n
        elif b == "L1-A":
            n = r.get("n_points") or 0; rb = r.get("readback_failed") or {}; nf = max(rb.values()) if len(rb) == 2 else n
        out[b] = dict(verdict=v, outcomes=oc, largest_kappa=kap, configs_tested=n, configs_not_formed=nf)
    out["L1-H"] = dict(verdict="PARTIAL" if has_ia else "NOT APPLICABLE", outcomes=dict.fromkeys(OUTC, 0), largest_kappa=None, configs_tested=0, configs_not_formed=0)
    return out


def direct_l1g(f):
    found = sg.scan(f"{SNAP}/{f}"); out = {}
    for s_, role in B["status_sources"].items():
        rec = SAVED[role].get(f) or {}
        out[s_] = sg.verdict(found, sg.engine_class(rec.get("status", "absent"), rec.get("reason"), TABLE), None)
    return out


# ------------------------------------------------------------------------------------------------------------- main
def main(OUT):
    OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True); t0 = time.time()
    X_ = json.load(open(FROZEN["expectations"][0])); EE = json.load(open(FROZEN["erratum_E1"][0]))
    R = dict(started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), inputs={k: dict(sha256=sha(p), frozen=h, ok=(h is None or sha(p) == h)) for k, (p, h) in FROZEN.items()})
    main_s = f"{OUT}/store_main"

    # Q1
    rc, o, _ = drv("verify", "--bindings", BQ)
    alt = json.load(open(BQ)); alt["files"]["engine_v43"]["sha256"] = "0" * 64; altp = f"{OUT}/B_ALTERED.json"; json.dump(alt, open(altp, "w"), indent=1)
    rc2, o2, _ = drv("verify", "--bindings", altp); rc3, o3, _ = drv("run", "--bindings", altp, "--pass", "A", "--out", f"{OUT}/store_refused")
    R["Q1"] = dict(true_rc=rc, true_ok=(o or {}).get("ok"), altered_rc=rc2, altered_problems=(o2 or {}).get("problems"), run_refused_rc=rc3, run_refused=o3,
                   ok=rc == 0 and (o or {}).get("ok") is True and rc2 == 2 and any("engine_v43" in p for p in (o2 or {}).get("problems", [])) and rc3 == 2
                   and not os.path.exists(f"{OUT}/store_refused/records"))

    # Q2
    sys.path.insert(0, IMPL); from cohort_driver import Driver
    Dp = Driver(BP); T = {p: Dp.plan(p) for p in "ABCD"}
    cnt = dict(A=len(T["A"]), B=len(T["B"]), C_l1g=sum(1 for t in T["C"] if t[0] == "l1g"), C_comparator=sum(1 for t in T["C"] if t[0] == "comparator"), D=len(T["D"]))
    w = X_["q2"]; f579 = "BIOMD0000000579.xml"
    order_ok = all([t[2] for t in T[p]] == sorted([t[2] for t in T[p]], key=lambda s: s.encode()) for p in "ABD") and \
        [t[2] for t in T["C"] if t[0] == "l1g"] == sorted([t[2] for t in T["C"] if t[0] == "l1g"], key=lambda s: s.encode())
    R["Q2"] = dict(counts=cnt, biomd579={p: any(t[2] == f579 for t in T[p]) for p in "ABD"},
                   biomd12_in_C=all(any(t[2] == x for t in T["C"]) for x in w["biomd12_in_C"]), byte_order=order_ok,
                   biomd12_historical={x: Dp.inv["comparator"][x]["historical_record"] for x in w["biomd12_in_C"]})
    R["Q2"]["ok"] = cnt == {k: w[k] for k in cnt} and R["Q2"]["biomd579"] == {"A": True, "B": True, "D": False} and R["Q2"]["biomd12_in_C"] and order_ok
    del Dp

    # Q3: passes A–D on QINV
    runs = {}
    for p in "ABCD":
        t1 = time.time(); rc, o, err = drv("run", "--bindings", BQ, "--pass", p, "--out", main_s); runs[p] = dict(rc=rc, out=o, seconds=round(time.time() - t1, 1), err=err[-300:])
    RECS = records(main_s); byp = {p: records(main_s, p) for p in "ABCD"}
    wc = X_["q3"]["records"]
    got_c = dict(A=len(byp["A"]), B=len(byp["B"]), C_l1g=sum(1 for r in byp["C"].values() if r["kind"] == "l1g"),
                 C_comparator=sum(1 for r in byp["C"].values() if r["kind"] == "comparator"), D=len(byp["D"]))
    notc = [k for k, r in RECS.items() if r["execution"]["status"] != "completed"]
    mism = []; n_direct = 0
    for k, r in RECS.items():
        kind = r["kind"]; eng = (r.get("engine") or {}).get("name"); f = r.get("file"); c = r.get("contract"); p_ = r["payload"]
        if kind == "endpoint":
            tag, v = in_child(direct_endpoint, eng, f, c); same = tag == "ok" and J(v) == J(p_)
        elif kind == "steady":
            tag, v = in_child(direct_steady, eng, f, c); same = tag == "ok" and J(v) == J(p_)
        elif kind == "manifest":
            tag, v = in_child(direct_manifest, eng, f); same = tag == "ok" and J(v) == J(p_)
        elif kind == "layer1":
            tag, v = in_child(direct_layer1, eng, f)
            same = tag == "ok" and J(v[0]) == J(p_["harness"]) and J(blocks_again(v[0], v[1])) == J(p_["blocks"])
        elif kind == "reconstruction":
            t_, rr = in_child(direct_rerun, eng, f); t2, h = in_child(direct_exact, eng, f)
            same = t_ == "ok" and t2 == "ok" and J(levels(eng, f, rr, h)) == J({x: p_[x] for x in ("E1", "E2a", "E2b", "E3")}) \
                and p_["detail"]["E3"]["computed"] == h
        elif kind == "l1g":
            tag, v = in_child(direct_l1g, f); same = tag == "ok" and J(v) == J(p_["verdicts"])
        else:
            continue
        n_direct += 1
        if not same:
            mism.append(k)
    R["Q3"] = dict(runs=runs, counts=got_c, expected=wc, not_completed=notc, direct_calls=n_direct, mismatches=mism,
                   ok=got_c == wc and not notc and not mism and all(v["rc"] == 0 for v in runs.values()))

    # Q4
    acc = json.load(open(FROZEN["wrapper_run_of_record"][0]))["endpoint_acceptance"]["outputs"]; bad4 = []
    for key, out_ in acc.items():
        eng, stem, c = key.split("|"); r = RECS.get(J(["endpoint", eng, stem + ".xml", c]))
        want = {k: v for k, v in out_.items() if k != "seconds"}
        if r is None or J(r["payload"]) != J(jround(want)):
            bad4.append(key)
    R["Q4"] = dict(compared=len(acc), mismatches=bad4, ok=len(acc) == X_["q4"]["compared"] and not bad4)

    # Q5
    q5 = {}
    for p, eng in (("A", "v4.3"), ("D", "v4.5")):
        rr = [r for r in byp[p].values() if r["kind"] == "reconstruction"]
        lv = lambda x: {v: sum(1 for r in rr if r["payload"][x] == v) for v in ("PASS", "FAIL", "NOT APPLICABLE", "MISSING")}
        q5[p] = dict(members=len(rr), E1=lv("E1"), E2a=lv("E2a"), E2b=lv("E2b"), E3=lv("E3"))
    wA, wD = X_["q5"]["A"], X_["q5"]["D"]
    R["Q5"] = dict(got=q5, ok=q5["A"]["members"] == wA["members"] and all(q5[p][x]["PASS"] == q5[p]["members"] for p in "AD" for x in ("E1", "E2a", "E2b"))
                   and q5["A"]["E3"]["PASS"] == wA["E3_PASS"] and q5["A"]["E3"]["NOT APPLICABLE"] == wA["E3_NOT_APPLICABLE"]
                   and q5["D"]["members"] == wD["members"] and q5["D"]["E3"]["NOT APPLICABLE"] == wD["E3_NOT_APPLICABLE"])

    # Q6
    q6 = {}
    for p, eng in (("B", "v4.3"), ("D", "v4.5")):
        l1 = [r for r in byp[p].values() if r["kind"] == "layer1"]
        q6[eng] = dict(NOT_APPLICABLE=sum(1 for r in l1 if r["payload"]["blocks"]["L1-H"]["verdict"] == "NOT APPLICABLE"),
                       PARTIAL=sum(1 for r in l1 if r["payload"]["blocks"]["L1-H"]["verdict"] == "PARTIAL" and r["payload"]["L1H_note"]))
    R["Q6"] = dict(got=q6, ok=q6 == X_["q6"])

    # Q7
    w7 = X_["q7"]; bad7 = []
    for pth, w in w7["cases"].items():
        r = RECS.get(J(["comparator", None, pth, None])); p_ = (r or {}).get("payload") or {}
        if not (r and p_.get("L3") == w["L3"] and J(p_.get("layer3_detail", {}).get("L3-E flags")) == J(w["L3E_flags"]) and "extraction" in p_ and "L3" in p_):
            bad7.append(pth)
    rn = (RECS.get(J(["comparator", None, w7["runner"]["path"], None])) or {}).get("payload")
    R["Q7"] = dict(cases=len(w7["cases"]), mismatches=bad7, runner=rn,
                   ok=not bad7 and rn == dict(role="runner", extraction=None, L3=None, domain_flag=False))

    # Q8
    r3 = json.load(open(FROZEN["results_v3"][0]))["l1g"]; bad8 = []
    for k, v in r3.items():
        r = RECS.get(J(["l1g", None, k + ".xml", None]))
        s45 = (r or {}).get("payload", {}).get("statuses", {}).get("v4.5", {})
        if not (r and s45.get("status") == v["engine_status"] and (s45.get("reason") == v["engine_reason"])):
            bad8.append(k)
    R["Q8"] = dict(files=len(r3), mismatches=bad8, ok=len(r3) == X_["q8"]["files"] and not bad8)

    # Q9
    rc, o, err = drv("aggregate", "--bindings", BQ, "--out", main_s)
    AG = json.load(open(f"{main_s}/aggregation/AGGREGATION_OUTPUT.json")); CK = json.load(open(f"{main_s}/aggregation/CHECK.json"))
    pm = {e: len([f for f in AG.get("per_model", {}).get(e, {}) if f != "label"]) for e in ("v4.3", "v4.5")}
    R["Q9"] = dict(rc=rc, accepted=AG["validation"]["accepted"], problems=CK["problems"], per_model_rows=pm,
                   ok=rc == 0 and AG["validation"]["accepted"] and CK["problems"] == [] and pm == X_["q9"]["per_model_rows"])

    # Q10
    mem = X_["q10"]["members"]; ids = []
    for i in (1, 2):
        s_ = f"{OUT}/store_det{i}"
        for p in "AB":
            drv("run", "--bindings", BQ, "--pass", p, "--out", s_, "--only", *mem)
        ids.append({k: (r["record_id"], J(r["payload"])) for k, r in records(s_).items()})
    R["Q10"] = dict(records=len(ids[0]), equal=ids[0] == ids[1], ok=ids[0] == ids[1] and len(ids[0]) == len(mem) * 7)

    # Q11 (data only)
    import build_case_table as bct
    dry = json.load(open(FROZEN["dryrun_maps"][0])); popr = json.load(open(FROZEN["populations"][0]))
    conv, errs, roles = 0, [], set()
    for kk, e in dry["files"].items():
        try:
            bct.convert_map(e); conv += 1; roles |= {r_ for r_, _ in e["bound"].values()}
        except bct.CaseError as x:
            errs.append([kk, str(x)])
    Dp = Driver(BP); locs = sorted(p for p, c in Dp.inv["comparator"].items() if c["role"] == "local_copy")
    lo = [bct.local_original(p, popr) for p in locs]
    pan = bct.panel_of(X_["q11"]["synthetic_predictions"], "BIOMD9999999999")
    q11_entries = [c for c in EE["corrections"] if c["path"] == ["q11", "dry_run_entries"]][0]["corrected"]
    R["Q11"] = dict(entries=len(dry["files"]), converted=conv, errors=errs, roles=sorted(roles), local_from_original=lo, panel=pan,
                    expected_entries_corrected=q11_entries, expected_entries_typed=X_["q11"]["dry_run_entries"],
                    ok=len(dry["files"]) == q11_entries and conv == q11_entries and not errs and sorted(roles) == sorted(X_["q11"]["known_roles"])
                    and lo == ["bm2b_sijl/BIOMD0000000863_S_abs.jl", "bm2b_sijl/BIOMD0000000863_S_rel.jl"] and pan == X_["q11"]["synthetic_panel_expected"])

    # controls
    K = {}
    def mocks(path, lst):
        json.dump(dict(label="MOCK components of the driver qualification", mocks=lst), open(path, "w"), indent=1); return {"TORUS_DRIVER_QUAL_MOCKS": path}
    FBD = "FBD_basis_L3V1.xml"; F01 = "F01_assembly_volume_L3V1.xml"
    # K1–K3
    s_ = f"{OUT}/store_K1K3"
    env = mocks(f"{OUT}/mocks_K1K3.json", [dict(key=["endpoint", "v4.3", FBD, "a"], mock="sleep", seconds=60, limit=2),
                                           dict(key=["steady", "v4.3", FBD, "a"], mock="raise"), dict(key=["manifest", "v4.3", FBD, None], mock="exit137")])
    drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", FBD, env=env)
    rs = records(s_); r1, r2, r3_ = rs[J(["endpoint", "v4.3", FBD, "a"])], rs[J(["steady", "v4.3", FBD, "a"])], rs[J(["manifest", "v4.3", FBD, None])]
    rc, o, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", FBD, env=env)
    K["K1"] = dict(status=r1["execution"]["status"], payload=r1["payload"], resume_ran=(o or {}).get("ran"), mock=r1["components"].get("MOCK"),
                   ok=r1["execution"]["status"] == "time limit" and r1["payload"] is None and (o or {}).get("ran") == 0 and r1["components"].get("MOCK") == "sleep")
    K["K2"] = dict(status=r2["execution"]["status"], error=r2["execution"]["error"],
                   ok=r2["execution"]["status"] == "crash" and "RuntimeError: mock crash" in (r2["execution"]["error"] or ""))
    K["K3"] = dict(status=r3_["execution"]["status"], error=r3_["execution"]["error"],
                   ok=r3_["execution"]["status"] == "crash" and r3_["execution"]["error"] == "worker died (exit code 137)")
    # K4
    ref = {k: r["record_id"] for k, r in records(f"{OUT}/store_det1", "A").items()}
    s_ = f"{OUT}/store_K4"
    plan6 = [[k, e, f, c] for k, e, f, c in _plan_only(BQ, "A", mem)]
    ninth = plan6[8]
    env = mocks(f"{OUT}/mocks_K4.json", [dict(key=ninth, mock="kill_driver", attempts=[1])])
    rcA, _, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", *mem, env=env)
    after_kill = len(records(s_, "A")); open_after = [c["key"] for c in claims(s_, "A") if c["key"] not in records(s_, "A")]
    rcB, oB, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", *mem, env=env)
    fin = {k: r["record_id"] for k, r in records(s_, "A").items()}
    att = records(s_, "A")[J(ninth)]["execution"]["attempt"]
    K["K4"] = dict(killed_rc=rcA, records_after_kill=after_kill, open_claim=open_after, resume_rc=rcB, attempt_of_ninth=att, equal_to_uninterrupted=fin == ref,
                   ok=rcA != 0 and after_kill == 8 and open_after == [J(ninth)] and rcB == 0 and att == 2 and fin == ref)
    # K5
    s_ = f"{OUT}/store_K5"; tgt = [x for x in _plan_only(BQ, "A", [F01])][1]
    env = mocks(f"{OUT}/mocks_K5.json", [dict(key=list(tgt), mock="kill_driver", attempts=[1, 2])])
    rcs = [drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F01, env=env)[0] for _ in range(3)]
    rc4, o4, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F01, env=env)
    rr = records(s_, "A").get(J(list(tgt)))
    K["K5"] = dict(rcs=rcs, record=None if rr is None else rr["execution"], further_resume_ran=(o4 or {}).get("ran"),
                   ok=rr is not None and rr["execution"]["status"] == "crash" and rr["execution"]["error"] == "lost process: no terminal record after 2 attempts"
                   and (o4 or {}).get("ran") == 0 and rcs[0] != 0 and rcs[1] != 0 and rcs[2] == 0)
    # K6
    s_ = f"{OUT}/store_K6"; drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F01)
    full = {k: r["record_id"] for k, r in records(s_, "A").items()}
    p_ = f"{s_}/records/A.jsonl"; lines = open(p_, "rb").read().split(b"\n")[:-1]
    open(p_, "wb").write(b"\n".join(lines[:-1]) + b"\n" + lines[-1][: len(lines[-1]) // 2])
    rc6, o6, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F01)
    qn = sum(1 for _ in open(f"{s_}/quarantine/A.jsonl")) if os.path.exists(f"{s_}/quarantine/A.jsonl") else 0
    logq = sum(1 for l in open(f"{s_}/log.jsonl") if json.loads(l)["event"] == "quarantine")
    fin6 = {k: r["record_id"] for k, r in records(s_, "A").items()}
    K["K6"] = dict(quarantined=qn, rerun_ran=(o6 or {}).get("ran"), log_events=logq, equal=fin6 == full,
                   ok=qn == 1 and (o6 or {}).get("ran") == 1 and logq == 1 and fin6 == full)
    # K7
    s7 = f"{OUT}/store_K7"; shutil.copytree(f"{OUT}/store_K6", s7)
    p7 = f"{s7}/records/A.jsonl"; ls = open(p7, "rb").read().split(b"\n"); mid = len(ls) // 2
    old = ls[mid]; ls[mid] = old.replace(b'"completed"', b'"complated"', 1)
    nbytes = sum(1 for a, b_ in zip(old, ls[mid]) if a != b_) if len(old) == len(ls[mid]) else -1
    open(p7, "wb").write(b"\n".join(ls)); before = {f: sha(os.path.join(dp, f)) for dp, _, fs in os.walk(s7) for f in fs}
    rc7, o7, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s7, "--only", F01)
    after = {f: sha(os.path.join(dp, f)) for dp, _, fs in os.walk(s7) for f in fs if f != "log.jsonl"}
    K["K7"] = dict(rc=rc7, out=o7, line=mid + 1, of_lines=len(ls) - 1, bytes_changed=nbytes, unchanged={k: v for k, v in before.items() if k != "log.jsonl"} == after,
                   ok=nbytes == 1 and rc7 == 4 and "store corruption" in str(o7) and {k: v for k, v in before.items() if k != "log.jsonl"} == after)
    # K8
    from cohort_driver import Store, DuplicateRecord
    st = Store(f"{OUT}/store_K6", "A", lambda *a, **k: None).load(); h0 = sha(f"{OUT}/store_K6/records/A.jsonl"); rec0 = next(iter(st.terminal.values()))
    try:
        st.write(rec0); dup = None
    except DuplicateRecord as e:
        dup = type(e).__name__
    K["K8"] = dict(exception=dup, unchanged=sha(f"{OUT}/store_K6/records/A.jsonl") == h0, ok=dup == "DuplicateRecord" and sha(f"{OUT}/store_K6/records/A.jsonl") == h0)
    # K9
    xs = rel(FB["extraction_FIXTURE"]["path"]); mx = f"{OUT}/MOCK_julia_extraction_v3.jsonl"
    with open(mx, "w") as fh:
        for l in open(xs):
            d = json.loads(l)
            if d.get("file") == "FX1_S_abs.jl":
                d.pop("sha256", None)
            fh.write(json.dumps(d) + "\n")
    b9 = json.load(open(BQ)); b9["files"]["extraction_FIXTURE"] = dict(path=mx, sha256=sha(mx), mock=True)
    for r_, f_ in b9["files"].items():
        if not f_["path"].startswith("/"):
            f_["path"] = os.path.join(SETUP, f_["path"])
    b9["dirs"] = {k: (v if (v is None or v.startswith("/")) else os.path.join(SETUP, v)) for k, v in b9["dirs"].items()}
    b9p = f"{OUT}/B_K9_MOCK.json"; json.dump(b9, open(b9p, "w"), indent=1)
    s_ = f"{OUT}/store_K9"; drv("run", "--bindings", b9p, "--pass", "C", "--out", s_, "--only", "fixture_l3/FX1_S_abs"); drv("aggregate", "--bindings", b9p, "--out", s_)
    a9 = json.load(open(f"{s_}/aggregation/AGGREGATION_OUTPUT.json")); c9 = json.load(open(f"{s_}/aggregation/CHECK.json"))
    r9 = records(s_, "C").get(J(["comparator", None, "fixture_l3/FX1_S_abs", None]))
    pv = a9["comparator"]["historical"]["provenance"] if a9["validation"]["accepted"] else None
    K["K9"] = dict(provenance=pv, mock_label=(r9 or {}).get("components", {}).get("MOCK"), check=c9["problems"],
                   ok=bool(pv) and pv.get("not recorded") == 1 and c9["problems"] == [] and bool((r9 or {}).get("components", {}).get("MOCK")))
    # K10
    s_ = f"{OUT}/store_K10"
    env = mocks(f"{OUT}/mocks_K10.json", [dict(key=["layer1", "v4.3", F01, None], mock="layer1_norow")])
    drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F01, env=env); drv("run", "--bindings", BQ, "--pass", "B", "--out", s_, "--only", F01, env=env)
    drv("aggregate", "--bindings", BQ, "--out", s_)
    a10 = json.load(open(f"{s_}/aggregation/AGGREGATION_OUTPUT.json")); c10 = json.load(open(f"{s_}/aggregation/CHECK.json"))
    pm10 = a10["per_model"]["v4.3"][F01]; nra = a10["summary_rows"]["v4.3"].get("no row applies", [])
    K["K10"] = dict(summary_row=pm10.get("summary_row"), listed=nra, reason=(pm10.get("no_row_applies") or {}).get("reason"), check=c10["problems"],
                    ok=pm10.get("summary_row") is None and [x["file"] for x in nra] == [F01] and bool(pm10.get("no_row_applies", {}).get("columns")) and c10["problems"] == [])
    # K11
    s_ = f"{OUT}/store_K11"
    env = mocks(f"{OUT}/mocks_K11.json", [dict(key=["reconstruction", "v4.3", FBD, None], mock="rerun_crash")])
    drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", FBD, env=env); drv("aggregate", "--bindings", BQ, "--out", s_)
    r11 = records(s_, "A")[J(["reconstruction", "v4.3", FBD, None])]
    a11 = json.load(open(f"{s_}/aggregation/AGGREGATION_OUTPUT.json")); c11 = json.load(open(f"{s_}/aggregation/CHECK.json")); pm11 = a11["per_model"]["v4.3"][FBD]
    K["K11"] = dict(execution=r11["execution"], evidence=pm11["evidence_level"], available=pm11.get("evidence_available"), row=pm11["summary_row"], check=c11["problems"],
                    ok=r11["execution"]["status"] == "crash" and sorted(r11["execution"].get("available", {})) == ["E1", "E3"] and pm11["evidence_level"] == "not computed"
                    and pm11.get("evidence_available") == r11["execution"]["available"] and pm11["summary_row"] == 1 and c11["problems"] == [])
    # K12
    s_ = f"{OUT}/store_K12"
    env = mocks(f"{OUT}/mocks_K12.json", [dict(key=["comparator", None, "fixture_l3/FX1_S_rel", None], mock="layer3_r5")])
    drv("run", "--bindings", BQ, "--pass", "C", "--out", s_, "--only", "fixture_l3/FX1_S_rel", env=env); drv("aggregate", "--bindings", BQ, "--out", s_)
    a12 = json.load(open(f"{s_}/aggregation/AGGREGATION_OUTPUT.json")); c12 = json.load(open(f"{s_}/aggregation/CHECK.json"))
    nd = a12["comparator"].get("not_determined_by_R5", [])
    K["K12"] = dict(math_status=a12["comparator"]["historical"]["math_status"], listed=nd, check=c12["problems"],
                    ok=a12["comparator"]["historical"]["math_status"].get("status not determined by R5") == 1 and [x["path"] for x in nd] == ["fixture_l3/FX1_S_rel"] and c12["problems"] == [])
    # K13
    s_ = f"{OUT}/store_K13"; two = mem[:2]; steps = []
    for _ in range(20):
        rc, o, _ = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--max-seconds", "0", "--only", *two)
        steps.append((o or {}).get("ran")); oc = len([c for c in claims(s_, "A") if c["key"] not in records(s_, "A")])
        if oc:
            break
        if (o or {}).get("ran") == 0:
            break
    fin13 = {k: r["record_id"] for k, r in records(s_, "A").items()}
    ref13 = {k: v for k, v in ref.items() if json.loads(k)[2] in two}
    K["K13"] = dict(steps=steps, open_claims=oc, equal=fin13 == ref13,
                    ok=oc == 0 and steps[:12] == [1] * 12 and steps[-1] == 0 and fin13 == ref13)
    # K14
    ev = [json.loads(l) for l in open(f"{main_s}/log.jsonl")]
    term = sum(1 for e in ev if e["event"] == "terminal"); bv = [e["phase"] for e in ev if e["event"] == "bindings verified"]
    envj = json.load(open(f"{main_s}/environment.json"))
    K["K14"] = dict(terminal_events=term, records=len(RECS), bindings_verified=bv, environment_keys=sorted(envj),
                    ok=term == len(RECS) and bv == ["start", "end"] * 4 and all(k in envj for k in X_["controls"]["K14"]["environment_keys"]))
    R["controls"] = K
    R["seconds"] = round(time.time() - t0, 1)
    json.dump(R, open(f"{OUT}/qualification_results.json", "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: R[k]["ok"] for k in R if k.startswith("Q")}), json.dumps({k: v["ok"] for k, v in K.items()}), R["seconds"])


def _plan_only(b, pas, only):
    sys.path.insert(0, IMPL); from cohort_driver import Driver
    cwd = os.getcwd(); os.chdir(SETUP)
    try:
        return [t for t in Driver(b).plan(pas, only)]
    finally:
        os.chdir(cwd)


if __name__ == "__main__":
    main(sys.argv[1])
