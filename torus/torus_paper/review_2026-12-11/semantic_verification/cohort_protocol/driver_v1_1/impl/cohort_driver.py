#!/usr/bin/env python3
"""cohort_driver.py — TORUS cohort driver v1.1 (driver specification v1 with errata E1–E3; correction specification v1.1, D8).

Dispatches the frozen components over passes A–D, writes torus-cohort-record/1 records (schema v1.1) into an append-only
store, and hands the store to the qualified aggregation (v1 with correction C1). It adds no scientific endpoint.
usage:
  cohort_driver.py verify    --bindings B
  cohort_driver.py plan      --bindings B --pass P
  cohort_driver.py run       --bindings B --pass P --out D [--max-seconds T] [--deadline EPOCH] [--only FILE ...]
  cohort_driver.py cleanup   --out D
  cohort_driver.py status    --out D
  cohort_driver.py aggregate --bindings B --out D
Mocks (qualification only): the environment variable TORUS_DRIVER_QUAL_MOCKS names a JSON file of mocks; it is refused unless the
bindings' mode is "qualification"."""
import argparse, ctypes, hashlib, inspect, json, multiprocessing as mp, os, platform, signal, sys, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drv_components as dc                                             # noqa: E402

SCHEMA = "torus-cohort-record/1"
PRODUCER = {"endpoint": ("cohort wrapper v0.3", "wrapper_manifest_sha256"), "comparator": ("extraction script v3 with frozen harness v3", "extraction_script_sha256")}
for _k in ("steady", "reconstruction", "layer1", "manifest", "l1g"):
    PRODUCER[_k] = ("frozen harness v3", "harness_manifest_sha256")
ORDER_A = [("reconstruction", None), ("manifest", None), ("endpoint", "a"), ("endpoint", "b"), ("steady", "a"), ("steady", "b")]
COMPONENT_ROLES = {"endpoint": ["wrapper_cw_endpoint", "wrapper_cw_exact", "harness_sv_core", "harness_sv_contract", "exact_census"],
                   "steady": ["harness_sv_core", "harness_sv_contract", "exact_census"], "manifest": ["harness_sv_core", "harness_sv_contract"],
                   "reconstruction": ["wrapper_cw_accept", "item3_code", "exact_census", "harness_sv_core", "harness_sv_contract"],
                   "layer1": ["harness_sv_core", "reader_x"], "l1g": ["harness_sv_scan", "reason_table"],
                   "comparator": ["harness_sv_export", "harness_sv_core", "harness_sv_contract", "harness_run_qualification_v3"]}


class DriverError(Exception):
    pass


class DuplicateRecord(DriverError):
    pass


class ExecutionActive(DriverError):
    pass


# ------------------------------------------------------------------------------- v1.1 B1/B2: containment and evidence
HEARTBEAT_S, GRACE_S, PR_SET_PDEATHSIG = 15, 5, 1


def _pdeathsig(parent_pid):
    """B1.4: the calling child is killed when its parent dies; it exits at once if the parent is already gone"""
    try:
        ctypes.CDLL(None, use_errno=True).prctl(PR_SET_PDEATHSIG, signal.SIGKILL, 0, 0, 0)
    except Exception:
        pass
    if os.getppid() != parent_pid:
        os._exit(0)


def boot_id():
    try:
        return open("/proc/sys/kernel/random/boot_id").read().strip()
    except OSError:
        return None


def session_members(sid):
    """pids of live (not zombie) processes whose session id is sid, read from /proc"""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            st = open(f"/proc/{d}/stat").read()
        except OSError:
            continue
        f = st[st.rfind(")") + 2:].split()
        if int(f[3]) == sid and f[0] not in ("Z", "X"):
            out.append(int(d))
    return sorted(out)


class Exec:
    """B1/B2 execution evidence in <out>.exec/ (a sibling of the store)"""

    def __init__(self, out):
        self.dir = out.rstrip("/") + ".exec"; os.makedirs(f"{self.dir}/heartbeat", exist_ok=True)
        self.path = f"{self.dir}/executions.jsonl"

    def lines(self):
        if not os.path.exists(self.path):
            return []
        out = []
        for l in open(self.path, "rb").read().split(b"\n"):
            if l.strip():
                try:
                    out.append(json.loads(l))
                except ValueError:
                    pass
        return out

    def append(self, o):
        _append(self.path, o)

    def unconfirmed(self, own=None):
        L = self.lines(); closed = {l["exec_id"] for l in L if l["event"] in ("end", "confirmed inactive")}
        return [l for l in L if l["event"] == "start" and l["exec_id"] not in closed and l["exec_id"] != own]


def live_members(start, own_sid=None):
    if start.get("boot_id") != boot_id() or start["sid"] == own_sid:
        return []
    return session_members(start["sid"])


def wait_inactive(start, own_sid=None, grace=GRACE_S):
    t = time.time()
    while True:
        live = live_members(start, own_sid)
        if not live or time.time() - t >= grace:
            return live
        time.sleep(0.2)


def _heartbeat(path, parent):
    _pdeathsig(parent); n = 0
    while True:
        _append(path, dict(t=time.time(), utc=now(), n=n)); n += 1
        time.sleep(HEARTBEAT_S)
        if os.getppid() != parent:
            os._exit(0)


