#!/usr/bin/env python3
"""apply_v1_1_patch.py — produces driver v1.1's cohort_driver.py from driver v1's by exact, asserted replacements
(correction specification v1.1). usage: apply_v1_1_patch.py V1_FILE V1_1_FILE. Every replacement must match exactly once."""
import sys

R = []
R.append(('''"""cohort_driver.py — TORUS cohort driver v1 (driver specification v1 with errata E1 and E2; owner ruling D6).''',
'''"""cohort_driver.py — TORUS cohort driver v1.1 (driver specification v1 with errata E1–E3; correction specification v1.1, D8).'''))
R.append(('''  cohort_driver.py run       --bindings B --pass P --out D [--max-seconds T] [--only FILE ...]
  cohort_driver.py status    --out D''',
'''  cohort_driver.py run       --bindings B --pass P --out D [--max-seconds T] [--deadline EPOCH] [--only FILE ...]
  cohort_driver.py cleanup   --out D
  cohort_driver.py status    --out D'''))
R.append(('''import argparse, hashlib, inspect, json, multiprocessing as mp, os, platform, signal, sys, time''',
'''import argparse, ctypes, hashlib, inspect, json, multiprocessing as mp, os, platform, signal, sys, time, uuid'''))
R.append(('''class DuplicateRecord(DriverError):
    pass''',
'''class DuplicateRecord(DriverError):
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
        for l in open(self.path, "rb").read().split(b"\\n"):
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
    return dict(guard_status=guard.get("guard_status"), phase="analysis" if acked else "preflight", reason=None, content=strip_guard(guard))'''))
R.append(('''        for d in ("records", "claims", "quarantine"):
            os.makedirs(f"{out}/{d}", exist_ok=True)
        self.rec, self.cl, self.qu = f"{out}/records/{pas}.jsonl", f"{out}/claims/{pas}.jsonl", f"{out}/quarantine/{pas}.jsonl"
        self.terminal, self.claims = {}, {}''',
'''        for d in ("records", "claims", "quarantine", "guard"):
            os.makedirs(f"{out}/{d}", exist_ok=True)
        self.rec, self.cl, self.qu = f"{out}/records/{pas}.jsonl", f"{out}/claims/{pas}.jsonl", f"{out}/quarantine/{pas}.jsonl"
        self.gd = f"{out}/guard/{pas}.jsonl"
        self.terminal, self.claims, self.guards = {}, {}, []'''))
R.append(('''            self.claims[c["key"]] = self.claims.get(c["key"], 0) + 1
        return self''',
'''            self.claims[c["key"]] = self.claims.get(c["key"], 0) + 1
        self.guards = []
        for i, line in enumerate(self._lines(self.gd, "guard")):
            try:
                self.guards.append(json.loads(line))
            except ValueError:
                raise StoreCorruption(f"store corruption: guard/{self.pas}.jsonl line {i + 1} unreadable")
        return self

    def guard(self, event, **kw):
        o = dict(event=event, utc=now(), **kw); _append(self.gd, o); self.guards.append(o)'''))
R.append(('''def _target(conn, fn, args, mock, driver_pid):
    try:
        if mock:''',
'''def _target(conn, fn, args, mock, driver_pid):
    _pdeathsig(driver_pid)
    try:
        if mock:'''))
R.append(('''            elif kind in ("kill_driver",) and mock.get("_attempt") in mock.get("attempts", [1]):
                os.kill(driver_pid, signal.SIGKILL); os._exit(0)
        res = fn(*args)''',
'''            elif kind in ("kill_driver",) and mock.get("_attempt") in mock.get("attempts", [1]):
                os.kill(driver_pid, signal.SIGKILL); os._exit(0)
            elif kind == "spawn_grandchild":
                if os.fork() == 0:
                    time.sleep(mock.get("seconds", 120)); os._exit(0)
                time.sleep(mock.get("seconds", 120))
        res = fn(*args)'''))
R.append(('''def _rerun_target(conn, E, path, seed, v45, mock, driver_pid):
    try:
        if mock and mock["mock"] == "rerun_crash":
            raise RuntimeError("mock rerun crash")
        if v45:
            E._worker(path, seed, _Q(conn), _Ack())
        else:''',
'''def _mock_worker(conn, ack, m, driver_pid):
    """qualification mock guard_timing (correction specification §5): the engine v4.5 worker protocol with set timings"""
    time.sleep(m.get("pre_s", 0)); t_cmp = time.monotonic_ns(); time.sleep(m.get("cmp_s", 0))
    g = dict(guard_status="completed", exact_zero_float_nonzero=[], float_zero_exact_nonzero=[], guard_uncomparable=[], guard_pairs=0, mock=True,
             t_compare_start_ns=t_cmp)
    conn.send(("msg", dict(type="guard", guard=g)))
    ack.wait()
    if m.get("observe"):
        seen = False
        for l in open(m["_guard_path"], "rb").read().split(b"\\n"):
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
        else:'''))
