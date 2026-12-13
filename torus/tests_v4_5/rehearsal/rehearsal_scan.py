#!/usr/bin/env python3
"""Cloud rehearsal for engine v4.5 (EXPLORATORY; not the acceptance run of CA-1, which is made on the owner's Mac).

usage: rehearsal_scan.py ENGINE_V45 SBML_CACHE_DIR V44_RECORDS.jsonl CENSUS_PROBE.jsonl OUT.json [--jobs 2]
For every SBML file, in its own process: the guard (stoich_guard), and, where the engine's loader accepts the file,
the blocked set from the exact matrix (blocked_reactions). No algebra, no numeric check, no selection is run.
Compared with: the v4.4-derived record (analysed or not) and the blocked sets of the 11 December probe."""
import importlib.util, json, multiprocessing as mp, sys, time
from pathlib import Path

eng_path, cache, v44_path, probe_path, out_path = sys.argv[1:6]
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
spec = importlib.util.spec_from_file_location("torus_v45", eng_path); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)


def work(path, q):
    r = dict(file=Path(path).name)
    t0 = time.time()
    try:
        g, exact = E.stoich_guard(path)
        r.update(g); r["t_guard"] = round(time.time() - t0, 3)
    except Exception as e:
        r["guard_error"] = f"{type(e).__name__}: {e}"[:200]; exact = None
    q.put(dict(r))                                   # stored before the loader runs, as in the engine
    try:
        md = E.load(path); E.fix_exponents(md)
        r["loader"] = "ok"
        if exact and exact["ok"]:
            t1 = time.time(); r["blocked"] = sorted(E.blocked_reactions(md, exact["net"])); r["t_blocked"] = round(time.time() - t1, 3)
            r["active"] = [x["id"] for x in md["rxns"]]
    except E.Unsupported as e:
        r["loader"] = "skipped: " + str(e)
    except Exception as e:
        r["loader"] = "error: " + f"{type(e).__name__}: {e}"[:160]
    q.put(dict(r, final=True))


if __name__ == "__main__":
    files = sorted(p for p in Path(cache).glob("BIOMD*.xml"))
    ctx = mp.get_context("fork")
    res, active, pending = {}, [], list(files)
    while pending or active:
        while pending and len(active) < jobs:
            p = pending.pop(0); q = ctx.Queue(); pr = ctx.Process(target=work, args=(str(p), q), daemon=True); pr.start()
            active.append((pr, q, p, time.time()))
        still = []
        for pr, q, p, t0 in active:
            got = None
            try:
                while True:
                    got = q.get(timeout=0.02); res[p.name] = got
            except Exception:
                pass
            if res.get(p.name, {}).get("final"):
                pr.join(5)
            elif not pr.is_alive():
                res.setdefault(p.name, dict(file=p.name))["died"] = pr.exitcode
            elif time.time() - t0 > 120:
                pr.kill(); pr.join(); res.setdefault(p.name, dict(file=p.name))["killed_after_120s"] = True
            else:
                still.append((pr, q, p, t0))
        active = still
    v44 = {json.loads(l)["file"]: json.loads(l) for l in open(v44_path)}
    probe = {json.loads(l)["file"]: json.loads(l) for l in open(probe_path)}
    S = dict(files=len(files), guard_completed=0, guard_incomplete=0, guard_error=0, no_guard_result=[], with_entries=[],
             incomplete_files=[], uncomparable_reasons={}, loader_ok=0, loader_ok_but_v44_not_ok=[], v44_ok_but_loader_not=[],
             blocked_compared=0, blocked_equal=0, blocked_differ=[], models_with_blocked=0, blocked_total=0,
             blocked_not_active=[], max_t_guard=0.0, max_t_blocked=0.0, slow_blocked=[], died=[], killed=[], pairs=0)
    for f in sorted(res):
        r = res[f]
        if "died" in r:
            S["died"].append((f, r["died"]))
        if r.get("killed_after_120s"):
            S["killed"].append(f)
        st = r.get("guard_status")
        if st is None:
            S["guard_error" if "guard_error" in r else "no_guard_result"] = (S["guard_error"] + 1) if "guard_error" in r else S["no_guard_result"] + [f]
        else:
            S["guard_" + st] += 1; S["pairs"] += r["guard_pairs"]
            if r["exact_zero_float_nonzero"] or r["float_zero_exact_nonzero"]:
                S["with_entries"].append(f)
            if st == "incomplete":
                S["incomplete_files"].append((f, r.get("loader"), sorted({u["reason"] for u in r["guard_uncomparable"]})))
                for u in r["guard_uncomparable"]:
                    S["uncomparable_reasons"][u["reason"]] = S["uncomparable_reasons"].get(u["reason"], 0) + 1
            S["max_t_guard"] = max(S["max_t_guard"], r.get("t_guard", 0))
        ok44 = v44.get(f, {}).get("status") == "ok"
        if r.get("loader") == "ok":
            S["loader_ok"] += 1
            if not ok44:
                S["loader_ok_but_v44_not_ok"].append((f, v44.get(f, {}).get("status")))
        elif ok44:
            S["v44_ok_but_loader_not"].append((f, r.get("loader")))
        if "blocked" in r:
            S["max_t_blocked"] = max(S["max_t_blocked"], r["t_blocked"])
            if r["t_blocked"] > 5:
                S["slow_blocked"].append((f, r["t_blocked"]))
            S["models_with_blocked"] += bool(r["blocked"]) and ok44; S["blocked_total"] += len(r["blocked"]) if ok44 else 0
            if set(r["blocked"]) - set(r["active"]):
                S["blocked_not_active"].append(f)
            if f in probe and probe[f].get("status") == "ok":
                S["blocked_compared"] += 1
                if sorted(probe[f]["blocked"]) == r["blocked"]:
                    S["blocked_equal"] += 1
                else:
                    S["blocked_differ"].append(f)
    json.dump(dict(summary=S, per_file=res), open(out_path, "w"))
    print(json.dumps(S, indent=1)[:5000])