def cleanup(out):
    """B1.6: kill every process of each unconfirmed earlier execution's session and confirm that none remains"""
    X = Exec(out); own = os.getsid(0); res = []
    for s in X.unconfirmed():
        live = live_members(s, own); killed = 0
        for pid in live:
            try:
                os.kill(pid, signal.SIGKILL); killed += 1
            except ProcessLookupError:
                pass
        left = wait_inactive(s, own)
        if left:
            res.append(dict(exec_id=s["exec_id"], confirmed=False, remaining=left)); continue
        X.append(dict(event="confirmed inactive", exec_id=s["exec_id"], status="cleaned" if killed else "lost", killed=killed, t=time.time(), utc=now(), by="cleanup"))
        res.append(dict(exec_id=s["exec_id"], confirmed=True, killed=killed))
    return res


def strip_guard(g):
    return None if g is None else {k: v for k, v in g.items() if k != "t_compare_start_ns"}


def guard_summary(guard, acked, died=None):
    """B3.4: the record's deterministic guard evidence, as engine v4.5's guard_fields without its times"""
    if guard is None:
        return dict(guard_status="not_completed", phase="analysis" if acked else "preflight",
                    reason=died or "preflight time limit reached with no stored result", content=None)
    if "guard_error" in guard:
        return dict(guard_status="not_completed", phase="comparison", reason="error: " + str(guard["guard_error"]), content=strip_guard(guard))
    return dict(guard_status=guard.get("guard_status"), phase="analysis" if acked else "preflight", reason=None, content=strip_guard(guard))


class StoreCorruption(DriverError):
    pass


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


def record_id(r):
    r = json.loads(json.dumps(r)); r.pop("record_id", None)
    for k in ("seconds", "error", "attempt"):
        r.get("execution", {}).pop(k, None)
    return hashlib.sha256(canon(r).encode()).hexdigest()


def key_of(r):
    return canon([r["kind"], (r.get("engine") or {}).get("name"), r.get("file", r.get("path")), r.get("contract")])


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def driver_manifest():
    lines = "".join(f"{dc.sha(os.path.join(HERE, f))}  {f}\n" for f in sorted(os.listdir(HERE)) if f.endswith(".py"))
    return hashlib.sha256(lines.encode()).hexdigest()


def _append(path, obj):
    with open(path, "ab") as fh:
        if fh.tell() > 0:
            with open(path, "rb") as rf:
                rf.seek(-1, 2); last = rf.read(1)
            if last != b"\n":
                fh.write(b"\n")
        fh.write((json.dumps(obj, sort_keys=True) + "\n").encode()); fh.flush(); os.fsync(fh.fileno())


class Log:
    def __init__(self, out):
        self.path = f"{out}/log.jsonl"

    def __call__(self, event, **kw):
        _append(self.path, dict(t=now(), event=event, **kw))


# ------------------------------------------------------------------------------------------------------------- store
class Store:
    """driver specification v1, section 5: append-only record and claim files; torn tail quarantined; corruption refused"""

    def __init__(self, out, pas, log):
        self.out, self.pas, self.log = out, pas, log
        for d in ("records", "claims", "quarantine", "guard"):
            os.makedirs(f"{out}/{d}", exist_ok=True)
        self.rec, self.cl, self.qu = f"{out}/records/{pas}.jsonl", f"{out}/claims/{pas}.jsonl", f"{out}/quarantine/{pas}.jsonl"
        self.gd = f"{out}/guard/{pas}.jsonl"
        self.terminal, self.claims, self.guards = {}, {}, []

    def _lines(self, path, kind):
        if not os.path.exists(path):
            return []
        data = open(path, "rb").read(); parts = data.split(b"\n"); tail = parts[-1]; body = parts[:-1]
        if tail:
            try:
                json.loads(tail); body.append(tail)                     # complete, newline missing: kept; the next append adds it
            except ValueError:
                _append(self.qu, dict(t=now(), file=os.path.basename(path), torn_bytes=tail.decode("utf-8", "replace")))
                with open(path, "r+b") as fh:
                    fh.truncate(len(data) - len(tail)); fh.flush(); os.fsync(fh.fileno())
                self.log("quarantine", store=os.path.basename(path), kind=kind, bytes=len(tail))
        return body

    def load(self):
        self.terminal, self.claims = {}, {}
        for i, line in enumerate(self._lines(self.rec, "records")):
            try:
                o = json.loads(line); r = o["record"]
            except (ValueError, KeyError, TypeError):
                raise StoreCorruption(f"store corruption: records/{self.pas}.jsonl line {i + 1} unreadable")
            if o.get("record_id") != record_id(r) or r.get("record_id") != o.get("record_id"):
                raise StoreCorruption(f"store corruption: records/{self.pas}.jsonl line {i + 1}: record_id does not match its record")
            k = key_of(r)
            if k in self.terminal:
                raise StoreCorruption(f"store corruption: two terminal records for {k}")
            self.terminal[k] = r
        for i, line in enumerate(self._lines(self.cl, "claims")):
            try:
                c = json.loads(line)
            except ValueError:
                raise StoreCorruption(f"store corruption: claims/{self.pas}.jsonl line {i + 1} unreadable")
            self.claims[c["key"]] = self.claims.get(c["key"], 0) + 1
        self.guards = []
        for i, line in enumerate(self._lines(self.gd, "guard")):
            try:
                self.guards.append(json.loads(line))
            except ValueError:
                raise StoreCorruption(f"store corruption: guard/{self.pas}.jsonl line {i + 1} unreadable")
        return self

    def guard(self, event, **kw):
        o = dict(event=event, utc=now(), **kw); _append(self.gd, o); self.guards.append(o)

    def claim(self, key, attempt):
        _append(self.cl, dict(key=key, attempt=attempt, pid=os.getpid(), started=now()))
        self.claims[key] = self.claims.get(key, 0) + 1

    def write(self, r):
        k = key_of(r)
        if k in self.terminal:
            raise DuplicateRecord(f"a terminal record exists for {k}")
        _append(self.rec, dict(record_id=r["record_id"], record=r)); self.terminal[k] = r

    def open_claims(self):
        return sorted(k for k in self.claims if k not in self.terminal)


