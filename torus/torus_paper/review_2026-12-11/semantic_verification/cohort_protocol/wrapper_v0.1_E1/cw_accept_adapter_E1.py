#!/usr/bin/env python3
"""TORUS cohort wrapper v0.1: input-selection adapter E1, version 1.0 (owner ruling of 2026-12-12).

Runs the acceptance driver of wrapper v0.1, cw_accept.py, byte for byte as hashed in WRAPPER_v0.1.sha256, with ONE
assignment replaced in memory: the path of the expectations file. No file of wrapper v0.1 is written or changed.
The driver's computation, its comparison code and its decision code are the frozen ones.

    frozen line:    EXPECT = f"{PROTO}/acceptance_v2/ACCEPTANCE_EXPECTATIONS_v2.json"
    replaced by:    EXPECT = f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json"

Before the driver starts, this adapter checks (and stops on any discrepancy, running nothing):
  - the three wrapper v0.1 files against the hashes of WRAPPER_v0.1.sha256;
  - every entry of the supplementary manifest COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt;
  - the corrected expectations file against the hash fixed below;
  - that the frozen line occurs exactly once in the driver.
It writes these checks to OUTDIR/ADAPTER_RECORD_E1.json. It holds no comparison and no decision logic.

usage: cw_accept_adapter_E1.py OUTDIR            run the driver once
       cw_accept_adapter_E1.py --preflight       the checks above only; the driver is not started
"""
import hashlib, json, os, sys, time

WRAP = "/home/claude/semver/cohort_wrapper"
DRIVER = f"{WRAP}/cw_accept.py"
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
RP = "torus_paper/review_2026-12-11/semantic_verification/cohort_protocol"
HERE = os.path.dirname(os.path.abspath(__file__))
SUPPLEMENT = f"{PROTO}/COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt"
WRAPPER_SHA = {"cw_endpoint.py": "e5960806633c5e0a0c4ea61ac3ee2d4fafc06ecf1591f5f2581c8cc29e311ced",
               "cw_accept.py": "2f8068ac62ae0244f70230f2d3888e4911bc9d7e26f10eee5b94c399dff8eb45",
               "cw_report.py": "d1c94bf5c8be6243f20d57c9ceeab740af521d9fd8d96e37bf5b6820a2156e73"}
CORRECTED = f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json"
CORRECTED_SHA = "534524a6021af5e539e7c12666c8a368f93b8f98d1d6484f34e0f45eafd371a6"
OLD = 'EXPECT = f"{PROTO}/acceptance_v2/ACCEPTANCE_EXPECTATIONS_v2.json"'
NEW = 'EXPECT = f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json"'


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def local(rel):
    """Repository-relative path of the supplementary manifest -> the copy used in this workspace."""
    assert rel.startswith(RP + "/"), rel
    tail = rel[len(RP) + 1:]
    if tail.startswith("wrapper_v0.1_E1/"):
        return os.path.join(HERE, tail[len("wrapper_v0.1_E1/"):])
    return f"{PROTO}/{tail}"


problems = []
wrapper = {f: sha(f"{WRAP}/{f}") for f in WRAPPER_SHA}
problems += [f"wrapper v0.1 file {f}" for f in WRAPPER_SHA if wrapper[f] != WRAPPER_SHA[f]]
entries = []
if not os.path.isfile(SUPPLEMENT):
    problems.append("supplementary manifest missing")
else:
    for l in open(SUPPLEMENT):
        if not l.strip() or l.startswith("#"):
            continue
        h, rel = l.split(None, 1); rel = rel.strip(); p = local(rel)
        ok = os.path.isfile(p) and sha(p) == h
        entries.append(dict(path=rel, status="verified" if ok else "MISMATCH"))
        if not ok:
            problems.append(f"supplementary manifest entry {rel}")
if not (os.path.isfile(CORRECTED) and sha(CORRECTED) == CORRECTED_SHA):
    problems.append("corrected expectations file")
src = open(DRIVER).read()
if src.count(OLD) != 1:
    problems.append(f"the frozen line occurs {src.count(OLD)} times in the driver")
record = dict(adapter="input-selection adapter E1, version 1.0", adapter_sha256=sha(os.path.abspath(__file__)),
              checked=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), driver=DRIVER, wrapper_v0_1_files=wrapper,
              wrapper_files_as_hashed=all(wrapper[f] == WRAPPER_SHA[f] for f in WRAPPER_SHA),
              supplementary_manifest=dict(path=SUPPLEMENT, sha256=sha(SUPPLEMENT) if os.path.isfile(SUPPLEMENT) else None,
                                          entries=len(entries), verified=sum(e["status"] == "verified" for e in entries), detail=entries),
              corrected_expectations=dict(path=CORRECTED, sha256=sha(CORRECTED) if os.path.isfile(CORRECTED) else None, expected_sha256=CORRECTED_SHA),
              substitution=dict(file="cw_accept.py", old=OLD, new=NEW, occurrences_of_old=src.count(OLD), where="in memory only"),
              problems=problems)

if len(sys.argv) != 2:
    sys.exit(__doc__)
if sys.argv[1] == "--preflight":
    print(json.dumps({k: v for k, v in record.items() if k != "wrapper_v0_1_files"}, indent=1))
    sys.exit(1 if problems else 0)
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
json.dump(record, open(os.path.join(OUT, "ADAPTER_RECORD_E1.json"), "w"), indent=1)
if problems:
    sys.exit(f"ADAPTER CHECK FAILED, the driver was not started: {problems}")
print("adapter E1: checks passed; supplementary manifest", record["supplementary_manifest"]["sha256"][:8],
      f"({record['supplementary_manifest']['verified']} of {record['supplementary_manifest']['entries']} entries);",
      "expectations", CORRECTED_SHA[:8], flush=True)
sys.argv = [DRIVER, OUT]
exec(compile(src.replace(OLD, NEW), DRIVER, "exec"), {"__name__": "__main__", "__file__": DRIVER})
