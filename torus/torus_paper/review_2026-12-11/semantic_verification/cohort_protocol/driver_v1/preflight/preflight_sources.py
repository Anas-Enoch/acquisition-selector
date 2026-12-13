#!/usr/bin/env python3
"""preflight_sources.py — D7 preflight, steps 2 and 6: source membership and identity of the transferred production data.
usage: preflight_sources.py DATA_DIR INVENTORY_TSV OUT_JSON
Reads files only; calls no scientific component."""
import collections, hashlib, json, os, sys

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
SEED_V43 = ("lie/runs/ebi_user_full_v43/torus_summary.json", "fb04967e72328c1b965cf2deab38785b3821370915fe0f99e7a96d1debd24aa5")


def main(DATA, TSV, OUT):
    rows = [l.rstrip("\n").split("\t") for l in open(TSV)]
    head, rows = rows[0], rows[1:]
    ix = {h: i for i, h in enumerate(head)}
    inv = {r[ix["path"]]: dict(population=r[ix["population"]], sha256=r[ix["sha256"]], bytes=int(r[ix["bytes"]])) for r in rows}
    pops = collections.Counter(v["population"] for v in inv.values())
    snap_inv = sorted(p for p, v in inv.items() if v["population"] == "SBML snapshot")
    comp_inv = sorted(p for p, v in inv.items() if v["population"] != "SBML snapshot" and v["population"] != "record")
    R = dict(inventory_tsv=dict(path=TSV, sha256=sha(TSV), rows=len(rows), populations=dict(pops)))

    snap_disk = sorted("biomodels_cache_ebi_full/" + f for f in os.listdir(f"{DATA}/biomodels_cache_ebi_full"))
    bad_snap = [p for p in snap_inv if not os.path.isfile(f"{DATA}/{p}") or sha(f"{DATA}/{p}") != inv[p]["sha256"]
                or os.path.getsize(f"{DATA}/{p}") != inv[p]["bytes"]]
    R["snapshot"] = dict(inventory=len(snap_inv), on_disk=len(snap_disk), extra_on_disk=sorted(set(snap_disk) - set(snap_inv)),
                         missing=sorted(set(snap_inv) - set(snap_disk)), hash_or_size_differs=bad_snap)
    bad_comp = [p for p in comp_inv if not os.path.isfile(f"{DATA}/{p}") or sha(f"{DATA}/{p}") != inv[p]["sha256"]]
    disk_jl = sorted(os.path.relpath(os.path.join(d, f), DATA) for top in ("bm3_sijl", "bm2b_sijl")
                     for d, _, fs in os.walk(f"{DATA}/{top}") for f in fs if f.endswith(".jl"))
    byp = collections.Counter(inv[p]["population"] for p in comp_inv)
    R["comparator_sources"] = dict(inventory=len(comp_inv), by_population=dict(byp), jl_on_disk=len(disk_jl),
                                   extra_jl_on_disk=sorted(set(disk_jl) - set(comp_inv)), hash_differs_or_missing=bad_comp)
    recs = {}
    for p in ("bm3_sijl/predictions.json", "bm2b_sijl/predictions.json"):
        recs[p] = dict(sha256=sha(f"{DATA}/{p}"), inventory=inv[p]["sha256"], equal=sha(f"{DATA}/{p}") == inv[p]["sha256"])
    recs[SEED_V43[0]] = dict(sha256=sha(f"{DATA}/{SEED_V43[0]}"), bound=SEED_V43[1], equal=sha(f"{DATA}/{SEED_V43[0]}") == SEED_V43[1])
    R["records"] = recs

    man = {}
    for l in open(f"{DATA}/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/driver_v1/preflight/TRANSFER_MANIFEST_MAC.sha256"):
        h, p = l.rstrip("\n").split("  ", 1); man[p] = h
    R["transfer"] = dict(mac_manifest_entries=len(man), equal_in_cloud=sum(1 for p, h in man.items() if os.path.isfile(f"{DATA}/{p}") and sha(f"{DATA}/{p}") == h))

    hist = {p: inv[p]["population"] for p in comp_inv}
    acc = dict(originals=sum(1 for v in hist.values() if "original" in v),
               bm3_originals=sum(1 for v in hist.values() if v.startswith("BM3")),
               bm2b_originals=sum(1 for v in hist.values() if v.startswith("BM2-B Julia")),
               local_copies=sorted(p for p, v in hist.items() if "local-identifiability" in v),
               runner=sorted(p for p, v in hist.items() if "runner" in v),
               biomd12=sorted(p for p in hist if "BIOMD0000000012" in p),
               biomd863=sorted(p for p in hist if "BIOMD0000000863" in p))
    same = collections.defaultdict(list)
    for p in acc["biomd863"]:
        same[inv[p]["sha256"][:12]].append(p)
    acc["biomd863_identical_content"] = {k: v for k, v in same.items() if len(v) > 1}
    R["historical_accounting"] = acc
    R["ok"] = (len(snap_inv) == 1058 and not R["snapshot"]["missing"] and not bad_snap and len(comp_inv) == 495 and not bad_comp
               and not R["comparator_sources"]["extra_jl_on_disk"] and all(v["equal"] for v in recs.values())
               and R["transfer"]["equal_in_cloud"] == R["transfer"]["mac_manifest_entries"] == 1556
               and acc["originals"] == 492 and len(acc["local_copies"]) == 2 and len(acc["runner"]) == 1 and len(acc["biomd12"]) == 2)
    json.dump(R, open(OUT, "w"), indent=1)
    print(json.dumps(dict(ok=R["ok"], snapshot={k: (v if not isinstance(v, list) else len(v)) for k, v in R["snapshot"].items()},
                          comparator=R["comparator_sources"]["by_population"], extra_jl=R["comparator_sources"]["extra_jl_on_disk"],
                          transfer=R["transfer"], records={k: v["equal"] for k, v in recs.items()}, accounting=acc), indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