# ---------------------------------------------------------------------------------------------------------- children
class _Q:
    def __init__(self, conn):
        self.conn = conn

    def put(self, m):
        self.conn.send(("msg", m))


class _Ack:
    def wait(self, *a):
        return True


def _target(conn, fn, args, mock, driver_pid):
    _pdeathsig(driver_pid)
    try:
        if mock:
            kind = mock["mock"]
            if kind == "sleep":
                time.sleep(mock.get("seconds", 60))
            elif kind == "raise":
                raise RuntimeError("mock crash")
            elif kind == "exit137":
                os._exit(137)
            elif kind in ("kill_driver",) and mock.get("_attempt") in mock.get("attempts", [1]):
                os.kill(driver_pid, signal.SIGKILL); os._exit(0)
            elif kind == "spawn_grandchild":
                if os.fork() == 0:
                    time.sleep(mock.get("seconds", 120)); os._exit(0)
                time.sleep(mock.get("seconds", 120))
        res = fn(*args)
        if mock and mock["mock"] == "layer1_norow":
            res["blocks"]["L1-C"]["verdict"] = "FAIL"; res["blocks"]["L1-C"]["outcomes"]["reference_disagreement"] = max(1, res["blocks"]["L1-C"]["outcomes"]["reference_disagreement"])
        if mock and mock["mock"] == "layer3_r5":
            res["L3"]["L3-E"] = "NOT APPLICABLE"
        conn.send(("ok", res))
    except BaseException as e:
        try:
            conn.send(("raise", f"{type(e).__name__}: {e}"[:400]))
        except Exception:
            os._exit(3)


def run_child(fn, args, limit, mock=None):
    """(status, result, error, seconds) of fn(*args) in a forked child (section 5)"""
    ctx = mp.get_context("fork"); a, b = ctx.Pipe(duplex=False); t0 = time.time()
    if mock and mock["mock"] == "sleep":
        limit = mock.get("limit", limit)
    p = ctx.Process(target=_target, args=(b, fn, args, mock, os.getpid())); p.start(); b.close()
    while True:
        if a.poll(0.05):
            try:
                tag, val = a.recv()
            except EOFError:
                p.join(); return "crash", None, f"worker died (exit code {p.exitcode})", time.time() - t0
            p.join(10)
            if p.is_alive():
                p.kill(); p.join()
            return ("completed", val, None, time.time() - t0) if tag == "ok" else ("crash", None, val, time.time() - t0)
        if not p.is_alive() and not a.poll(0.2):
            p.join(); return "crash", None, f"worker died (exit code {p.exitcode})", time.time() - t0
        if time.time() - t0 > limit:
            p.kill(); p.join(); return "time limit", None, f"limit {limit:.0f} s", time.time() - t0


def _mock_worker(conn, ack, m, driver_pid):
    """qualification mock guard_timing (correction specification §5): the engine v4.5 worker protocol with set timings"""
    time.sleep(m.get("pre_s", 0)); t_cmp = time.monotonic_ns(); time.sleep(m.get("cmp_s", 0))
    g = dict(guard_status="completed", exact_zero_float_nonzero=[], float_zero_exact_nonzero=[], guard_uncomparable=[], guard_pairs=0, mock=True,
             t_compare_start_ns=t_cmp)
    conn.send(("msg", dict(type="guard", guard=g)))
    ack.wait()
    if m.get("observe"):
        seen = False
        for l in open(m["_guard_path"], "rb").read().split(b"\n"):
            try:
                o = json.loads(l)
            except ValueError:
                continue
            seen = seen or (o.get("event") == "guard" and o.get("key") == m["_key"] and o.get("attempt") == m["_attempt"])
        with open(m["observe"], "w") as fh:
            json.dump(dict(seen=seen), fh)
    time.sleep(m.get("post_s", 0))
    if m.get("end") == "exit137":
        os._exit(137)
    if m.get("end") == "kill_driver" and m.get("_attempt") in m.get("attempts", [1]):
        os.kill(driver_pid, signal.SIGKILL); os._exit(0)
    conn.send(("msg", dict(type="result", record=m["_saved"])))


