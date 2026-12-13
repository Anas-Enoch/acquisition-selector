#!/usr/bin/env python3
"""qsetup_driver_v1.py — qualification setup of the TORUS cohort driver v1 (owner ruling D6). Run and frozen BEFORE any driver code
exists. It executes no cohort model. usage: qsetup_driver_v1.py OUT_DIR

1. Fixture snapshot: the 44 SBML instances of the wrapper v0.3 endpoint acceptance, the 35 L1-G fixture files and four fixture
   files without initialAssignment (F01_assembly_volume, F11_mm_cancel; both levels), each checked
   against its frozen manifest (FIXTURES_v3.sha256, COHORT_FREEZE_v1.0.txt) and copied under its own name.
2. Census-style reference runs on that snapshot with each frozen engine's own `_worker` (the function the census ran), seed
   20261011, limit 240 s, in a forked process per file, written as the engine's main writes them (sha256 and seconds added,
   timeout and crash records in its words): v4.4 plays the census of record (as v4.4-derived does in production), then v4.3, v4.5.
3. Item-3 hashes of the 44 instances, copied from the frozen E3 qualification of wrapper v0.3 (acceptance_results.json).
4. The qualification inventory QINV (torus-aggregation-inventory/1) and the fixture case table of the 14 Layer 3 cases of record.
"""
import hashlib, json, multiprocessing as mp, os, queue, shutil, sys, time

