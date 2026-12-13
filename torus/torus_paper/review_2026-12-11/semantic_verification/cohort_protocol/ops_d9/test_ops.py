#!/usr/bin/env python3
"""test_ops.py — tests T1–T10 of OPS_SUPPLEMENT_D9_v1.md. usage: test_ops.py OUT. Fixtures and qualification bindings only,
except T10, which only checks the production paths before any production run. Synthetic copies are labelled."""
import hashlib, json, os, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import clearance as cl                                                  # noqa: E402
cd = cl.cd
COH = os.path.dirname(HERE); SETUP = f"{COH}/driver_v1/qsetup"; BQ = f"{COH}/driver_v1/B_QUAL_E2.json"
PY = "/home/claude/semver/venv/bin/python"; BPROD = "/home/claude/torus_production/B_PROD.json"
PIN_PROD = "11e9abfba12c5923526d3fc424e3b19849767cdfa329a887fcbbd8f35868b2f2"
SIX = ['F01_assembly_volume_L2V4.xml', 'F01_assembly_volume_L3V1.xml', 'F11_mm_cancel_L2V4.xml', 'F11_mm_cancel_L3V1.xml', 'FBD_basis_L2V4.xml', 'FBD_basis_L3V1.xml']
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
PIN = sha(BQ)


def env():
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None); return e


def chunk(out, ops, *extra, bg=False):
    cmd = [PY, "-I", "-B", f"{HERE}/run_chunk.py", "--bindings", BQ, "--pin", PIN, "--pass", "A", "--out", out, "--ops", ops, *extra]
    if bg:
        return subprocess.Popen(cmd, cwd=SETUP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env())
    p = subprocess.run(cmd, cwd=SETUP, capture_output=True, text=True, env=env())
    try:
        return p.returncode, json.loads(p.stdout)
    except ValueError:
        return p.returncode, p.stdout[-600:] + p.stderr[-600:]


def check(out, ops, bindings=BQ, pin=PIN):
    p = subprocess.run([PY, "-I", "-B", f"{HERE}/clearance.py", "check", "--out", out, "--bindings", bindings, "--pin", pin, "--ops", ops], cwd=SETUP, capture_output=True, text=True, env=env())
    return p.returncode, json.loads(p.stdout)


def synth(src, dst):
    shutil.copytree(src, dst); shutil.copytree(src + ".exec", dst + ".exec")
    open(f"{dst}.exec/SYNTHETIC_COPY.txt", "w").write("synthetic copy for an ops test; not a real store\n")


def recheckpoint(out):
    subprocess.run([PY, "-I", "-B", f"{cl.IMPL}/supervise.py", "checkpoint", "--out", out], capture_output=True, text=True)


