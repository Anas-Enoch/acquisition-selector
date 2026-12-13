#!/usr/bin/env python3
"""run_chunk.py — one supervised production chunk under the D9 safeguards (OPS_SUPPLEMENT_D9_v1.md).
usage: run_chunk.py --bindings B --pin SHA --pass P --out RUN --ops OPS [--chunk 2400] [--budget 86400] [--only FILE ...]
1. an exclusive launch lock (no concurrent launch; a previous launcher still alive holds it);
2. clearance before (ledger, inactivity, conservative budget, checkpoint, code and pin): any problem stops (exit 12);
3. the frozen supervisor, given a budget argument that makes its remaining time equal the conservative remaining time;
4. clearance after; any problem stops (exit 12).
Exit: the supervisor's code when both clearances pass; 11 concurrent launch; 12 clearance stop. The mock variable is never passed."""
import argparse, fcntl, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import clearance_a1 as cl                                                # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bindings", required=True); ap.add_argument("--pin", required=True); ap.add_argument("--pass", dest="pas", required=True, choices=["A", "B", "C", "D"])
    ap.add_argument("--out", required=True); ap.add_argument("--ops", required=True); ap.add_argument("--chunk", type=float, default=2400.0)
    ap.add_argument("--budget", type=float, default=86400.0); ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args(argv); os.makedirs(a.ops, exist_ok=True)
    lk = open(f"{a.ops}/launch.lock", "a")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        cl.ops_log(a.ops, event="refused", reason="concurrent launch: lock held"); print(json.dumps(dict(refused="concurrent launch"))); return 11
    cl.ops_log(a.ops, event="chunk begin", pid=os.getpid(), pas=a.pas)
    ns = argparse.Namespace(out=a.out, bindings=a.bindings, pin=a.pin, ops=a.ops, phase="pre", budget=a.budget)
    pre = cl.check(ns)
    json.dump(pre, open(f"{a.ops}/clearance_pre_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json", "w"), indent=1, default=str)
    if not pre["clear"]:
        cl.ops_log(a.ops, event="chunk stopped", at="pre", stop=pre["stop"]); print(json.dumps(dict(stopped="pre", stop=pre["stop"]))); return 12
    B = pre["budget"]; adj = a.budget - (max(B["used_conservative_s"], B["used_supervisor_s"]) - B["used_supervisor_s"])
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    cmd = [sys.executable, "-I", "-B", os.path.join(cl.IMPL, "supervise.py"), "launch", "--bindings", a.bindings, "--pin", a.pin, "--pass", a.pas,
           "--out", a.out, "--chunk", repr(a.chunk), "--budget", repr(adj)]
    if a.only:
        cmd += ["--only", *a.only]
    cl.ops_log(a.ops, event="supervisor launch", conservative_remaining_s=B["remaining_s"], supervisor_budget_arg=adj, chunk=a.chunk)
    p = subprocess.run(cmd, capture_output=True, text=True, env=e)
    cl.ops_log(a.ops, event="supervisor end", rc=p.returncode, out=p.stdout.strip()[-400:])
    ns.phase = "post"; post = cl.check(ns)
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    json.dump(post, open(f"{a.ops}/clearance_post_{stamp}.json", "w"), indent=1, default=str)
    res = dict(supervisor_rc=p.returncode, supervisor=p.stdout.strip()[-400:], post_clear=post["clear"], stop=post["stop"],
               remaining_s=post["budget"]["remaining_s"], used_conservative_s=post["budget"]["used_conservative_s"], store=post["store"])
    cl.ops_log(a.ops, event="chunk end", **{k: v for k, v in res.items() if k != "store"})
    print(json.dumps(res, indent=1, default=str))
    return p.returncode if post["clear"] else 12


if __name__ == "__main__":
    sys.exit(main())
