#!/usr/bin/env python3
"""qualify_driver_v1_1.py — qualification of driver v1.1 (correction specification v1.1 §6; erratum E1).
usage: qualify_driver_v1_1.py OUT_DIR
Runs V1–V12 and V14 here, and V13 as the v1 qualification and S1 scripts with only their implementation path changed.
Mocks are labelled MOCK by the driver and touch no component file. Results go to v1_1_results.json."""
import hashlib, json, os, shutil, signal, subprocess, sys, time

Q = os.path.dirname(os.path.abspath(__file__)); V11 = os.path.dirname(Q); IMPL = f"{V11}/impl"
DV1 = os.path.join(os.path.dirname(V11), "driver_v1"); SETUP = f"{DV1}/qsetup"; BQ = f"{DV1}/B_QUAL_E2.json"
PY = "/home/claude/semver/venv/bin/python"; BPROD = "/home/claude/torus_production/B_PROD.json"
FROZEN = {"expectations": (f"{V11}/QUAL_EXPECTATIONS_DRIVER_v1_1.json", "027ce05ee0c73d57bdfe5bd02d6f2976f920020a01d2433c4e09043723bf1e31"),
          "erratum_E1": (f"{V11}/QUAL_EXPECTATIONS_DRIVER_v1_1_ERRATUM_E1.json", "653d77a88b4768ce772c51602838ef5401777ed09e5e24404dc495ca398e6d0e"),
          "erratum_E2": (f"{V11}/QUAL_EXPECTATIONS_DRIVER_v1_1_ERRATUM_E2.json", "f58879fe8e88944e8d9eb81484e657227071723579a517032d601e958e7e781d"),
          "bindings_qual": (BQ, "fc6104c5ae3a1b474e4fe0337219e6f3ea567de36cce7894485642dda781befa"),
          "bindings_prod": (BPROD, "11e9abfba12c5923526d3fc424e3b19849767cdfa329a887fcbbd8f35868b2f2"),
          "v1_run_of_record_main_D": (f"{DV1}/qualification_run/store_main/records/D.jsonl", None)}
sys.path.insert(0, IMPL)
import cohort_driver as cd                                              # noqa: E402

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
J = lambda o: json.dumps(o, sort_keys=True)
F = "F01_assembly_volume_L3V1.xml"
SIX = ['F01_assembly_volume_L2V4.xml', 'F01_assembly_volume_L3V1.xml', 'F11_mm_cancel_L2V4.xml', 'F11_mm_cancel_L3V1.xml', 'FBD_basis_L2V4.xml', 'FBD_basis_L3V1.xml']
K = lambda t: cd.canon(list(t))


def env_for(mocks_path=None):
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    if mocks_path:
        e["TORUS_DRIVER_QUAL_MOCKS"] = mocks_path
    return e


def drv(*args, mocks=None, bindings=BQ):
    """blocking driver call as its own session (setsid -w), working directory = the v1 setup folder"""
    p = subprocess.run(["setsid", "-w", PY, "-I", "-B", f"{IMPL}/cohort_driver.py", *args], cwd=SETUP, capture_output=True, text=True, env=env_for(mocks))
    try:
        o = json.loads(p.stdout) if p.stdout.strip() else None
    except ValueError:
        o = p.stdout[-500:]
    return p.returncode, o


def drv_bg(*args, mocks=None):
    return subprocess.Popen([PY, "-I", "-B", f"{IMPL}/cohort_driver.py", *args], cwd=SETUP, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            env=env_for(mocks), start_new_session=True)


def sup(*args, mocks=None):
    p = subprocess.run([PY, "-I", "-B", f"{IMPL}/supervise.py", *args], cwd=SETUP, capture_output=True, text=True, env=env_for(mocks))
    try:
        o = json.loads(p.stdout) if p.stdout.strip() else None
    except ValueError:
        o = p.stdout[-500:]
    return p.returncode, o


def mockfile(path, lst):
    json.dump(dict(label="MOCK components of the driver v1.1 qualification", mocks=lst), open(path, "w"), indent=1); return path


