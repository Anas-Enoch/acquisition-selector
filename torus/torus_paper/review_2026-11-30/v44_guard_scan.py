"""Where does the v4.4 guard fire? For every file of the v4.3 EBI run (1058), run v4.4 load() and fix_exponents()
in a child process and record the outcome. The guard is the only change from v4.3, so a file on which it does not fire
follows the v4.3 code path. usage: python3 v44_guard_scan.py REPO ENGINE_V44 OUT.jsonl [--max-seconds S]"""
import hashlib, importlib.util, json, multiprocessing as mp, os, sys, time
V44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
repo, eng, out = sys.argv[1], sys.argv[2], sys.argv[3]
maxs = float(sys.argv[sys.argv.index("--max-seconds") + 1]) if "--max-seconds" in sys.argv else 0
if not hashlib.sha256(open(eng, "rb").read()).hexdigest() == V44:
    sys.exit("v4.4 engine hash mismatch")
spec = importlib.util.spec_from_file_location("torus_v44", eng); E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
rows = [json.loads(l) for l in open(os.path.join(repo, "lie/runs/ebi_user_full_v43/torus_results.jsonl"))]
done = {json.loads(l)["file"] for l in open(out)} if os.path.exists(out) else set()

def child(path, q):
    try:
        md = E.load(path); E.fix_exponents(md); q.put(("passes", ""))
    except E.Unsupported as e:
        q.put(("unsupported", str(e)))
    except Exception as e:
        q.put(("error", f"{type(e).__name__}: {e}"[:200]))

ctx = mp.get_context("fork"); t0 = time.time(); n = 0
with open(out, "a") as fo:
    for r in rows:
        if r["file"] in done:
            continue
        if maxs and time.time() - t0 > maxs:
            break
        q = ctx.Queue(); p = ctx.Process(target=child, args=(os.path.join(repo, "biomodels_cache_ebi_full", r["file"]), q))
        p.start(); res = None; t1 = time.time()
        while time.time() - t1 < 100:
            try:
                res = q.get(timeout=1); break
            except Exception:
                if not p.is_alive():
                    try:
                        res = q.get(timeout=2)
                    except Exception:
                        res = ("crash", f"exit {p.exitcode}")
                    break
        if res is None:
            res = ("timeout", "100 s")
        p.join(2)
        if p.is_alive():
            p.kill(); p.join()
        rec = dict(file=r["file"], v43_status=r["status"], v43_reason=r.get("reason"), v44_load_fix=res[0], v44_reason=res[1],
                   guard_fires=(res[1] == "dynamic species in an exponent"))
        fo.write(json.dumps(rec) + "\n"); fo.flush(); n += 1
left = len(rows) - len(done) - n
print(f"processed {n}, remaining {left}")
