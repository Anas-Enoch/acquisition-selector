#!/usr/bin/env python3
"""build_synthetic_records_v1.py — synthetic inventory and record set for the qualification of the production aggregation
(specification v0.2, section 8.3). Written and run BEFORE any aggregation code exists. It imports no wrapper, engine or harness.

Endpoint payloads are copied verbatim from (a) the v0.3 run of record (`acceptance_results.json`, 96848931...) and (b) the two
input-building payloads of `make_noia_payloads_v1.py` (NOIA_PAYLOADS_v1.json). Comparator extraction records are copied verbatim
from the frozen extraction outputs. Every other value is synthetic and chosen here, by hand, to exercise the aggregation; it
describes no real model. usage: build_synthetic_records_v1.py OUT_DIR"""
import hashlib, json, os, sys

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
UP = "/mnt/user-data/uploads/github.pathway"
SRC = {"run": ("/home/claude/semver/cohort_wrapper_v0.3/qualification_run/acceptance_results.json", "96848931620ac03feebb68c563a5599238beb908d91a03436c9dcfa4b3181746"),
       "noia": ("/home/claude/semver/aggregation_v1/NOIA_PAYLOADS_v1.json", "72fc1ed8768b9500f3dc9742c0082538540ede48110f7cd1f5c026d3be77eaec"),
       "bm3": (f"{PROTO}/julia_extraction_bm3.jsonl", "7154e742edc327efe6d379d90b840c2291f462f2d061a47f206e68e7319cf361"),
       "bm2b": (f"{PROTO}/julia_extraction_bm2b.jsonl", "20a6172cced8c6ec6abbacc523d27daedd4807860e7a9ca2e07b00bec167418b"),
       "hist_bm3": (f"{UP}/bm3_sijl/sijl_results.tsv", "a2ec3ac8f5618500b3e5daeaabc51db76672f5b51e6d723e71b7eb8032226986"),
       "hist_bm2b": (f"{UP}/bm2b_sijl/sijl_results.tsv", "ef99603695a66c8338c971fdc9f90de3c48564180304954adaa1a519c9b98703")}
for k, (p, h) in SRC.items():
    assert sha(p) == h, f"source {k} is not the frozen file"
RUN = json.load(open(SRC["run"][0])); NOIA = json.load(open(SRC["noia"][0]))["outputs"]
POOL = {}
for d in (RUN["endpoint_acceptance"]["outputs"], RUN["targeted"]["outputs"], RUN["corrective"]["outputs"], NOIA):
    POOL.update(d)
FIX = "/home/claude/semver/v3/fixtures/files"
ENGINES = {"v4.3": "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35", "v4.5": "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52"}
WRAPPER = "52dc5eceefa1a798f065392e756e90b08a5432c5daf62355cc0d9de8e9b2560b"
HARNESS = "2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267"
EXTRACT = "72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976"
CASEDIR = {"FBD": FIX, "FIA": FIX, "NC": f"{PROTO}/acceptance_v2/cases", "B": f"{PROTO}/branch_qualification_v1/cases",
           "C": f"{PROTO}/corrective_qualification_v1/cases", "F0": FIX, "F1": FIX, "FG": FIX}


def case_path(stem):
    if stem.startswith("NC"):
        for d in (f"{PROTO}/acceptance_v2/cases", f"{PROTO}/acceptance_v1/cases", FIX):
            if os.path.isfile(f"{d}/{stem}.xml"):
                return f"{d}/{stem}.xml"
    for pre, d in CASEDIR.items():
        if stem.startswith(pre) and os.path.isfile(f"{d}/{stem}.xml"):
            return f"{d}/{stem}.xml"
    raise FileNotFoundError(stem)


# ------------------------------------------------------------------------------------------- the synthetic population
M = ["F01_assembly_volume", "F11_mm_cancel", "FIA5_value_setting", "FBD_basis", "FIA1_sum", "NC01_cancelled_factor_restricting",
     "NC07_observation_restricted", "NC08_witness_closure", "B7b_restricted_cap_without_closure", "B2a_rule_defined_symbol",
     "B3a_identically_zero_restriction", "C1a_known_exponent_dependency_target", "C2f_literal_without_exact_value",
     "B6c_fixed_target_denominator", "FIA6_nonrational", "C2d_W2_rational_decimal_argument"]