def _rerun_target(conn, E, path, seed, v45, ack, mock, driver_pid):
    _pdeathsig(driver_pid)
    try:
        if mock and mock["mock"] == "rerun_crash":
            raise RuntimeError("mock rerun crash")
        if mock and mock["mock"] == "guard_timing":
            _mock_worker(conn, ack, mock, driver_pid)
        elif v45:
            E._worker(path, seed, _Q(conn), ack)
        else:
            E._worker(path, seed, _Q(conn))
    except BaseException as e:
        try:
            conn.send(("raise", f"{type(e).__name__}: {e}"[:400]))
        except Exception:
            os._exit(3)


def run_rerun(E, path, seed, rerun_s, preflight_s, mock=None, persist=None):
    """the engine's own _worker with its own call protocol (section 4, reconstruction; correction specification §3 for v4.5);
    (status, record, guard, guard summary or None, error, seconds)"""
    gt = bool(mock and mock["mock"] == "guard_timing")
    v45 = gt or "ack" in inspect.signature(E._worker).parameters
    if gt:
        preflight_s = mock.get("preflight_s", preflight_s); rerun_s = mock.get("rerun_s", rerun_s)
    ctx = mp.get_context("fork"); a, b = ctx.Pipe(duplex=False); ack = ctx.Event() if v45 else None
    t0 = time.time(); guard = None; t_ack = None; refund = 0
    t_launch = time.monotonic_ns()
    p = ctx.Process(target=_rerun_target, args=(b, E, path, seed, v45, ack, mock, os.getpid())); p.start(); b.close()
    gs = lambda died=None: guard_summary(guard, t_ack is not None, died) if v45 else None
    while True:
        if a.poll(0.05):
            try:
                tag, m = a.recv()
            except EOFError:
                p.join(); e = f"worker died (exit code {p.exitcode})"; return "crash", None, guard, gs(e), e, time.time() - t0
            if tag == "raise":
                p.join(10); return "crash", None, guard, gs(m), m, time.time() - t0
            if v45 and m.get("type") == "guard":
                guard = m["guard"]
                if persist:
                    persist("guard", message=m, t_launch_ns=t_launch, t_receipt_ns=time.monotonic_ns())     # synced before the acknowledgement
                t_ack = time.monotonic_ns(); ack.set()
                t_cmp = guard.get("t_compare_start_ns") if isinstance(guard, dict) else None
                ordered = t_cmp is not None and t_launch <= t_cmp <= t_ack
                refund = (t_ack - t_cmp) if ordered else 0
                if persist:
                    persist("ack", t_ack_ns=t_ack, refund_ns=refund, ordered=ordered)
                continue
            p.join(10)
            if p.is_alive():
                p.kill(); p.join()
            return "completed", (m["record"] if v45 else m), guard, gs(), None, time.time() - t0
        if not p.is_alive() and not a.poll(0.2):
            p.join(); e = f"worker died (exit code {p.exitcode})"; return "crash", None, guard, gs(e), e, time.time() - t0
        ns = time.monotonic_ns()
        if v45 and t_ack is None and ns - t_launch > preflight_s * 10 ** 9:
            p.kill(); p.join(); return "time limit", None, guard, gs(), f"preflight limit {preflight_s} s", time.time() - t0
        if v45 and t_ack is not None and (ns - t_launch) - refund > rerun_s * 10 ** 9:
            p.kill(); p.join(); return "time limit", None, guard, gs(), f"engine analysis limit {rerun_s} s", time.time() - t0
        if not v45 and time.time() - t0 > rerun_s:
            p.kill(); p.join(); return "time limit", None, guard, None, f"engine analysis limit {rerun_s} s", time.time() - t0