def jl(p):
    out = []
    if os.path.exists(p):
        for l in open(p, "rb").read().split(b"\n"):
            if l.strip():
                try:
                    out.append(json.loads(l))
                except ValueError:
                    pass
    return out


def records(store, pas):
    return {K([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")]): r
            for r in (o["record"] for o in jl(f"{store}/records/{pas}.jsonl"))}


def raw_keys(store, pas):
    return [K([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")]) for r in (o["record"] for o in jl(f"{store}/records/{pas}.jsonl"))]


def claims(store, pas):
    return [c["key"] for c in jl(f"{store}/claims/{pas}.jsonl")]


def execs(store):
    return jl(f"{store}.exec/executions.jsonl")


def last_start(store):
    return [l for l in execs(store) if l["event"] == "start"][-1]


def wait_for(cond, timeout, step=0.1):
    t = time.time()
    while time.time() - t < timeout:
        if cond():
            return True
        time.sleep(step)
    return cond()


def kill_driver(store, p):
    s = last_start(store); os.kill(s["pid"], signal.SIGKILL); p.wait(); return s, time.time()


def main(OUT):
    OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True); t00 = time.time()
    X = json.load(open(FROZEN["expectations"][0]))
    for er in ("erratum_E1", "erratum_E2"):
        for c in json.load(open(FROZEN[er][0]))["corrections"]:
            X[c["path"][0]][c["path"][1]].update(c["corrected"])
    R = dict(started=cd.now(), inputs={k: dict(sha256=sha(p), frozen=h, ok=(h is None or sha(p) == h)) for k, (p, h) in FROZEN.items()})
    plan6A = _plan(BQ, "A", SIX)

    # V1 abrupt termination during a worker computation
    s_ = f"{OUT}/V1"; m = mockfile(f"{OUT}/V1_mocks.json", [dict(key=X["V1"]["task"], **X["V1"]["mock"])])
    p = drv_bg("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F, mocks=m)
    wait_for(lambda: K(X["V1"]["task"]) in claims(s_, "A"), 120); time.sleep(1.0)
    st, tk = kill_driver(s_, p)
    empty = wait_for(lambda: not cd.session_members(st["sid"]), X["V1"]["session_empty_within_s"], 0.05)
    t_empty = time.time() - tk; left = cd.session_members(st["sid"])
    rc, o = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F, mocks=m)
    conf = [l for l in execs(s_) if l["event"] == "confirmed inactive" and l["exec_id"] == st["exec_id"]]
    r = records(s_, "A").get(K(X["V1"]["task"]))
    R["V1"] = dict(session_empty=empty, seconds_to_empty=round(t_empty, 2), left=left, resume_rc=rc, confirmed=[c["status"] for c in conf],
                   attempt=(r or {}).get("execution", {}).get("attempt"), status=(r or {}).get("execution", {}).get("status"))
    R["V1"]["ok"] = empty and rc == 0 and R["V1"]["confirmed"] == ["lost"] and R["V1"]["attempt"] == 2 and R["V1"]["status"] == "completed"

    # V2 descendant cleanup and refusal to resume
    s_ = f"{OUT}/V2"; m = mockfile(f"{OUT}/V2_mocks.json", [dict(key=X["V2"]["task"], **X["V2"]["mock"])])
    p = drv_bg("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F, mocks=m)
    wait_for(lambda: K(X["V2"]["task"]) in claims(s_, "A"), 120); time.sleep(1.5)
    before_kill = cd.session_members(last_start(s_)["sid"])
    st, tk = kill_driver(s_, p); time.sleep(1.0)
    after_kill = cd.session_members(st["sid"]); nclaims = len(claims(s_, "A"))
    rc5, o5 = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F, mocks=m)
    nclaims2 = len(claims(s_, "A"))
    rcc, oc = drv("cleanup", "--out", s_)
    after_cleanup = cd.session_members(st["sid"])
    rc, o = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", F, mocks=m)
    r = records(s_, "A").get(K(X["V2"]["task"]))
    killed = sum(c.get("killed", 0) for c in (oc or {}).get("cleanup", []) if isinstance(oc, dict))
    R["V2"] = dict(members_before_kill=len(before_kill), members_after_kill=len(after_kill), run_rc=rc5, run_out=o5, new_claims=nclaims2 - nclaims,
                   cleanup_rc=rcc, cleanup=oc, killed=killed, after_cleanup=after_cleanup, resume_rc=rc,
                   attempt=(r or {}).get("execution", {}).get("attempt"), status=(r or {}).get("execution", {}).get("status"))
    R["V2"]["ok"] = (len(after_kill) == 1 and rc5 == X["V2"]["run_rc"] and nclaims2 == nclaims and rcc == 0 and killed >= X["V2"]["cleanup_killed_min"]
                     and not after_cleanup and rc == 0 and R["V2"]["attempt"] == 2 and R["V2"]["status"] == "completed")

    # V3 resume after interruption: one-retry rule and identities
    ref = f"{OUT}/V3_ref"; drv("run", "--bindings", BQ, "--pass", "A", "--out", ref, "--only", *SIX)
    refid = {k: r["record_id"] for k, r in records(ref, "A").items()}
    ninth = plan6A[X["V3"]["ninth_task_index"]]
    s_ = f"{OUT}/V3a"; m = mockfile(f"{OUT}/V3a_mocks.json", [dict(key=ninth, mock="sleep", seconds=60, limit=120, attempts=[1])])
    p = drv_bg("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", *SIX, mocks=m)
    wait_for(lambda: K(ninth) in claims(s_, "A"), 300); time.sleep(0.5); kill_driver(s_, p)
    n_after = len(records(s_, "A")); open_c = [c for c in claims(s_, "A") if c not in records(s_, "A")]
    rc, o = drv("run", "--bindings", BQ, "--pass", "A", "--out", s_, "--only", *SIX, mocks=m)
    fin = {k: r["record_id"] for k, r in records(s_, "A").items()}; keys = raw_keys(s_, "A")
    s2 = f"{OUT}/V3b"; m2 = mockfile(f"{OUT}/V3b_mocks.json", [dict(key=ninth, mock="sleep", seconds=60, limit=120, attempts=[1, 2])])
    for i in (1, 2):
        p = drv_bg("run", "--bindings", BQ, "--pass", "A", "--out", s2, "--only", *SIX, mocks=m2)
        wait_for(lambda: claims(s2, "A").count(K(ninth)) >= i, 300); time.sleep(0.5); kill_driver(s2, p)
    rc3, o3 = drv("run", "--bindings", BQ, "--pass", "A", "--out", s2, "--only", *SIX, mocks=m2)
    rc4, o4 = drv("run", "--bindings", BQ, "--pass", "A", "--out", s2, "--only", *SIX, mocks=m2)
    lr = records(s2, "A").get(K(ninth), {}).get("execution", {})
    R["V3"] = dict(records_after_kill=n_after, open_claims=open_c, resume_rc=rc, attempt=records(s_, "A")[K(ninth)]["execution"]["attempt"],
                   identities_equal=fin == refid, duplicates=len(keys) - len(set(keys)), twice=dict(record=lr, further=o4, rc3=rc3))
    R["V3"]["ok"] = (n_after == 8 and open_c == [K(ninth)] and rc == 0 and R["V3"]["attempt"] == 2 and fin == refid and len(keys) == len(set(keys))
                     and lr.get("status") == "crash" and lr.get("error") == X["V3"]["twice"]["error"] and isinstance(o4, dict) and o4.get("ran") == 0)

    # V4 budget accounting
    s_ = f"{OUT}/V4a"; rca, oa = sup("launch", "--bindings", BQ, "--pin", sha(BQ), "--pass", "A", "--out", s_, "--chunk", str(X["V4"]["a"]["chunk"]), "--only", *SIX)
    ex = execs(s_); st = [l for l in ex if l["event"] == "start"][-1]; en = [l for l in ex if l["event"] == "end" and l["exec_id"] == st["exec_id"]]
    rcb, ob = sup("budget", "--out", s_); row = [r for r in ob["executions"] if r["exec_id"] == st["exec_id"]][0]
    a_ok = rca == 0 and bool(en) and abs(row["charge_s"] - (en[0]["t"] - st["t"])) <= 1 and en[0]["status"] in X["V4"]["a"]["end_status"] and row["kind"] == "exact"
    s2 = f"{OUT}/V4b"; m = mockfile(f"{OUT}/V4b_mocks.json", [dict(key=["endpoint", "v4.3", F, "a"], **X["V4"]["b"]["mock"])])
    p = drv_bg("run", "--bindings", BQ, "--pass", "A", "--out", s2, "--only", F, mocks=m)
    wait_for(lambda: bool([l for l in execs(s2) if l["event"] == "start"]), 60); st2 = last_start(s2)
    wait_for(lambda: time.time() - st2["t"] >= X["V4"]["b"]["kill_after_min_s"] + 1, 120, 0.5)
    _, tk = kill_driver(s2, p); wait_for(lambda: not cd.session_members(st2["sid"]), 5, 0.05)
    rcb2, ob2 = sup("budget", "--out", s2); row2 = [r for r in ob2["executions"] if r["exec_id"] == st2["exec_id"]][0]
    elapsed = tk - st2["t"]; d = row2["charge_s"] - elapsed
    R["V4"] = dict(a=dict(rc=rca, out=oa, row=row, end=en[0] if en else None, ok=a_ok),
                   b=dict(elapsed=round(elapsed, 2), charge=row2["charge_s"], diff=round(d, 2), kind=row2["kind"],
                          ok=X["V4"]["b"]["charge_minus_elapsed_min_s"] <= d <= X["V4"]["b"]["charge_minus_elapsed_max_s"] and row2["kind"] == "upper bound"))
    R["V4"]["ok"] = R["V4"]["a"]["ok"] and R["V4"]["b"]["ok"]

    # V5 refusal when the remaining budget cannot accommodate work
    s_ = f"{OUT}/V5"; rcr, orr = sup("launch", "--bindings", BQ, "--pin", sha(BQ), "--pass", "A", "--out", s_, "--budget", "1000", "--only", F)
    starts_after_refusal = len([l for l in execs(s_) if l["event"] == "start"])
    rcl, ol = sup("launch", "--bindings", BQ, "--pin", sha(BQ), "--pass", "A", "--out", s_, "--budget", "1100", "--only", F)
    la = [l for l in jl(f"{s_}.exec/supervisor.jsonl") if l["event"] == "launch"]
    R["V5"] = dict(refuse_rc=rcr, refuse_out=orr, starts_after_refusal=starts_after_refusal, launch_rc=rcl, launch=la[-1] if la else None)
    R["V5"]["ok"] = (rcr == 6 and starts_after_refusal == 0 and rcl == 0 and bool(la)
                     and la[-1]["deadline"] <= la[-1]["launch"] + la[-1]["remaining_s"] - 960 + 1e-6)

    # V6 (mock part) guard persisted before acknowledgement
    s_ = f"{OUT}/V6"; obs = f"{OUT}/V6_observe.json"; mk = dict(X["V6"]["mock"]); mk["observe"] = obs; mk["key"] = mk.pop("task")
    m = mockfile(f"{OUT}/V6_mocks.json", [mk]); rc6, o6 = drv("run", "--bindings", BQ, "--pass", "D", "--out", s_, "--only", F, mocks=m)
    seen = json.load(open(obs)).get("seen") if os.path.exists(obs) else None
    r6 = records(s_, "D").get(K(X["V6"]["mock"]["task"]), {})
    R["V6"] = dict(mock=dict(rc=rc6, seen=seen, status=r6.get("execution", {}).get("status")))

    # V7 guard evidence kept after a timeout, a worker crash and driver interruptions
    def gt_store(name, mk, runs=1):
        s_ = f"{OUT}/V7{name}"; m = mockfile(f"{OUT}/V7{name}_mocks.json", [dict(key=["reconstruction", "v4.5", F, None], **mk)])
        rcs = [drv("run", "--bindings", BQ, "--pass", "D", "--out", s_, "--only", F, mocks=m)[0] for _ in range(runs)]
        r = records(s_, "D").get(K(["reconstruction", "v4.5", F, None]), {})
        gl = [g for g in jl(f"{s_}/guard/D.jsonl") if g["event"] == "guard"]
        return s_, rcs, r.get("execution", {}), sorted({g["attempt"] for g in gl})
    V7 = {}
    for name, runs in (("a", 1), ("b", 1), ("c", 2), ("d", 3)):
        w = X["V7"][name]; s_, rcs, ex, ga = gt_store(name, w["mock"], runs)
        g = ex.get("guard") or {}
        ok = ex.get("status") == w["status"] and bool(ga)
        if "error" in w:
            ok = ok and ex.get("error") == w["error"]
        if "guard_status" in w:
            ok = ok and g.get("guard_status") == w["guard_status"] and g.get("phase") == w["phase"]
        if "attempt" in w:
            ok = ok and ex.get("attempt") == w["attempt"]
        if "guard_lines_attempts" in w:
            ok = ok and ga == w["guard_lines_attempts"]
        V7[name] = dict(rcs=rcs, status=ex.get("status"), error=ex.get("error"), attempt=ex.get("attempt"), guard=g, guard_line_attempts=ga, ok=ok)
    R["V7"] = dict(V7, ok=all(v["ok"] for v in V7.values()))

    # V8 CA-1 charging boundaries
    V8 = {}
    for case in ("V8-1", "V8-2", "V8-3", "V8-4", "V8-5"):
        w = X["V8"][case]; lim = dict(X["V8"]["limits"]); lim.update({k: w[k] for k in ("preflight_s",) if k in w})
        mk = dict(mock="guard_timing", pre_s=w["pre_s"], cmp_s=w["cmp_s"], post_s=w["post_s"], end="result", **lim)
        s_ = f"{OUT}/{case}"; m = mockfile(f"{OUT}/{case}_mocks.json", [dict(key=["reconstruction", "v4.5", F, None], **mk)])
        rc, o = drv("run", "--bindings", BQ, "--pass", "D", "--out", s_, "--only", F, mocks=m)
        ex = records(s_, "D").get(K(["reconstruction", "v4.5", F, None]), {}).get("execution", {})
        gl = [g for g in jl(f"{s_}/guard/D.jsonl") if g["event"] == "guard"]
        ok = ex.get("status") == w["status"] and (("error" not in w) or ex.get("error") == w["error"])
        if "guard_status" in w:
            ok = ok and ex.get("guard", {}).get("guard_status") == w["guard_status"] and ex.get("guard", {}).get("phase") == w["phase"] and bool(gl) == w["guard_line"]
        V8[case] = dict(rc=rc, status=ex.get("status"), error=ex.get("error"), guard=ex.get("guard"), guard_lines=len(gl), ok=ok)
    R["V8"] = dict(V8, ok=all(v["ok"] for v in V8.values()))

    # V9 deterministic identities including v4.5 reconstructions
    ids = []
    for i in (1, 2):
        s_ = f"{OUT}/V9_{i}"; drv("run", "--bindings", BQ, "--pass", "D", "--out", s_, "--only", *SIX)
        ids.append({k: (r["record_id"], J(r["payload"]), J(r["execution"].get("guard"))) for k, r in records(s_, "D").items()})
    R["V9"] = dict(records=len(ids[0]), reconstructions=sum(1 for k in ids[0] if k.startswith('["reconstruction"')), equal=ids[0] == ids[1])
    R["V9"]["ok"] = ids[0] == ids[1] and len(ids[0]) == 6 * 7

    # V10 pin and production mock refusal
    rcp, op = sup("launch", "--bindings", BQ, "--pin", "0" * 64, "--pass", "A", "--out", f"{OUT}/V10", "--only", F)
    dm = mockfile(f"{OUT}/V10_mocks.json", [])
    pr = subprocess.run([PY, "-I", "-B", f"{IMPL}/cohort_driver.py", "plan", "--bindings", BPROD, "--pass", "A"], capture_output=True, text=True, env=env_for(dm))
    R["V10"] = dict(pin_rc=rcp, pin_out=op, launched=os.path.exists(f"{OUT}/V10/records"), mock_rc=pr.returncode, mock_out=pr.stdout.strip()[-200:])
    R["V10"]["ok"] = rcp == 7 and not R["V10"]["launched"] and pr.returncode == 2 and X["V10"]["mock_refusal_text"] in pr.stdout

    # V11 execution report separates lost processes from component crashes
    rep = {n: sup("report", "--out", f"{OUT}/{n}")[1] for n in ("V3b", "V7a", "V7b", "V7d")}
    def direct(store, pas):
        c = dict(lost=0, component=0)
        for r in records(store, pas).values():
            ex = r["execution"]
            if ex["status"] == "crash":
                c["lost" if (ex.get("error") or "").startswith("lost process") else "component"] += 1
        return c
    chk = {}
    for n, pas in (("V3b", "A"), ("V7a", "D"), ("V7b", "D"), ("V7d", "D")):
        d_ = direct(f"{OUT}/{n}", pas); rp = rep[n][pas]
        chk[n] = dict(report=dict(lost=rp["crash_lost_process"], component=rp["crash_component"], time_limit=rp["time_limit"]), direct=d_,
                      ok=rp["crash_lost_process"] == d_["lost"] and rp["crash_component"] == d_["component"])
    R["V11"] = dict(stores=chk, ok=all(v["ok"] for v in chk.values()) and chk["V3b"]["direct"]["lost"] == 1 and chk["V7b"]["direct"]["component"] == 1
                    and chk["V7d"]["direct"]["lost"] == 1 and chk["V7a"]["report"]["time_limit"].get("engine analysis limit") == 1)

    # V12 checkpoint fingerprints (written by the V4(a) launch)
    ck = jl(f"{OUT}/V4a.exec/checkpoints.jsonl")[-1]["files"]
    mism = [p for p, h in ck.items() if not os.path.isfile(os.path.join(OUT, p)) or sha(os.path.join(OUT, p)) != h]
    pref = lambda c: "V4a" + c if c.startswith(".exec") else "V4a/" + c
    cov = {c: any(p == pref(c) or p.startswith(pref(c)) for p in ck) for c in X["V12"]["covers"]}
    R["V12"] = dict(files=len(ck), mismatches=mism, covers=cov, ok=not mism and all(cov.values()))

    # V13 the v1 qualification and S1 against v1.1
    reg = f"{OUT}/V13"
    p13 = subprocess.run([PY, "-I", "-B", f"{Q}/qualify_driver_v1_regression.py", reg], capture_output=True, text=True)
    p13d = subprocess.run([PY, "-I", "-B", f"{Q}/decide_driver_v1.py", f"{reg}/qualification_results.json", f"{reg}/DRIVER_QUALIFICATION_DECISION.json"], capture_output=True, text=True)
    p13s = subprocess.run([PY, "-I", "-B", f"{Q}/qualify_driver_S1_regression.py", reg, f"{OUT}/V13_S1_RESULTS.json"], capture_output=True, text=True)
    dec = json.load(open(f"{reg}/DRIVER_QUALIFICATION_DECISION.json")) if os.path.exists(f"{reg}/DRIVER_QUALIFICATION_DECISION.json") else {}
    s1 = json.load(open(f"{OUT}/V13_S1_RESULTS.json")) if os.path.exists(f"{OUT}/V13_S1_RESULTS.json") else {}
    s1ok = sum(1 for k in ("S1-a", "S1-b", "S1-c", "S1-d", "S1-e") if (s1.get(k) or {}).get("ok"))
    R["V13"] = dict(qualify_tail=p13.stdout[-400:] + p13.stderr[-400:], decision=dec.get("decision"), failed=[c["criterion"] for c in dec.get("criteria", []) if not c["met"]],
                    criteria=len(dec.get("criteria", [])), s1_ok=s1ok, s1_frozen_criterion_met=s1.get("frozen_criterion_met"), s1_tail=p13s.stdout[-300:] + p13s.stderr[-300:])
    R["V13"]["ok"] = dec.get("decision") == "PASS" and R["V13"]["criteria"] == 26 and s1ok == 5

    # V6 (real part) guard then ack for the real engine over pass D of the V13 main store
    G = jl(f"{reg}/store_main/guard/D.jsonl"); real = {}
    for i, g in enumerate(G):
        k = (g["key"], g["attempt"])
        if g["event"] == "guard":
            real.setdefault(k, {})["guard"] = (i, g)
        elif g["event"] == "ack":
            real.setdefault(k, {})["ack"] = (i, g)
    recon = [k for k in records(f"{reg}/store_main", "D") if k.startswith('["reconstruction"')]
    good = [k for k in recon if (k, 1) in real and "guard" in real[(k, 1)] and "ack" in real[(k, 1)]
            and real[(k, 1)]["guard"][0] < real[(k, 1)]["ack"][0] and real[(k, 1)]["guard"][1]["t_receipt_ns"] <= real[(k, 1)]["ack"][1]["t_ack_ns"]
            and real[(k, 1)]["ack"][1]["ordered"] is True]
    R["V6"]["real"] = dict(reconstructions=len(recon), good=len(good))
    R["V6"]["ok"] = (R["V6"]["mock"]["seen"] is True and R["V6"]["mock"]["status"] == "completed" and rc6 == 0
                     and len(recon) == X["V6"]["real_pass_D"]["reconstructions"] and len(good) == len(recon))

    # V14 no unexplained change against the v1 run of record
    v1 = {p: records(f"{DV1}/qualification_run/store_main", p) for p in "ABCD"}; v11 = {p: records(f"{reg}/store_main", p) for p in "ABCD"}
    unexplained, guards_added, ts_removed, n = [], 0, 0, 0
    for p in "ABCD":
        if set(v1[p]) != set(v11[p]):
            unexplained.append(f"{p}: key sets differ")
        for k in v1[p]:
            a, b = json.loads(J(v1[p][k])), json.loads(J(v11[p].get(k, {}))); n += 1
            for r_ in (a, b):
                r_.pop("record_id", None); r_.pop("driver", None); r_.get("execution", {}).pop("seconds", None)
            if "guard" in b.get("execution", {}):
                guards_added += 1; b["execution"].pop("guard")
            gd = ((a.get("payload") or {}).get("detail") or {}).get("rerun", {}).get("guard")
            if isinstance(gd, dict) and "t_compare_start_ns" in gd:
                gd.pop("t_compare_start_ns"); ts_removed += 1
            if J(a) != J(b):
                unexplained.append(k)
    ag1 = json.load(open(f"{DV1}/qualification_run/store_main/aggregation/AGGREGATION_OUTPUT.json"))
    ag11 = json.load(open(f"{reg}/store_main/aggregation/AGGREGATION_OUTPUT.json"))
    R["V14"] = dict(records=n, unexplained=unexplained[:10], guards_added=guards_added, timestamps_removed=ts_removed, aggregation_equal=J(ag1) == J(ag11))
    R["V14"]["ok"] = not unexplained and guards_added == 50 and ts_removed == 50 and R["V14"]["aggregation_equal"]

    R["left_processes"] = [l for l in subprocess.run(["pgrep", "-af", "cohort_driver.py"], capture_output=True, text=True).stdout.splitlines() if "pgrep" not in l]
    R["seconds"] = round(time.time() - t00, 1)
    json.dump(R, open(f"{OUT}/v1_1_results.json", "w"), indent=1, default=str)
    print(json.dumps({k: R[k]["ok"] for k in R if k.startswith("V")}), R["seconds"])


def _plan(b, pas, only):
    cwd = os.getcwd(); os.chdir(SETUP)
    try:
        return [list(t) for t in cd.Driver(b).plan(pas, only)]
    finally:
        os.chdir(cwd)


if __name__ == "__main__":
    main(sys.argv[1])