FILES = [f"{m}_L3V1" for m in M]
SNAP_ONLY = ["FG01_event_L3V1", "FG02_rate_rule_L3V1"]
IN45 = [f for f in FILES if not f.startswith("FBD_basis")]
# saved parameter-acting dimension: equal to the projected dimension of g, except FIA1_sum (saved 1, reconstruction 0)
SAVED = {"F01_assembly_volume": 1, "F11_mm_cancel": 1, "FIA5_value_setting": 1, "FBD_basis": 2, "FIA1_sum": 1, "NC01_cancelled_factor_restricting": 2,
         "NC07_observation_restricted": 1, "NC08_witness_closure": 1, "B7b_restricted_cap_without_closure": 2, "B2a_rule_defined_symbol": 2,
         "B3a_identically_zero_restriction": 2, "C1a_known_exponent_dependency_target": 1, "C2f_literal_without_exact_value": 2,
         "B6c_fixed_target_denominator": 2, "FIA6_nonrational": 2, "C2d_W2_rational_decimal_argument": 1}
NO_E3 = {"F11_mm_cancel", "B7b_restricted_cap_without_closure", "C2f_literal_without_exact_value"}
inv = dict(inventory_version="torus-aggregation-inventory/1", label="SYNTHETIC inventory for the aggregation qualification; describes no cohort model",
           engines={k: dict(sha256=h) for k, h in ENGINES.items()}, wrapper_manifest_sha256=WRAPPER, harness_manifest_sha256=HARNESS,
           extraction_script_sha256=EXTRACT, models={}, comparator={})
for f in FILES + SNAP_ONLY:
    p = case_path(f); m = f[:-5]
    raw = open(p).read()
    st45 = "timeout 240s" if m == "FBD_basis" else ("ok" if f in FILES else "skipped: synthetic")
    inv["models"][f + ".xml"] = dict(sha256=sha(p), snapshot=True, in_engine={"v4.3": f in FILES, "v4.5": f in IN45},
                                     status_source={"census": "ok" if f in FILES else "skipped: synthetic", "v4.3": "ok" if f in FILES else "skipped: synthetic", "v4.5": st45},
                                     ia_elements=raw.count("<initialAssignment "),
                                     saved_param_acting_dim={"v4.3": SAVED.get(m) if f in FILES else None, "v4.5": SAVED.get(m) if f in IN45 else None},
                                     e3_applicable=(f in FILES and m not in NO_E3))
# comparator: seven historical instances, two local copies, the runner (paths, hashes and roles from the frozen inventory)
TSV = f"{UP}/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1/COHORT_SOURCE_INVENTORY_v0.2.tsv"
assert sha(TSV) == "41b0638f4ebabfcc16edd2675f3a419b1fd0d3446a95605e4956af69b9915634"
rows = {l.split("\t")[1]: l.rstrip("\n").split("\t") for l in open(TSV) if not l.startswith("population")}
ROLE = {"BM3 Julia source (original, frozen)": ("historical", "BM3"), "BM2-B Julia source (original, frozen)": ("historical", "BM2-B"),
        "BM2-B amendment 3 local-identifiability copy": ("local_copy", "BM2-B"), "BM2-B runner script (not a model)": ("runner", None)}
CPATHS = ["bm3_sijl/BIOMD0000000003_S_abs.jl", "bm3_sijl/BIOMD0000000003_S_rel.jl", "bm3_sijl/BIOMD0000000003_S_panel.jl",
          "bm2b_sijl/BIOMD0000000003_S_abs.jl", "bm2b_sijl/BIOMD0000000003_S_rel.jl", "bm2b_sijl/BIOMD0000000012_S_abs.jl",
          "bm2b_sijl/BIOMD0000000012_S_rel.jl", "bm2b_sijl/local863/BIOMD0000000863_S_abs_local.jl", "bm2b_sijl/local863/BIOMD0000000863_S_rel_local.jl",
          "bm2b_sijl/run_bm2b.jl"]


def history(path):
    fam = "hist_bm3" if path.startswith("bm3_sijl/") else "hist_bm2b"
    key = os.path.basename(path)[:-3]
    err, res = None, False
    for l in open(SRC[fam][0]):
        c = l.rstrip("\n").split("\t")
        if len(c) >= 3 and c[1] == "__error__" and c[0] == key:
            err = c[2]
        elif len(c) >= 2 and f"{c[0]}_{c[1]}" == key:
            res = True
    return dict(status="error", first_line=err) if err is not None else (dict(status="result", first_line=None) if res else dict(status="absent", first_line=None))


for p in CPATHS:
    r = rows[p]; role, fam = ROLE[r[0]]
    inv["comparator"][p] = dict(sha256=r[2], role=role, family=fam, content_id=r[2],
                                historical_record=history(p) if role == "historical" else dict(status="absent", first_line=None))
json.dump(inv, open(f"{OUT}/SYNTHETIC_INVENTORY_v1.json", "w"), indent=1, sort_keys=True)

