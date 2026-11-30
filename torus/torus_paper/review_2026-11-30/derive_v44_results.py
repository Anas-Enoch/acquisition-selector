"""Derive the v4.4 EBI census results from the v4.3 run. v4.4 adds one guard (dynamic species in an exponent) and
nothing else; v44_guard_scan.jsonl shows where it fires. Those records become skipped; every other record is copied
byte for byte. usage: python3 derive_v44_results.py REPO"""
import hashlib, json, os, sys
repo = sys.argv[1]
src = os.path.join(repo, "lie/runs/ebi_user_full_v43/torus_results.jsonl")
scan = os.path.join(repo, "torus_paper/review_2026-11-30/v44_guard_scan.jsonl")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
assert sha(src).startswith("2069cf2e9ed43e40"), "v4.3 results changed"
fires = {r["file"] for r in map(json.loads, open(scan)) if r["guard_fires"]}
outd = os.path.join(repo, "lie/runs/ebi_user_full_v44_derived"); os.makedirs(outd, exist_ok=True)
lines = open(src, "rb").read().split(b"\n")
n = 0
with open(os.path.join(outd, "torus_results.jsonl"), "wb") as fo:
    for l in lines:
        if not l.strip():
            continue
        r = json.loads(l)
        if r["file"] in fires:
            new = dict(file=r["file"], status="skipped", reason="dynamic species in an exponent",
                       sha256=r.get("sha256"), seconds=None, derived_from_v43_status=r["status"])
            fo.write(json.dumps(new).encode() + b"\n"); n += 1
        else:
            fo.write(l + b"\n")
print("replaced", n, "records:", sorted(fires))
print("scan", sha(scan)[:16], "-> derived", sha(os.path.join(outd, "torus_results.jsonl")))
