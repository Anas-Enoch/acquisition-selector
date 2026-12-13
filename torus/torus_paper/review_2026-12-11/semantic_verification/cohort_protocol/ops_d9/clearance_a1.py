#!/usr/bin/env python3
"""clearance.py — D9 operational safeguards for the TORUS production audit (OPS_SUPPLEMENT_D9_v1.md).
External to driver v1.1: it imports the qualified driver's helpers read-only and changes no driver, supervisor or frozen file.
usage:
  clearance.py check   --out RUN --bindings B --pin SHA --ops OPS [--phase pre|post] [--budget 86400]   (exit 0 clear, 12 stop)
  clearance.py contain --out RUN --ops OPS                                                         (exit 0 contained, 12 stop)
The ops ledger OPS/ops_ledger.jsonl records every check, confirmation and containment with its time."""
import argparse, hashlib, json, os, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
IMPL = os.path.join(os.path.dirname(HERE), "driver_v1_1", "impl"); sys.path.insert(0, IMPL)
import cohort_driver as cd                                              # noqa: E402
import supervise as sv                                                  # noqa: E402

PRE_RUN = os.path.join(os.path.dirname(HERE), "driver_v1_1", "DRIVER_v1_1_PRE_RUN.sha256")
ROOT_PREFIX = "torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/"
COHORT = os.path.dirname(HERE)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
LAUNCH_TO_START_S = 60


def btime():
    for l in open("/proc/stat"):
        if l.startswith("btime"):
            return int(l.split()[1])


def strict_jsonl(path):
    """every non-empty line must parse; returns (objects, problems)"""
    objs, probs = [], []
    if not os.path.exists(path):
        return objs, probs
    raw = open(path, "rb").read()
    if raw and not raw.endswith(b"\n"):
        probs.append(f"{os.path.basename(path)}: last line not terminated")
    for i, l in enumerate(raw.split(b"\n"), 1):
        if l.strip():
            try:
                objs.append(json.loads(l))
            except ValueError:
                probs.append(f"{os.path.basename(path)}: line {i} malformed")
    return objs, probs


def ancestors():
    out, p = set(), os.getpid()
    while p > 1:
        out.add(p)
        try:
            st = open(f"/proc/{p}/stat").read(); p = int(st[st.rfind(")") + 2:].split()[1])
        except OSError:
            break
    return out


def proc_info(pid):
    try:
        st = open(f"/proc/{pid}/stat").read(); f = st[st.rfind(")") + 2:].split()
        cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace").strip()
        return dict(pid=pid, state=f[0], ppid=int(f[1]), sid=int(f[3]), cmd=cmd[:200])
    except (OSError, IndexError):
        return None


def referencing(paths, words):
    """processes (not this one or its ancestors) whose command line, working folder or open files touch the audit"""
    me = ancestors(); hits = []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) in me:
            continue
        pid = int(d); info = proc_info(pid)
        if not info or info["state"] in ("Z", "X"):
            continue
        why = [w for w in words if w in info["cmd"]]
        try:
            cwd = os.readlink(f"/proc/{pid}/cwd")
            why += [f"cwd {cwd}" for p in paths if cwd.startswith(p)]
        except OSError:
            pass
        try:
            for fd in os.listdir(f"/proc/{pid}/fd"):
                try:
                    t = os.readlink(f"/proc/{pid}/fd/{fd}")
                except OSError:
                    continue
                if any(t.startswith(p) for p in paths):
                    why.append(f"open {t}")
        except OSError:
            pass
        if why:
            info["why"] = sorted(set(why))[:5]; hits.append(info)
    return hits


def ops_log(ops, **kw):
    os.makedirs(ops, exist_ok=True); o = dict(t=time.time(), utc=cd.now(), **kw); cd._append(f"{ops}/ops_ledger.jsonl", o); return o