SV = "/home/claude/semver"; PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
sys.path.insert(0, f"{SV}/v3/harness")
import sv_core as sv                                                     # noqa: E402

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
FIXDIR = f"{SV}/v3/fixtures"; FIX = f"{FIXDIR}/files"
ENG = {"v4.4": ("/home/claude/torus_repro/torus/biomodels_torus.py", "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"),
       "v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
SEED, LIMIT = 20261011, 240
ACC = (f"{SV}/cohort_wrapper_v0.3/qualification_run/acceptance_results.json", "96848931620ac03feebb68c563a5599238beb908d91a03436c9dcfa4b3181746")
RES3 = (f"{SV}/v3/results/results_v3.json", None)
assert sha(f"{FIXDIR}/FIXTURES_v3.sha256") == "8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5"
assert sha(ACC[0]) == ACC[1]
fixman = {n.replace("./files/", ""): h for h, n in (l.split() for l in open(f"{FIXDIR}/FIXTURES_v3.sha256"))}
RP = "torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/"
freeze = {}
for l in open(f"{PROTO}/COHORT_FREEZE_v1.0.txt"):
    if l.startswith("#") or not l.strip():
        continue
    h, n = l.split(None, 1); n = n.strip()
    if n.startswith(RP + "acceptance_v"):
        freeze[os.path.basename(n)] = (h, f"{PROTO}/{n[len(RP):]}")
A = json.load(open(ACC[0]))
acc_files = sorted({k.split("|")[1] + ".xml" for k in A["endpoint_acceptance"]["outputs"]})
R3 = json.load(open(RES3[0]))
l1g_files = sorted(k + ".xml" for k in R3["l1g"])
# four fixture-set-v3 files without initialAssignment, so that L1-H's NOT APPLICABLE branch is exercised
noia_files = ["F01_assembly_volume_L2V4.xml", "F01_assembly_volume_L3V1.xml", "F11_mm_cancel_L2V4.xml", "F11_mm_cancel_L3V1.xml"]
EXP = json.load(open(f"{FIX}/expected_v3.json"))

# 1. snapshot
snap = f"{OUT}/snapshot"; os.makedirs(snap, exist_ok=True); src = {}
for f in acc_files + l1g_files + noia_files:
    if f in fixman:
        p, h = f"{FIX}/{f}", fixman[f]
    elif f in freeze:
        h, p = freeze[f]
    else:
        sys.exit(f"no frozen manifest covers {f}")
    assert sha(p) == h, f"{f} is not the frozen file"
    shutil.copyfile(p, f"{snap}/{f}"); src[f] = dict(source=p, sha256=h)
print("snapshot", len(src), flush=True)


# 2. reference runs
class _Q:
    def __init__(self, conn):
        self.conn = conn

    def put(self, r):
        self.conn.send(r)


class _Ack:
    """v4.5: the parent acknowledges the guard message at once (the main stores it first; nothing in the analysis depends on it)"""
    def wait(self, *a):
        return True


def _child(E, path, conn, v45):
    if v45:
        E._worker(path, SEED, _Q(conn), _Ack())
    else:
        E._worker(path, SEED, _Q(conn))


def run_worker(E, ctx, p, f, v45):
    """the engine's own call protocol: v4.3/v4.4 one result message, 240 s from launch; v4.5 a guard message first
    (60 s preflight from launch), then the result, 240 s from the guard message"""
    a, b = ctx.Pipe(duplex=False); t0 = time.time(); t_guard = None; guard = None
    proc = ctx.Process(target=_child, args=(E, p, b, v45)); proc.start(); b.close()
    while True:
        if a.poll(0.05):
            try:
                msg = a.recv()
            except EOFError:
                proc.join(); return dict(file=f, status="crash", reason=f"worker died (exit code {proc.exitcode})"), guard
            if v45 and msg.get("type") == "guard":
                guard = msg["guard"]; t_guard = time.time(); continue
            proc.join(10)
            if proc.is_alive():
                proc.kill()
            return (msg["record"] if v45 else msg), guard
        if not proc.is_alive() and not a.poll(0.2):
            proc.join(); return dict(file=f, status="crash", reason=f"worker died (exit code {proc.exitcode})"), guard
        if v45 and t_guard is None and time.time() - t0 > 60:
            proc.kill(); proc.join(); return dict(file=f, status="timeout", reason="preflight timeout 60s", timeout_phase="preflight"), guard
        if time.time() - (t_guard if (v45 and t_guard) else t0) > LIMIT:
            proc.kill(); proc.join(); return dict(file=f, status="timeout", reason=f"timeout {LIMIT}s"), guard


runs = {}
for tag, ek in (("census_v44", "v4.4"), ("v43", "v4.3"), ("v45", "v4.5")):
    path_, h_ = ENG[ek]; E = sv.load_engine(path_, h_, f"engine_{tag}")
    d = f"{OUT}/reference_runs/{tag}"; os.makedirs(d, exist_ok=True); jl = open(f"{d}/torus_results.jsonl", "w")
    ctx = mp.get_context("fork")
    for f in sorted(src):
        p = f"{snap}/{f}"; t0 = time.time()
        r, _g = run_worker(E, ctx, p, f, ek == "v4.5")
        r["sha256"] = sha(p); r["seconds"] = round(time.time() - t0, 1)
        jl.write(json.dumps(r) + "\n"); jl.flush()
    jl.close()
    json.dump(dict(code_sha256=h_, seed=SEED, engine=ek, limit_s=LIMIT, role=tag), open(f"{d}/torus_summary.json", "w"), indent=1)
    runs[tag] = {json.loads(l)["file"]: json.loads(l) for l in open(f"{d}/torus_results.jsonl")}
    print(tag, {s: sum(1 for r in runs[tag].values() if r["status"] == s) for s in ("ok", "skipped", "timeout", "crash", "error")}, flush=True)

# 3. item-3 hashes of the acceptance instances
e3 = {m["file"]: m for m in A["e3"]["models"]}
with open(f"{OUT}/ITEM3_FIXTURE.jsonl", "w") as fh:
    for f in acc_files + [x for x in noia_files if x in e3]:
        m = e3[f]
        fh.write(json.dumps(dict(file=f, status="ok" if m.get("tier1") == "done" else m.get("item3_status"),
                                 dynamic=dict(equal=m.get("item3_equal"), hnf_sha256=m.get("item3_hash"), dim_T=m.get("dim_T"), dim_F=m.get("dim_F")),
                                 source="wrapper v0.3 run of record, section e3")) + "\n")

# 4. inventory and case table
cases = {}
for cid, c in EXP["julia_cases"].items():
    cases[f"fixture_l3/{cid}"] = dict(file=c["file"], intended=c["intended"], map=c["map"], model=c["model"], scenario=c["scenario"],
                                      **({"panel": c["panel"]} if "panel" in c else {}))
json.dump(dict(label="fixture case table: the 14 Layer 3 cases of record (expected_v3.json, julia_cases)", source_dir=FIX, cases=cases),
          open(f"{OUT}/CASE_TABLE_FIXTURE.json", "w"), indent=1, sort_keys=True)
inv = dict(inventory_version="torus-aggregation-inventory/1", label="QUALIFICATION inventory of the cohort driver v1: fixtures only, no cohort model",
           engines={"v4.3": dict(sha256=ENG["v4.3"][1]), "v4.5": dict(sha256=ENG["v4.5"][1])},
           wrapper_manifest_sha256="52dc5eceefa1a798f065392e756e90b08a5432c5daf62355cc0d9de8e9b2560b",
           harness_manifest_sha256="2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267",
           extraction_script_sha256="72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976", models={}, comparator={})
for f in sorted(src):
    c44, c43, c45 = runs["census_v44"][f], runs["v43"][f], runs["v45"][f]
    census = c44["status"] == "ok"
    eq = e3.get(f, {}).get("item3_equal") is True
    inv["models"][f] = dict(sha256=src[f]["sha256"], snapshot=True, in_engine={"v4.3": census, "v4.5": c45["status"] == "ok"},
                            status_source={"census": c44["status"], "v4.3": c43["status"], "v4.5": c45["status"]},
                            ia_elements=open(f"{snap}/{f}").read().count("<initialAssignment "),
                            saved_param_acting_dim={"v4.3": (c44.get("dynamic") or {}).get("param_acting_dim") if census else None,
                                                    "v4.5": (c45.get("dynamic") or {}).get("param_acting_dim") if c45["status"] == "ok" else None},
                            e3_applicable=census and eq)
for p, c in sorted(cases.items()):
    h = sha(f"{FIX}/{c['file']}")
    inv["comparator"][p] = dict(sha256=h, role="historical", family="FIXTURE", content_id=h, intended_sha256=sha(f"{FIX}/{c['intended']}"),
                                historical_record=dict(status="absent", first_line=None))
rp = f"{SV}/v3/julia/extract_models.jl"; h = sha(rp)
inv["comparator"]["fixture_runner/extract_models.jl"] = dict(sha256=h, role="runner", family=None, content_id=h, historical_record=dict(status="absent", first_line=None))
json.dump(inv, open(f"{OUT}/QINV.json", "w"), indent=1, sort_keys=True)
json.dump(dict(snapshot=src, engines={k: v[1] for k, v in ENG.items()}, seed=SEED, limit_s=LIMIT,
               acceptance_run_of_record=ACC[1], results_v3_sha256=sha(RES3[0]), fixture_manifest="8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5"),
          open(f"{OUT}/SETUP_RECORD.json", "w"), indent=1, sort_keys=True)
print("models", len(inv["models"]), "census", sum(m["in_engine"]["v4.3"] for m in inv["models"].values()),
      "v4.5", sum(m["in_engine"]["v4.5"] for m in inv["models"].values()), "e3", sum(m["e3_applicable"] for m in inv["models"].values()),
      "ia", sum(1 for m in inv["models"].values() if m["ia_elements"]), "comparator", len(inv["comparator"]), flush=True)