# ---------------------------------------------------------------------------------------------------------- records
recs = []
EX = lambda status="completed": dict(status=status, seconds=(1.0 if status == "completed" else None), error=(None if status == "completed" else f"synthetic {status}"))


def base(kind, f, engine=None, contract=None, producer=("frozen harness v3", HARNESS)):
    r = dict(schema="torus-cohort-record/1", kind=kind, file=f + ".xml", sha256=inv["models"][f + ".xml"]["sha256"], producer=dict(name=producer[0], sha256=producer[1]))
    if engine:
        r["engine"] = dict(name=engine, sha256=ENGINES[engine])
    if contract:
        r["contract"] = contract
    return r


# endpoint: overrides by (engine, model, contract): "absent" (no record), or an execution status with a null payload
EP_OVR = {("v4.3", "NC01_cancelled_factor_restricting", "b"): "absent", ("v4.3", "B2a_rule_defined_symbol", "a"): "time limit",
          ("v4.5", "FIA5_value_setting", "a"): "crash", ("v4.5", "C2f_literal_without_exact_value", "a"): "absent",
          ("v4.5", "C2f_literal_without_exact_value", "b"): "absent"}
for e, pop in (("v4.3", FILES), ("v4.5", IN45)):
    for f in pop:
        m = f[:-5]
        for c in ("a", "b"):
            o = EP_OVR.get((e, m, c), "completed")
            if o == "absent":
                continue
            r = base("endpoint", f, e, c, ("cohort wrapper v0.3", WRAPPER))
            r["execution"] = EX(o); r["payload"] = POOL[f"{e}|{f}|{c}"] if o == "completed" else None
            recs.append(r)
            if (e, m, c) == ("v4.3", "NC08_witness_closure", "a"):
                recs.append(json.loads(json.dumps(r)))                 # identical duplicate (OC6)
# steady state: synthetic status
for e, pop in (("v4.3", FILES), ("v4.5", IN45)):
    for f in pop:
        m = f[:-5]
        for c in ("a", "b"):
            r = base("steady", f, e, c); r["execution"] = EX()
            r["payload"] = dict(status="no initial assignment" if m in ("F01_assembly_volume", "F11_mm_cancel") else
                                ("unresolved" if m == "B3a_identically_zero_restriction" else "certified compatible"))
            recs.append(r)
# reconstruction
REC = {"FIA5_value_setting": dict(E2b="FAIL"), "FIA1_sum": dict(E2a="FAIL"), "NC01_cancelled_factor_restricting": dict(E3="FAIL"),
       "NC07_observation_restricted": dict(E3="MISSING"), "B7b_restricted_cap_without_closure": dict(E2b="FAIL"),
       "C2f_literal_without_exact_value": dict(E2a="NOT APPLICABLE", E2b="NOT APPLICABLE")}
for e, pop in (("v4.3", FILES), ("v4.5", IN45)):
    for f in pop:
        m = f[:-5]
        v = dict(E1="PASS", E2a="PASS", E2b="PASS", E3="PASS" if inv["models"][f + ".xml"]["e3_applicable"] else "NOT APPLICABLE")
        v.update(REC.get(m, {}))
        r = base("reconstruction", f, e); r["execution"] = EX(); r["payload"] = v; recs.append(r)
# Layer 1
BLOCKS = ["L1-A", "L1-B", "L1-C", "L1-D", "L1-E", "L1-F", "L1-H"]
OUTC = ["value_scaled", "band_rounding_value_scaled", "band_rounding_term_scaled", "term_scaled_only", "outside_qualified_regime", "not_formed",
        "reference_disagreement", "discrepancy"]


def blk(verdict="PASS", kappa=1.0, tested=12, notformed=0, **counts):
    oc = {k: 0 for k in OUTC}
    if verdict != "NOT APPLICABLE":
        oc["value_scaled"] = 8 - sum(counts.values())
    oc.update(counts)
    return dict(verdict=verdict, outcomes=oc, largest_kappa=(None if verdict == "NOT APPLICABLE" else kappa),
                configs_tested=(0 if verdict == "NOT APPLICABLE" else tested), configs_not_formed=notformed)