def ledger(out):
    """B2: the execution and supervisor ledgers, strictly"""
    xdir = out.rstrip("/") + ".exec"; probs = []
    E, p1 = strict_jsonl(f"{xdir}/executions.jsonl"); S, p2 = strict_jsonl(f"{xdir}/supervisor.jsonl"); probs += p1 + p2
    starts, closes = {}, {}
    for o in E:
        ev = o.get("event"); e = o.get("exec_id")
        if ev == "start":
            if e in starts:
                probs.append(f"execution {e}: two start lines")
            if not all(k in o for k in ("pid", "sid", "boot_id", "t")):
                probs.append(f"execution {e}: start line incomplete")
            starts[e] = o
        elif ev in ("end", "confirmed inactive"):
            if e not in starts:
                probs.append(f"execution {e}: {ev} without start")
            elif e in closes:
                probs.append(f"execution {e}: closed twice")
            elif o["t"] < starts[e]["t"]:
                probs.append(f"execution {e}: {ev} before start")
            closes[e] = o
        else:
            probs.append(f"unknown execution event {ev!r}")
    launches = [o for o in S if o.get("event") == "launch"]; ends = [o for o in S if o.get("event") == "end"]
    # pair supervisor launches and ends in order; every launch must be followed by a driver start within 60 s
    seq = [o for o in S if o.get("event") in ("launch", "end")]
    open_launch = None; unended = []
    for o in seq:
        if o["event"] == "launch":
            if open_launch is not None:
                unended.append(open_launch)
            open_launch = o
        else:
            if open_launch is None:
                probs.append("supervisor end without launch")
            open_launch = None
    if open_launch is not None:
        unended.append(open_launch)
    st_sorted = sorted(starts.values(), key=lambda s: s["t"])
    used = set()
    for L in launches:
        m = [s for s in st_sorted if L["t"] <= s["t"] <= L["t"] + LAUNCH_TO_START_S and s["exec_id"] not in used]
        if not m:
            probs.append(f"supervisor launch at {L['utc']} without a driver execution")
        else:
            used.add(m[0]["exec_id"])
    for s in st_sorted:
        if s["exec_id"] not in used:
            probs.append(f"driver execution {s['exec_id']} without a supervisor launch")
    return dict(starts=starts, closes=closes, launches=launches, unended_launches=unended, problems=probs)


def inactivity(out, L):
    """B2: every recorded session inactive (ended ones included); no unidentified process touching the audit"""
    boot = cd.boot_id(); live = {}
    for e, s in L["starts"].items():
        if s.get("boot_id") == boot:
            m = cd.session_members(s["sid"])
            if m:
                live[e] = [proc_info(p) for p in m]
    known = {p["pid"] for v in live.values() for p in v if p}
    paths = [os.path.abspath(out), os.path.abspath(out.rstrip("/") + ".exec"), IMPL]
    refs = [p for p in referencing(paths, ["cohort_driver.py", "supervise.py", "run_chunk.py"]) if p["pid"] not in known]
    return dict(boot_id=boot, btime=btime(), live_sessions=live, unidentified=refs)