def main(OUT):
    OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True); R = dict(started=cd.now())
    # T1
    s1, o1 = f"{OUT}/T1", f"{OUT}/T1_ops"; rc, r = chunk(s1, o1, "--only", *SIX)
    L = cl.ledger(s1); e = list(L["starts"])[0]; row = [x for x in cl.sv.charges(s1)["executions"] if x["exec_id"] == e][0]
    R["T1"] = dict(rc=rc, post_clear=r.get("post_clear") if isinstance(r, dict) else r, kind=row["kind"],
                   ok=rc == 0 and isinstance(r, dict) and r["post_clear"] and row["kind"] == "exact")
    # T2
    rc, r = chunk(s1, o1, "--only", *SIX)
    pre = sorted(f for f in os.listdir(o1) if f.startswith("clearance_pre_"))[-1]; pre = json.load(open(f"{o1}/{pre}"))
    R["T2"] = dict(rc=rc, pre_checkpoint=pre["checkpoint"]["state"], ok=rc == 0 and pre["checkpoint"]["state"] == "matches last checkpoint" and pre["clear"])
    # T3
    holder = subprocess.Popen([PY, "-c", f"import fcntl,time;f=open('{o1}/launch.lock','a');fcntl.flock(f,fcntl.LOCK_EX);print('held',flush=True);time.sleep(20)"], stdout=subprocess.PIPE, text=True)
    holder.stdout.readline(); n0 = len(cl.ledger(s1)["starts"]); rc, r = chunk(s1, o1, "--only", *SIX); holder.kill(); holder.wait()
    R["T3"] = dict(rc=rc, out=r, new_executions=len(cl.ledger(s1)["starts"]) - n0, ok=rc == 11 and len(cl.ledger(s1)["starts"]) == n0)
    # T4
    s4, o4 = f"{OUT}/T4", f"{OUT}/T4_ops"; p = chunk(s4, o4, bg=True)
    t0 = time.time()
    while time.time() - t0 < 120 and not os.path.exists(f"{s4}.exec/executions.jsonl"):
        time.sleep(0.2)
    time.sleep(10); st = [o for o in cl.strict_jsonl(f"{s4}.exec/executions.jsonl")[0] if o["event"] == "start"][-1]
    os.kill(st["pid"], signal.SIGKILL); out4 = p.communicate()[0]
    try:
        r4 = json.loads(out4)
    except ValueError:
        r4 = out4[-600:]
    post = sorted(f for f in os.listdir(o4) if f.startswith("clearance_post_"))[-1]; post = json.load(open(f"{o4}/{post}"))
    row = [x for x in post["budget"]["executions"] if x["exec_id"] == st["exec_id"]][0]
    rc2, r2 = chunk(s4, o4)
    recs = [json.loads(l)["record"] for l in open(f"{s4}/records/A.jsonl")]
    att2 = [x for x in recs if x["execution"]["attempt"] == 2]
    R["T4"] = dict(first=r4 if isinstance(r4, str) else {k: r4.get(k) for k in ("supervisor_rc", "post_clear", "stop")}, killed_row=row,
                   second_rc=rc2, second_clear=r2.get("post_clear") if isinstance(r2, dict) else r2, records=len(recs), attempt2=len(att2),
                   ok=isinstance(r4, dict) and r4["post_clear"] and row["charged_s"] >= row["supervisor_s"] and row["kind"].startswith("conservative")
                   and rc2 == 0 and isinstance(r2, dict) and r2["post_clear"] and len(recs) == 300 and len(att2) == 1)
    # T5
    s5 = f"{OUT}/T5_SYNTHETIC"; synth(s1, s5); open(f"{s5}.exec/executions.jsonl", "a").write("{not json\n"); recheckpoint(s5)
    rc, r = check(s5, f"{OUT}/T5_ops"); R["T5"] = dict(rc=rc, stop=r["stop"], ok=rc == 12 and any("malformed" in x for x in r["stop"]))
    # T6
    s6 = f"{OUT}/T6_SYNTHETIC"; synth(s1, s6); sl = subprocess.Popen(["setsid", "sleep", "120"]); time.sleep(0.5)
    sid = int(subprocess.run(["ps", "-o", "sid=", "-p", str(sl.pid)], capture_output=True, text=True).stdout.strip() or 0)
    if sid == 0:
        sid = [p for p in os.listdir("/proc") if p.isdigit() and (cl.proc_info(int(p)) or {}).get("cmd", "") == "sleep 120"]
        sid = cl.proc_info(int(sid[0]))["sid"] if sid else -1
    E = cl.strict_jsonl(f"{s6}.exec/executions.jsonl")[0]
    with open(f"{s6}.exec/executions.jsonl", "w") as fh:
        for o in E:
            if o["event"] == "start" and o is [x for x in E if x["event"] == "start"][0]:
                o = dict(o, sid=sid, synthetic="sid replaced by a live session for test T6")
            fh.write(json.dumps(o) + "\n")
    recheckpoint(s6); rc, r = check(s6, f"{OUT}/T6_ops")
    k = subprocess.run([PY, "-I", "-B", f"{HERE}/clearance.py", "contain", "--out", s6, "--ops", f"{OUT}/T6_ops"], cwd=SETUP, capture_output=True, text=True, env=env())
    kc = json.loads(k.stdout); sl.wait(timeout=10) if sl.poll() is None else None
    rc_after, r_after = check(s6, f"{OUT}/T6_ops")
    R["T6"] = dict(rc=rc, stop=r["stop"], contain_rc=k.returncode, contained=kc.get("contained"), killed=len(kc.get("killed", [])),
                   live_after=r_after["inactivity"]["live_sessions"],
                   ok=rc == 12 and any("live processes in recorded sessions" in x for x in r["stop"]) and k.returncode == 0 and kc["contained"]
                   and not r_after["inactivity"]["live_sessions"])
    # T7
    s7 = f"{OUT}/T7_SYNTHETIC"; synth(s1, s7)
    cd._append(f"{s7}.exec/supervisor.jsonl", dict(t=time.time(), utc=cd.now(), event="launch", synthetic="launch without a driver execution, test T7"))
    cd._append(f"{s7}.exec/supervisor.jsonl", dict(t=time.time(), utc=cd.now(), event="end", rc=0, synthetic=True)); recheckpoint(s7)
    rc, r = check(s7, f"{OUT}/T7_ops"); R["T7"] = dict(rc=rc, stop=r["stop"], ok=rc == 12 and any("without a driver execution" in x for x in r["stop"]))
    # T8
    s8 = f"{OUT}/T8_SYNTHETIC"; synth(s1, s8); bt = cl.btime(); ts = bt - 1000.0
    cd._append(f"{s8}.exec/supervisor.jsonl", dict(t=ts - 1, utc="synthetic", event="launch", synthetic="earlier-boot execution, test T8"))
    cd._append(f"{s8}.exec/supervisor.jsonl", dict(t=ts + 5, utc="synthetic", event="end", rc=-9, synthetic=True))
    cd._append(f"{s8}.exec/executions.jsonl", dict(event="start", exec_id="synthetic-old-boot", pid=999999, sid=999999, boot_id="synthetic-earlier-boot", t=ts,
                                                  utc="synthetic", pas="A", heartbeat_s=15, synthetic="test T8"))
    recheckpoint(s8); rc, r = check(s8, f"{OUT}/T8_ops")
    row = [x for x in r["budget"]["executions"] if x["exec_id"] == "synthetic-old-boot"][0]
    R["T8"] = dict(rc=rc, row=row, stop=r["stop"], ok=abs(row["conservative_s"] - 1000.0) < 1 and row["kind"] == "conservative to later boot" and row["supervisor_s"] < 30 and row["charged_s"] >= 999)
    # T9
    hold = subprocess.Popen([PY, "-c", f"import time;f=open('{s1}/log.jsonl');print('open',flush=True);time.sleep(30)"], stdout=subprocess.PIPE, text=True)
    hold.stdout.readline(); rc, r = check(s1, o1); hold.kill(); hold.wait()
    R["T9"] = dict(rc=rc, stop=r["stop"], ok=rc == 12 and any("unidentified processes" in x for x in r["stop"]))
    # T10
    rc, r = check("/home/claude/torus_production/RUN", f"{OUT}/T10_ops", BPROD, PIN_PROD)
    R["T10"] = dict(rc=rc, clear=r["clear"], remaining=r["budget"]["remaining_s"], pin=r["code_and_pin"], store=r["store"],
                    ok=rc == 0 and r["clear"] and r["budget"]["remaining_s"] == 86400.0 and not os.path.exists("/home/claude/torus_production/RUN"))
    R["left_processes"] = subprocess.run(["pgrep", "-af", "cohort_driver.py|supervise.py|run_chunk.py"], capture_output=True, text=True).stdout.strip()
    R["all_ok"] = all(R[f"T{i}"]["ok"] for i in range(1, 11))
    json.dump(R, open(f"{OUT}/OPS_TESTS_D9.json", "w"), indent=1, default=str)
    print(json.dumps({k: R[k]["ok"] for k in R if k.startswith("T")}), R["all_ok"])


if __name__ == "__main__":
    main(sys.argv[1])