L1 = {"F01_assembly_volume": {"L1-B": blk("NOT APPLICABLE")}, "FIA1_sum": {"L1-C": blk("FAIL", discrepancy=1)},
      "NC07_observation_restricted": {"L1-B": blk("UNRESOLVED", reference_disagreement=1)}, "NC08_witness_closure": {"L1-D": blk("FAIL", discrepancy=2)},
      "B7b_restricted_cap_without_closure": {"L1-B": blk("UNRESOLVED", reference_disagreement=1)}, "B3a_identically_zero_restriction": {"L1-E": blk("PARTIAL")},
      "C1a_known_exponent_dependency_target": {"L1-A": blk("PASS", notformed=1, not_formed=1)},
      "C2f_literal_without_exact_value": {"L1-C": blk("PASS", term_scaled_only=1)},
      "B6c_fixed_target_denominator": {"L1-A": blk("PASS", band_rounding_value_scaled=2)},
      "FIA6_nonrational": {"L1-C": blk("PASS", kappa=5000.0, outside_qualified_regime=1)},
      "C2d_W2_rational_decimal_argument": {"L1-F": blk("PASS", band_rounding_value_scaled=1)}}
for e, pop in (("v4.3", FILES), ("v4.5", IN45)):
    for f in pop:
        m = f[:-5]
        b = {k: blk() for k in BLOCKS}
        b.update(L1.get(m, {}))
        if e == "v4.5" and m == "NC08_witness_closure":
            b["L1-D"] = blk()                                           # no discrepancy under v4.5
        r = base("layer1", f, e); r["execution"] = EX(); r["payload"] = dict(blocks=b); recs.append(r)
# manifest
MAN = {"F11_mm_cancel": dict(CONFORMING=4, UNDOCUMENTED=1), "FIA5_value_setting": dict(domain_flags=["positive orthant assumed"]),
       "B6c_fixed_target_denominator": dict(CONFORMING=4, INCONSISTENT=1)}
for e, pop in (("v4.3", FILES), ("v4.5", IN45)):
    for f in pop:
        v = dict(CONFORMING=5, UNDOCUMENTED=0, INCONSISTENT=0, domain_flags=[]); v.update(MAN.get(f[:-5], {}))
        r = base("manifest", f, e); r["execution"] = EX(); r["payload"] = v; recs.append(r)
# L1-G over the snapshot
for f in FILES + SNAP_ONLY:
    m = f[:-5]
    vd = {"census": "PASS", "v4.3": "PASS", "v4.5": "PASS"}
    if m == "B7b_restricted_cap_without_closure":
        vd = {"census": "UNRESOLVED", "v4.3": "UNRESOLVED", "v4.5": "UNRESOLVED"}
    if m == "FBD_basis":
        vd["v4.5"] = "PARTIAL"
    r = base("l1g", f); r["execution"] = EX(); r["payload"] = dict(scanner=[], verdicts=vd); recs.append(r)
# comparator
EXR = {}
for fam in ("bm3", "bm2b"):
    for l in open(SRC[fam][0]):
        d = json.loads(l)
        if d.get("file"):
            EXR[(fam, d["file"])] = d
L3B = ["L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H"]
allpass = {b: "PASS" for b in L3B}
L3 = {"bm3_sijl/BIOMD0000000003_S_abs.jl": dict(allpass), "bm2b_sijl/BIOMD0000000003_S_abs.jl": dict(allpass, **{"L3-E": "FAIL"}),
      "bm3_sijl/BIOMD0000000003_S_rel.jl": dict(allpass), "bm2b_sijl/BIOMD0000000003_S_rel.jl": dict(allpass),
      "bm2b_sijl/local863/BIOMD0000000863_S_abs_local.jl": dict(allpass), "bm2b_sijl/local863/BIOMD0000000863_S_rel_local.jl": dict(allpass)}
for p in CPATHS:
    ci = inv["comparator"][p]
    fam = "bm3" if p.startswith("bm3_sijl/") else "bm2b"
    r = dict(schema="torus-cohort-record/1", kind="comparator", path=p, sha256=ci["sha256"], producer=dict(name="extraction script v3 with frozen harness v3", sha256=EXTRACT))
    r["execution"] = EX()
    r["payload"] = dict(role=ci["role"], extraction=(None if ci["role"] == "runner" else EXR[(fam, os.path.basename(p))]), L3=L3.get(p),
                        domain_flag=(p == "bm3_sijl/BIOMD0000000003_S_rel.jl"))
    recs.append(r)
with open(f"{OUT}/SYNTHETIC_RECORDS_v1.jsonl", "w") as fh:
    for r in recs:
        fh.write(json.dumps(r, sort_keys=True) + "\n")
kinds = {}
for r in recs:
    kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
print("records:", len(recs), kinds, "| models:", len(inv["models"]), "| comparator paths:", len(inv["comparator"]))
print({p: (c["role"], c["historical_record"]["status"], (c["historical_record"]["first_line"] or "")[:60]) for p, c in inv["comparator"].items()})
print({f: (m["ia_elements"], m["e3_applicable"]) for f, m in inv["models"].items()})