def conservative_budget(out, L, ops, budget, confirm=True):
    """B1: per execution, exact when it ended itself; otherwise start to the earliest reliable proof of inactivity
    (a confirmed-inactive line, a later boot's start, or this check's own confirmation); the larger of this and the
    supervisor's estimate is charged"""
    sup = {r["exec_id"]: r for r in sv.charges(out, budget)["executions"]}
    boot, bt, now = cd.boot_id(), btime(), time.time(); rows, probs = [], []
    O, _ = strict_jsonl(f"{ops}/ops_ledger.jsonl")
    opsconf, contained = {}, {}
    for o in O:
        if o.get("event") == "confirmed inactive":
            opsconf.setdefault(o["exec_id"], o["t"])
            if o.get("how") == "contained by clearance":
                contained[o["exec_id"]] = max(contained.get(o["exec_id"], 0), o["t"])      # amendment A1
    for e, s in sorted(L["starts"].items(), key=lambda kv: kv[1]["t"]):
        c = L["closes"].get(e); bounds = []
        if c and c["event"] == "end":
            charge, kind = c["t"] - s["t"], "exact"
        else:
            if c:
                bounds.append(("confirmed inactive (ledger)", c["t"]))
            if s.get("boot_id") != boot:
                if bt < s["t"]:
                    probs.append(f"execution {e}: current boot time precedes its start; no defensible bound")
                else:
                    bounds.append(("later boot", float(bt)))
            if e in opsconf:
                bounds.append(("confirmed inactive (ops)", opsconf[e]))
            if not bounds:
                if s.get("boot_id") == boot and cd.session_members(s["sid"]):
                    probs.append(f"execution {e}: active"); bounds.append(("active, charged to now", now))
                elif confirm:
                    ops_log(ops, event="confirmed inactive", exec_id=e, sid=s["sid"], how="session empty on this boot"); bounds.append(("confirmed inactive (ops, now)", now))
                else:
                    bounds.append(("now", now))
            src, tb = min(bounds, key=lambda b: b[1]); charge, kind = tb - s["t"], f"conservative to {src}"
        if e in contained and contained[e] - s["t"] > charge:                          # amendment A1: survivors charged through containment
            charge, kind = contained[e] - s["t"], kind + "; survivors charged through containment"
        if charge < 0:
            probs.append(f"execution {e}: negative charge; clock not reliable")
        sc = sup.get(e, {}).get("charge_s", 0.0)
        rows.append(dict(exec_id=e, pas=s.get("pas"), start=s["utc"], conservative_s=round(charge, 3), supervisor_s=sc, charged_s=round(max(charge, sc), 3), kind=kind))
    used_c = sum(r["charged_s"] for r in rows); used_s = sum(r["supervisor_s"] for r in rows)
    if any(t > now + 5 for t in [s["t"] for s in L["starts"].values()] + [c["t"] for c in L["closes"].values()]):
        probs.append("ledger time after the current clock")
    return dict(executions=rows, used_conservative_s=round(used_c, 3), used_supervisor_s=round(used_s, 3), budget_s=budget,
                remaining_s=round(budget - max(used_c, used_s), 3), problems=probs)


def checkpoint_state(out, L):
    xdir = out.rstrip("/") + ".exec"; C, probs = strict_jsonl(f"{xdir}/checkpoints.jsonl")
    if not os.path.isdir(out):
        return dict(state="no store", problems=probs)
    if not C:
        return dict(state="no checkpoint", problems=probs + (["store exists without a checkpoint"] if L["starts"] else []))
    last = C[-1]; base = os.path.dirname(out.rstrip("/"))
    cur = {}
    for root in (out, xdir):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f != "checkpoints.jsonl":
                    p = os.path.join(d, f); cur[os.path.relpath(p, base)] = sha(p)
    changed = sorted(p for p in set(cur) | set(last["files"]) if cur.get(p) != last["files"].get(p))
    later = [e for e, s in L["starts"].items() if s["t"] > last["t"]]
    explained = bool(later)
    return dict(state="matches last checkpoint" if not changed else ("changed after an execution that followed the checkpoint" if explained else "changed without explanation"),
                last_checkpoint=last["utc"], changed=changed[:20], n_changed=len(changed),
                problems=probs + ([] if (not changed or explained) else ["store or ledger changed after the last checkpoint without an execution"]))


def code_and_pin(bindings, pin):
    probs = []
    for l in open(PRE_RUN):
        if l.startswith("#") or not l.strip():
            continue
        h, p = l.rstrip("\n").split("  ", 1); f = os.path.join(COHORT, p[len(ROOT_PREFIX):])
        if not os.path.isfile(f) or sha(f) != h:
            probs.append(f"driver v1.1 file differs: {p[len(ROOT_PREFIX):]}")
    h = sha(bindings)
    if h != pin:
        probs.append(f"bindings hash {h} differs from the pin")
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    v = subprocess.run([sys.executable, "-I", "-B", os.path.join(IMPL, "cohort_driver.py"), "verify", "--bindings", bindings], capture_output=True, text=True, env=e)
    if v.returncode != 0:
        probs.append(f"verify exit {v.returncode}")
    if os.environ.get("TORUS_DRIVER_QUAL_MOCKS"):
        probs.append("mock variable set in the environment")
    return dict(bindings_sha256=h, verify_rc=v.returncode, problems=probs)