R.append(('''def run_rerun(E, path, seed, rerun_s, preflight_s, mock=None):
    """the engine's own _worker with its own call protocol (section 4, reconstruction); (status, record, guard, error, seconds)"""
    v45 = "ack" in inspect.signature(E._worker).parameters
    ctx = mp.get_context("fork"); a, b = ctx.Pipe(duplex=False); t0 = time.time(); tg = None; guard = None
    p = ctx.Process(target=_rerun_target, args=(b, E, path, seed, v45, mock, os.getpid())); p.start(); b.close()
    while True:
        if a.poll(0.05):
            try:
                tag, m = a.recv()
            except EOFError:
                p.join(); return "crash", None, guard, f"worker died (exit code {p.exitcode})", time.time() - t0
            if tag == "raise":
                p.join(10); return "crash", None, guard, m, time.time() - t0
            if v45 and m.get("type") == "guard":
                guard = m["guard"]; tg = time.time(); continue
            p.join(10)
            if p.is_alive():
                p.kill(); p.join()
            return "completed", (m["record"] if v45 else m), guard, None, time.time() - t0
        if not p.is_alive() and not a.poll(0.2):
            p.join(); return "crash", None, guard, f"worker died (exit code {p.exitcode})", time.time() - t0
        if v45 and tg is None and time.time() - t0 > preflight_s:
            p.kill(); p.join(); return "time limit", None, guard, f"preflight limit {preflight_s} s", time.time() - t0
        if time.time() - (tg if (v45 and tg) else t0) > rerun_s:
            p.kill(); p.join(); return "time limit", None, guard, f"engine analysis limit {rerun_s} s", time.time() - t0''',
'''def run_rerun(E, path, seed, rerun_s, preflight_s, mock=None, persist=None):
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
            p.kill(); p.join(); return "time limit", None, guard, None, f"engine analysis limit {rerun_s} s", time.time() - t0'''))
R.append(('''    def run(self, pas, max_seconds=None, only=None):
        out = self.out; os.makedirs(out, exist_ok=True); log = Log(out)
        probs = self.verify()''',
'''    def run(self, pas, max_seconds=None, only=None, deadline=None):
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
        probs = self.verify()'''))
R.append(('''        store = Store(out, pas, log).load()
        log("run start", pas=pas, tasks=len(tasks), terminal=len(store.terminal), open_claims=len(store.open_claims()), max_seconds=max_seconds)''',
'''        store = Store(out, pas, log).load(); self.store = store
        log("run start", pas=pas, tasks=len(tasks), terminal=len(store.terminal), open_claims=len(store.open_claims()), max_seconds=max_seconds, deadline=deadline)'''))
R.append(('''                if max_seconds is not None and ran >= 1 and time.time() - t0 >= max_seconds:
                    stopped = True; break
                n = store.claims.get(key, 0)
                if n >= 2:
                    r = self._record(t, "crash", None, 0.0, "lost process: no terminal record after 2 attempts", n)''',
'''                if deadline is not None and time.time() >= deadline:
                    stopped = True; break
                if max_seconds is not None and ran >= 1 and time.time() - t0 >= max_seconds:
                    stopped = True; break
                n = store.claims.get(key, 0)
                if n >= 2:
                    r = self._record(t, "crash", None, 0.0, "lost process: no terminal record after 2 attempts", n, guard=self._lost_guard(t, key))'''))
R.append(('''    def _record(self, t, status, payload, seconds, error, attempt, available=None, inputs=None, extra_roles=(), file_sha=None):''',
'''    def _lost_guard(self, t, key):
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

    def _record(self, t, status, payload, seconds, error, attempt, available=None, inputs=None, extra_roles=(), file_sha=None, guard=None):'''))
R.append(('''        if available:
            ex["available"] = available
        r["execution"] = ex''',
'''        if available:
            ex["available"] = available
        if guard is not None:
            ex["guard"] = guard
        r["execution"] = ex'''))