# ------------------------------------------------------------------------------------------------------- the driver
class Driver:
    def __init__(self, bindings_path, out=None, mocks_path=None):
        self.B = dc.load_bindings(bindings_path); self.out = out
        self.mocks = {}
        if mocks_path:
            if self.B.get("mode") != "qualification":
                raise DriverError("mocks are refused outside qualification bindings")
            for m in json.load(open(mocks_path))["mocks"]:
                self.mocks[canon(m["key"])] = m
        self.inv = self._inventory()

    # ---- inputs
    def _inventory(self):
        F = self.B["files"]
        if "inventory" in F:
            return json.load(open(F["inventory"]["path"]))
        inv_mod = dc._mod(F["aggregator_inventory"]["path"], "agg_inventory_c1")
        return inv_mod.build({"tsv": F["inventory_tsv"]["path"], "populations": F["inventory_populations"]["path"], "run_v4.3": F["saved_v43"]["path"],
                              "run_v4.5": F["saved_v45"]["path"], "item3": F["item3_results"]["path"], "hist_bm3": F["hist_bm3"]["path"],
                              "hist_bm2b": F["hist_bm2b"]["path"]})

    def plan(self, pas, only=None):
        inv = self.inv; T = []
        pop = lambda e: sorted(f for f, m in inv["models"].items() if m["in_engine"].get(e))
        if pas in ("A", "D"):
            e = "v4.3" if pas == "A" else "v4.5"
            for f in pop(e):
                T += [(k, e, f, c) for k, c in ORDER_A] + ([("layer1", e, f, None)] if pas == "D" else [])
        elif pas == "B":
            T = [("layer1", "v4.3", f, None) for f in pop("v4.3")]
        elif pas == "C":
            T = [("l1g", None, f, None) for f in sorted(f for f, m in inv["models"].items() if m["snapshot"])] + \
                [("comparator", None, p, None) for p in sorted(inv["comparator"])]
        else:
            raise DriverError(f"no pass {pas}")
        if only:
            T = [t for t in T if t[2] in only]
        return T

    def verify(self):
        return dc.verify_bindings(self.B)

    def _verify_data(self, tasks):
        bad = []
        for k, e, f, c in tasks:
            if k == "comparator":
                p = self._source(f); want = self.inv["comparator"][f]["sha256"]
            else:
                p = os.path.join(self.B["dirs"]["snapshot"], f); want = self.inv["models"][f]["sha256"]
            if not os.path.isfile(p) or dc.sha(p) != want:
                bad.append(f)
        return sorted(set(bad))

    def _saved(self, role):
        return {json.loads(l)["file"]: json.loads(l) for l in open(self.B["files"][role]["path"]) if l.strip()}

    # ---- run
    def run(self, pas, max_seconds=None, only=None, deadline=None):
        """correction specification §1: own session, durable start and end, heartbeat, previous executions confirmed inactive"""
        out = self.out; os.makedirs(out, exist_ok=True)
        if os.getsid(0) != os.getpid():
            try:
                os.setsid()
            except OSError as e:
                raise DriverError(f"cannot become a session leader: {e}")
        X = Exec(out); self.exec_id = uuid.uuid4().hex; sid = os.getsid(0)
        X.append(dict(event="start", exec_id=self.exec_id, pid=os.getpid(), sid=sid, boot_id=boot_id(), t=time.time(), utc=now(), pas=pas,
                      heartbeat_s=HEARTBEAT_S, driver_manifest=driver_manifest(), bindings_sha256=self.B["_sha256"], deadline=deadline, max_seconds=max_seconds))
        hb = mp.get_context("fork").Process(target=_heartbeat, args=(f"{X.dir}/heartbeat/{self.exec_id}.jsonl", os.getpid())); hb.start()
        status = "refused"
        try:
            for s in X.unconfirmed(self.exec_id):
                live = wait_inactive(s, sid)
                if live:
                    raise ExecutionActive(f"previous execution {s['exec_id']} active: {len(live)} processes in session {s['sid']}")
                X.append(dict(event="confirmed inactive", exec_id=s["exec_id"], status="lost", t=time.time(), utc=now(), by=self.exec_id))
            res = self._run(pas, max_seconds, only, deadline)
            status = "clean stop" if res["stopped"] else "run end"
            return res
        except DriverError as e:
            status = f"refused: {e}"[:300]; raise
        except BaseException as e:
            status = f"error: {type(e).__name__}: {e}"[:300]; raise
        finally:
            hb.kill(); hb.join()
            X.append(dict(event="end", exec_id=self.exec_id, t=time.time(), utc=now(), status=status))

    def _run(self, pas, max_seconds=None, only=None, deadline=None):
        out = self.out; log = Log(out); self.pas = pas
        probs = self.verify()
        log("bindings verified", phase="start", problems=[f"{r}: {p}" for r, p in probs])
        if probs:
            raise DriverError("bindings: " + "; ".join(f"{r}: {p}" for r, p in probs))
        tasks = self.plan(pas, only)
        self.C = dc.Components(self.B); self.DRV = dict(name="TORUS cohort driver", version="v1", manifest_sha256=driver_manifest())
        self._prepare(pas)
        bad = self._verify_data(tasks)
        if bad:
            raise DriverError(f"data files missing or not the inventory's: {bad[:5]}")
        self._env(log)
        store = Store(out, pas, log).load(); self.store = store
        log("run start", pas=pas, tasks=len(tasks), terminal=len(store.terminal), open_claims=len(store.open_claims()), max_seconds=max_seconds, deadline=deadline)
        t0 = time.time(); groups = {}
        for t in tasks:
            groups.setdefault((t[1], t[2]) if t[0] not in ("l1g", "comparator") else (t[0], t[2]), []).append(t)
        L = self.B["limits"]; stopped = False; ran = 0
        for gk, grp in groups.items():
            spent = sum(store.terminal[canon(list(t))]["execution"].get("seconds") or 0 for t in grp if canon(list(t)) in store.terminal)
            for t in grp:
                key = canon(list(t))
                if key in store.terminal:
                    continue
                if deadline is not None and time.time() >= deadline:
                    stopped = True; break
                if max_seconds is not None and ran >= 1 and time.time() - t0 >= max_seconds:
                    stopped = True; break
                n = store.claims.get(key, 0)
                if n >= 2:
                    r = self._record(t, "crash", None, 0.0, "lost process: no terminal record after 2 attempts", n, guard=self._lost_guard(t, key))
                    store.write(r); log("terminal", key=key, status="crash", seconds=0.0, note="lost process twice"); continue
                cap = L["model_s"] if t[0] not in ("l1g", "comparator") else L["task_s"]
                left = cap - spent if t[0] not in ("l1g", "comparator") else cap
                if left <= 0:
                    r = self._record(t, "time limit", None, 0.0, f"model budget of {L['model_s']} s exhausted", n + 1)
                    store.write(r); log("terminal", key=key, status="time limit", seconds=0.0, note="budget"); continue
                store.claim(key, n + 1); log("claim", key=key, attempt=n + 1)
                r = self._execute(t, left, n + 1)
                store.write(r); spent += r["execution"]["seconds"]; ran += 1
                log("terminal", key=key, status=r["execution"]["status"], seconds=r["execution"]["seconds"], record_id=r["record_id"])
            if stopped:
                break
        probs = self.verify()
        log("bindings verified", phase="end", problems=[f"{r}: {p}" for r, p in probs])
        log("clean stop" if stopped else "run end", pas=pas, ran=ran, terminal=len(store.terminal), open_claims=len(store.open_claims()))
        return dict(ran=ran, stopped=stopped, terminal=len(store.terminal), open_claims=store.open_claims())

    def _env(self, log):
        p = f"{self.out}/environment.json"
        pk = {}
        for name, mod in (("sympy", "sympy"), ("numpy", "numpy"), ("scipy", "scipy"), ("libsbml", "libsbml"), ("roadrunner", "roadrunner"),
                          ("COPASI", "COPASI"), ("python-flint", "flint")):
            try:
                m = __import__(mod); pk[name] = str(getattr(m, "__version__", None) or getattr(m, "getLibSBMLDottedVersion", lambda: None)() or "present")
            except Exception as e:
                pk[name] = f"unavailable: {type(e).__name__}"
        env = dict(python=sys.version.split()[0], platform=platform.platform(), packages=pk, bindings_sha256=self.B["_sha256"],
                   bindings_mode=self.B.get("mode"), driver=self.DRV, seeds=dict(census=self.B["seed"], l2c="harness default 20261212",
                                                                                  layer1="harness points seeded by file name"),
                   verified=sorted(self.B["files"]))
        if not os.path.exists(p):
            json.dump(env, open(p, "w"), indent=1, sort_keys=True)
        log("environment", **{k: env[k] for k in ("python", "platform", "packages")})

    def _prepare(self, pas):
        F = self.B["files"]
        if pas in ("A", "D"):
            self.saved = self._saved(self.B["saved_runs"][pas])
            self.item3 = {json.loads(l)["file"]: json.loads(l) for l in open(F["item3_results"]["path"]) if l.strip()}
        if pas == "C":
            self.status_src = {s: self._saved(r) for s, r in self.B["status_sources"].items()}
            self.cases = json.load(open(F["case_table"]["path"]))["cases"]
            self.ext = {}
            for fam in sorted({c["family"] for c in self.inv["comparator"].values() if c.get("family")}):
                env, recs = self.C.sx.read_extraction(F[f"extraction_{fam}"]["path"])
                of_record = bool(env) and env.get("julia") != "EMULATED" and env.get("script_sha256") == self.inv["extraction_script_sha256"] \
                    and env.get("active_project") not in (None, "none")
                self.ext[fam] = (env, recs) if of_record else (None, {})

    # ---- one task
    def _comps(self, t, extra=(), attempt=1):
        F = self.B["files"]; roles = list(COMPONENT_ROLES[t[0]]) + list(extra)
        comp = {r: F[r]["sha256"] for r in roles}
        m = self.mocks.get(canon(list(t)))
        if m and self._acts(m, attempt):      # labelled when the mock acts on this attempt
            comp["MOCK"] = m["mock"]
        for r in extra:
            if F[r].get("mock"):
                comp["MOCK"] = f"bound file {r} is a mock"
        return comp

    def _lost_guard(self, t, key):
        """correction specification §3.4: the lost-process record of a v4.5 reconstruction carries the last persisted guard"""
        if t[0] != "reconstruction" or not self._is_v45(t[1]):
            return None
        G = [g for g in self.store.guards if g.get("event") == "guard" and g.get("key") == key]
        if not G:
            return dict(guard_status="not_completed", phase="lost process", reason="lost process; no guard persisted", content=None)
        s = guard_summary(G[-1]["message"]["guard"], True); s["phase"] = "lost process"
        return s

    def _is_v45(self, eng):
        return "ack" in inspect.signature(self.C.E[eng]._worker).parameters

    @staticmethod
    def _acts(m, attempt):
        """correction specification §5: a mock acts on its listed attempts; default every attempt, and [1] for kill_driver"""
        return attempt in m.get("attempts", [1] if m["mock"] == "kill_driver" else [attempt])

    def _record(self, t, status, payload, seconds, error, attempt, available=None, inputs=None, extra_roles=(), file_sha=None, guard=None):
        kind, eng, f, c = t
        r = dict(schema=SCHEMA, kind=kind)
        if kind == "comparator":
            r["path"] = f
        else:
            r["file"] = f
        if eng:
            r["engine"] = dict(name=eng, sha256=self.inv["engines"][eng]["sha256"])
        if c:
            r["contract"] = c
        r["sha256"] = file_sha if file_sha is not None else self._file_sha(t)
        name, hk = PRODUCER[kind]; r["producer"] = dict(name=name, sha256=self.inv[hk])
        ex = dict(status=status, seconds=round(seconds, 3), error=error, attempt=attempt)
        if available:
            ex["available"] = available
        if guard is not None:
            ex["guard"] = guard
        r["execution"] = ex; r["payload"] = payload if status == "completed" else None
        r["driver"] = self.DRV; r["components"] = self._comps(t, extra_roles, attempt); r["inputs"] = inputs or {}
        r["record_id"] = record_id(r)
        return r

    def _path(self, t):
        return os.path.join(self.B["dirs"]["snapshot"], t[2])

    def _file_sha(self, t):
        if t[0] == "comparator":
            return dc.sha(self._source(t[2]))
        return dc.sha(self._path(t))

    def _source(self, p):
        ci = self.inv["comparator"][p]; D = self.B["dirs"]
        if ci["role"] == "runner":
            return os.path.join(D["runner_sources"], os.path.basename(p)) if D.get("runner_sources") else os.path.join(D["comparator_sources"], p)
        return os.path.join(D["comparator_sources"], self.cases[p]["file"])

    def _execute(self, t, left, attempt):
        kind, eng, f, c = t; C = self.C; L = self.B["limits"]; mock = self.mocks.get(canon(list(t)))
        if mock and not self._acts(mock, attempt):
            mock = None
        if mock:
            mock = dict(mock, _attempt=attempt)
        lim = min(left, L["task_s"])
        if kind == "endpoint":
            s, res, err, sec = run_child(C.endpoint, (eng, self._path(t), c), lim, mock)
            return self._record(t, s, res, sec, err, attempt, extra_roles=[self.B["engines"][eng]])
        if kind == "steady":
            s, res, err, sec = run_child(C.steady, (eng, self._path(t), c), lim, mock)
            return self._record(t, s, res, sec, err, attempt, extra_roles=[self.B["engines"][eng]])
        if kind == "manifest":
            s, res, err, sec = run_child(C.manifest, (eng, self._path(t)), lim, mock)
            return self._record(t, s, res, sec, err, attempt, extra_roles=[self.B["engines"][eng]])
        if kind == "layer1":
            s, res, err, sec = run_child(C.layer1, (eng, self._path(t)), lim, mock)
            return self._record(t, s, res, sec, err, attempt, extra_roles=[self.B["engines"][eng]])
        if kind == "reconstruction":
            return self._reconstruction(t, left, attempt, mock)
        if kind == "l1g":
            st = {s_: ((self.status_src[s_].get(f) or {}).get("status", "absent"), (self.status_src[s_].get(f) or {}).get("reason")) for s_ in ("census", "v4.3", "v4.5")}
            s, res, err, sec = run_child(C.l1g, (self._path(t), st), min(L["l1g_s"], lim), mock)
            return self._record(t, s, res, sec, err, attempt, inputs={r: self.B["files"][r]["sha256"] for r in sorted(set(self.B["status_sources"].values()))})
        if kind == "comparator":
            ci = self.inv["comparator"][f]
            if ci["role"] == "runner":
                return self._record(t, "completed", dict(role="runner", extraction=None, L3=None, domain_flag=False), 0.0, None, attempt)
            case = self.cases[f]; fam = ci["family"]; env, recs = self.ext[fam]
            rec = recs.get(os.path.basename(case["file"]))
            se = self.B["side_t"][fam]
            model_rule = "fixture" if str(self.B.get("model_name_rule", "")).startswith("fixture") else "cohort"
            s, res, err, sec = run_child(C.layer3, (f, case, se, ci.get("intended_sha256", ci["sha256"]), rec, env, self.B["dirs"], model_rule),
                                         min(L["comparator_s"], lim), mock)
            if s == "completed":
                res = dict(role=ci["role"], extraction=rec, **res)
            return self._record(t, s, res, sec, err, attempt, extra_roles=[self.B["engines"][se], f"extraction_{fam}", "case_table"],
                                inputs={f"extraction_{fam}": self.B["files"][f"extraction_{fam}"]["sha256"], "case_table": self.B["files"]["case_table"]["sha256"]})
        raise DriverError(f"unknown kind {kind}")

    def _reconstruction(self, t, left, attempt, mock):
        kind, eng, f, c = t; C = self.C; L = self.B["limits"]; path = self._path(t); fs = dc.sha(path); t0 = time.time()
        saved = self.saved.get(f); m = self.inv["models"][f]; key = canon(list(t))
        if mock and mock["mock"] == "guard_timing":
            mock = dict(mock, _saved=saved, _guard_path=self.store.gd, _key=key)
        persist = lambda ev, **kw: self.store.guard(ev, key=key, attempt=attempt, exec_id=self.exec_id, **kw)
        s1, rer, guard, gsum, e1, sec1 = run_rerun(C.E[eng], path, self.B["seed"], min(L["rerun_s"], left), L["preflight_s"], mock, persist)
        left2 = left - sec1
        if left2 > 0:
            s2, ex, e2, sec2 = run_child(C.exact, (eng, path), left2, None)
        else:
            s2, ex, e2, sec2 = "time limit", None, f"model budget of {L['model_s']} s exhausted", 0.0
        i3 = self.item3.get(f) or {}
        lv, det = dc.e_levels(fs, saved, rer if s1 == "completed" else None, ex if s2 == "completed" else None, m["e3_applicable"],
                              (i3.get("dynamic") or {}).get("hnf_sha256"))
        det["rerun"] = dict(status=s1, error=e1, guard=strip_guard(guard)); det["exact"] = dict(status=s2, error=e2)
        srole = self.B["saved_runs"]["A" if eng == "v4.3" else "D"]
        inputs = {srole: self.B["files"][srole]["sha256"], "item3_results": self.B["files"]["item3_results"]["sha256"]}
        if s1 == "completed" and s2 == "completed":
            return self._record(t, "completed", dict(lv, detail=det), time.time() - t0, None, attempt, inputs=inputs, extra_roles=[self.B["engines"][eng]], guard=gsum)
        st, er = (s1, e1) if s1 != "completed" else (s2, e2)
        return self._record(t, st, None, time.time() - t0, er, attempt, available=lv or None, inputs=inputs, extra_roles=[self.B["engines"][eng]], guard=gsum)

    # ---- aggregate
    def aggregate(self):
        F = self.B["files"]; d = os.path.dirname(F["aggregator_aggregate"]["path"])
        if d not in sys.path:
            sys.path.insert(0, d)
        agg = dc._mod(F["aggregator_aggregate"]["path"], "agg_aggregate_c1"); chk = dc._mod(F["aggregator_check_output"]["path"], "agg_check_c1")
        recs = []
        for f in sorted(os.listdir(f"{self.out}/records")):
            for l in open(f"{self.out}/records/{f}"):
                if l.strip():
                    recs.append(json.loads(l)["record"])
        o = agg.aggregate(self.inv, recs)
        os.makedirs(f"{self.out}/aggregation", exist_ok=True)
        json.dump(o, open(f"{self.out}/aggregation/AGGREGATION_OUTPUT.json", "w"), indent=1, sort_keys=True, ensure_ascii=False)
        probs = chk.invariants(o) if o["validation"]["accepted"] else ["refused: " + "; ".join(o["validation"]["problems"][:5])]
        json.dump(dict(records=len(recs), accepted=o["validation"]["accepted"], problems=probs), open(f"{self.out}/aggregation/CHECK.json", "w"), indent=1)
        return o, probs