def store_status(out):
    if not os.path.isdir(out):
        return None
    res = {}
    for f in sorted(os.listdir(f"{out}/records")) if os.path.isdir(f"{out}/records") else []:
        pas = f[:-6]; by = {}
        recs = [json.loads(l)["record"] for l in open(f"{out}/records/{f}") if l.strip()]
        for r in recs:
            k = (r["kind"], r["execution"]["status"]); by[f"{k[0]} | {k[1]}"] = by.get(f"{k[0]} | {k[1]}", 0) + 1
        cl = [json.loads(l)["key"] for l in open(f"{out}/claims/{pas}.jsonl") if l.strip()] if os.path.exists(f"{out}/claims/{pas}.jsonl") else []
        term = {cd.canon([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")]) for r in recs}
        q = sum(1 for l in open(f"{out}/quarantine/{pas}.jsonl") if l.strip()) if os.path.exists(f"{out}/quarantine/{pas}.jsonl") else 0
        res[pas] = dict(terminal=len(recs), by_kind_status=by, open_claims=len({c for c in cl if c not in term}), quarantined=q)
    return res


def check(a):
    L = ledger(a.out); I = inactivity(a.out, L); B = conservative_budget(a.out, L, a.ops, a.budget)
    C = checkpoint_state(a.out, L); P = code_and_pin(a.bindings, a.pin)
    stop = list(L["problems"]) + B["problems"] + C["problems"] + P["problems"]
    if I["live_sessions"]:
        stop.append(f"live processes in recorded sessions: {sorted(I['live_sessions'])}")
    if I["unidentified"]:
        stop.append(f"unidentified processes touching the audit: {[p['pid'] for p in I['unidentified']]}")
    res = dict(phase=a.phase, clear=not stop, stop=stop, ledger=dict(executions=len(L["starts"]), closed=len(L["closes"]), launches=len(L["launches"]),
               unended_launches=len(L["unended_launches"])), inactivity=I, budget=B, checkpoint=C, code_and_pin=P, store=store_status(a.out))
    ops_log(a.ops, event=f"clearance {a.phase}", clear=res["clear"], stop=stop, remaining_s=B["remaining_s"], used_conservative_s=B["used_conservative_s"])
    return res


def contain(a):
    """B2: identify and contain survivors of recorded sessions on this boot; anything else stops"""
    L = ledger(a.out); I = inactivity(a.out, L); killed = []
    if I["unidentified"]:
        ops_log(a.ops, event="containment refused", unidentified=I["unidentified"])
        return dict(contained=False, reason="unidentified processes; identity uncertain", unidentified=I["unidentified"])
    for e, procs in I["live_sessions"].items():
        for p in procs:
            if p:
                try:
                    os.kill(p["pid"], signal.SIGKILL); killed.append(dict(exec_id=e, **p))
                except ProcessLookupError:
                    pass
    t0 = time.time()
    while time.time() - t0 < cd.GRACE_S and any(cd.session_members(L["starts"][e]["sid"]) for e in I["live_sessions"]):
        time.sleep(0.2)
    remain = {e: cd.session_members(L["starts"][e]["sid"]) for e in I["live_sessions"]}
    ok = not any(remain.values())
    for e in I["live_sessions"]:
        if ok:
            ops_log(a.ops, event="confirmed inactive", exec_id=e, sid=L["starts"][e]["sid"], how="contained by clearance")
    ops_log(a.ops, event="containment", killed=killed, contained=ok)
    return dict(contained=ok, killed=killed, remaining=remain)


def main(argv=None):
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="action", required=True)
    c = sp.add_parser("check"); c.add_argument("--out", required=True); c.add_argument("--bindings", required=True); c.add_argument("--pin", required=True)
    c.add_argument("--ops", required=True); c.add_argument("--phase", default="pre", choices=["pre", "post"]); c.add_argument("--budget", type=float, default=86400.0)
    k = sp.add_parser("contain"); k.add_argument("--out", required=True); k.add_argument("--ops", required=True)
    a = ap.parse_args(argv)
    if a.action == "check":
        r = check(a); print(json.dumps(r, indent=1, default=str)); return 0 if r["clear"] else 12
    r = contain(a); print(json.dumps(r, indent=1, default=str)); return 0 if r["contained"] else 12


if __name__ == "__main__":
    sys.exit(main())