R.append(('''        m = self.mocks.get(canon(list(t)))
        if m and (m["mock"] != "kill_driver" or attempt in m.get("attempts", [1])):      # labelled when the mock acts on this attempt
            comp["MOCK"] = m["mock"]''',
'''        m = self.mocks.get(canon(list(t)))
        if m and self._acts(m, attempt):      # labelled when the mock acts on this attempt
            comp["MOCK"] = m["mock"]'''))
R.append(('''        kind, eng, f, c = t; C = self.C; L = self.B["limits"]; mock = self.mocks.get(canon(list(t)))
        if mock:
            mock = dict(mock, _attempt=attempt)''',
'''        kind, eng, f, c = t; C = self.C; L = self.B["limits"]; mock = self.mocks.get(canon(list(t)))
        if mock and not self._acts(mock, attempt):
            mock = None
        if mock:
            mock = dict(mock, _attempt=attempt)'''))
R.append(('''        saved = self.saved.get(f); m = self.inv["models"][f]
        s1, rer, guard, e1, sec1 = run_rerun(C.E[eng], path, self.B["seed"], min(L["rerun_s"], left), L["preflight_s"], mock)''',
'''        saved = self.saved.get(f); m = self.inv["models"][f]; key = canon(list(t))
        if mock and mock["mock"] == "guard_timing":
            mock = dict(mock, _saved=saved, _guard_path=self.store.gd, _key=key)
        persist = lambda ev, **kw: self.store.guard(ev, key=key, attempt=attempt, exec_id=self.exec_id, **kw)
        s1, rer, guard, gsum, e1, sec1 = run_rerun(C.E[eng], path, self.B["seed"], min(L["rerun_s"], left), L["preflight_s"], mock, persist)'''))
R.append(('''        det["rerun"] = dict(status=s1, error=e1, guard=guard); det["exact"] = dict(status=s2, error=e2)''',
'''        det["rerun"] = dict(status=s1, error=e1, guard=strip_guard(guard)); det["exact"] = dict(status=s2, error=e2)'''))
R.append(('''            return self._record(t, "completed", dict(lv, detail=det), time.time() - t0, None, attempt, inputs=inputs, extra_roles=[self.B["engines"][eng]])
        st, er = (s1, e1) if s1 != "completed" else (s2, e2)
        return self._record(t, st, None, time.time() - t0, er, attempt, available=lv or None, inputs=inputs, extra_roles=[self.B["engines"][eng]])''',
'''            return self._record(t, "completed", dict(lv, detail=det), time.time() - t0, None, attempt, inputs=inputs, extra_roles=[self.B["engines"][eng]], guard=gsum)
        st, er = (s1, e1) if s1 != "completed" else (s2, e2)
        return self._record(t, st, None, time.time() - t0, er, attempt, available=lv or None, inputs=inputs, extra_roles=[self.B["engines"][eng]], guard=gsum)'''))
R.append(('''    for a in ("verify", "plan", "run", "status", "aggregate"):
        p = sp_.add_parser(a)
        if a != "status":
            p.add_argument("--bindings", required=True)
        if a in ("plan", "run"):
            p.add_argument("--pass", dest="pas", required=True, choices=["A", "B", "C", "D"])
        if a in ("run", "status", "aggregate"):
            p.add_argument("--out", required=True)
        if a == "run":
            p.add_argument("--max-seconds", type=float, default=None); p.add_argument("--only", nargs="*", default=None)
    A = ap.parse_args(argv)
    try:
        if A.action == "status":
            print(json.dumps(status(A.out), indent=1)); return 0''',
'''    for a in ("verify", "plan", "run", "status", "aggregate", "cleanup"):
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
            res = cleanup(A.out); print(json.dumps(dict(cleanup=res))); return 0 if all(r["confirmed"] for r in res) else 5'''))
R.append(('''            print(json.dumps(D.run(A.pas, A.max_seconds, A.only))); return 0''',
'''            print(json.dumps(D.run(A.pas, A.max_seconds, A.only, A.deadline))); return 0'''))
R.append(('''    except StoreCorruption as e:
        print(json.dumps(dict(refused=str(e)))); return 4''',
'''    except ExecutionActive as e:
        print(json.dumps(dict(refused=str(e)))); return 5
    except StoreCorruption as e:
        print(json.dumps(dict(refused=str(e)))); return 4'''))


def main(src, dst):
    s = open(src).read()
    for o, n in R:
        c = s.count(o)
        if c != 1:
            sys.exit(f"replacement matches {c} times: {o[:100]!r}")
        s = s.replace(o, n)
    open(dst, "w").write(s)
    print(f"{len(R)} replacements applied")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