def status(out):
    res = {}
    for pas in ("A", "B", "C", "D"):
        s = Store(out, pas, lambda *a, **k: None)
        if not os.path.exists(s.rec) and not os.path.exists(s.cl):
            continue
        q = sum(1 for _ in open(s.qu)) if os.path.exists(s.qu) else 0
        s.terminal, s.claims = {}, {}
        for l in (open(s.rec).read().splitlines() if os.path.exists(s.rec) else []):
            try:
                r = json.loads(l)["record"]; s.terminal[key_of(r)] = r
            except ValueError:
                pass
        for l in (open(s.cl).read().splitlines() if os.path.exists(s.cl) else []):
            try:
                k = json.loads(l)["key"]; s.claims[k] = s.claims.get(k, 0) + 1
            except ValueError:
                pass
        res[pas] = dict(terminal=len(s.terminal), open_claims=len(s.open_claims()), quarantined=q,
                        by_status={x: sum(1 for r in s.terminal.values() if r["execution"]["status"] == x) for x in ("completed", "time limit", "crash", "not run")})
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(); sp_ = ap.add_subparsers(dest="action", required=True)
    for a in ("verify", "plan", "run", "status", "aggregate", "cleanup"):
        p = sp_.add_parser(a)
        if a not in ("status", "cleanup"):
            p.add_argument("--bindings", required=True)
        if a in ("plan", "run"):
            p.add_argument("--pass", dest="pas", required=True, choices=["A", "B", "C", "D"])
        if a in ("run", "status", "aggregate", "cleanup"):
            p.add_argument("--out", required=True)
        if a == "run":
            p.add_argument("--max-seconds", type=float, default=None); p.add_argument("--only", nargs="*", default=None)
            p.add_argument("--deadline", type=float, default=None)
    A = ap.parse_args(argv)
    try:
        if A.action == "status":
            print(json.dumps(status(A.out), indent=1)); return 0
        if A.action == "cleanup":
            res = cleanup(A.out); print(json.dumps(dict(cleanup=res))); return 0 if all(r["confirmed"] for r in res) else 5
        D = Driver(A.bindings, getattr(A, "out", None), os.environ.get("TORUS_DRIVER_QUAL_MOCKS"))
        if A.action == "verify":
            probs = D.verify()
            print(json.dumps(dict(bindings=A.bindings, ok=not probs, problems=[f"{r}: {p}" for r, p in probs]), indent=1))
            return 0 if not probs else 2
        if A.action == "plan":
            T = D.plan(A.pas)
            print(json.dumps(dict(pas=A.pas, tasks=len(T), first=T[:3], last=T[-3:]), indent=1)); return 0
        if A.action == "run":
            print(json.dumps(D.run(A.pas, A.max_seconds, A.only, A.deadline))); return 0
        if A.action == "aggregate":
            o, probs = D.aggregate(); print(json.dumps(dict(accepted=o["validation"]["accepted"], problems=probs[:10]))); return 0 if (o["validation"]["accepted"] and not probs) else 3
    except ExecutionActive as e:
        print(json.dumps(dict(refused=str(e)))); return 5
    except StoreCorruption as e:
        print(json.dumps(dict(refused=str(e)))); return 4
    except DriverError as e:
        print(json.dumps(dict(refused=str(e)))); return 2


if __name__ == "__main__":
    sys.exit(main())
