#!/usr/bin/env python3
"""make_bindings_v1.py — the bindings files of the cohort driver v1 (driver specification v1, section 3), written before any driver
code exists. B_QUAL.json binds the qualification; B_PROD_TEMPLATE.json binds production, with the files still to be transferred from
the Mac left as null paths and their frozen hashes where known. usage: make_bindings_v1.py SETUP_OUT OUT_DIR"""
import hashlib, json, os, sys
S, OUT = sys.argv[1], sys.argv[2]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
SV = "/home/claude/semver"; PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"; UP = "/mnt/user-data/uploads/github.pathway"
H = f"{SV}/v3/harness"; W = f"{SV}/cohort_wrapper_v0.3"; AG = f"{PROTO}/aggregation_v1/impl_c1"
FR = f"{UP}/torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/frozen_v1"
code = {
 "engine_v43": "/home/claude/torus_repro/torus/lie/biomodels_torus.py", "engine_v44": "/home/claude/torus_repro/torus/biomodels_torus.py",
 "engine_v45": "/home/claude/torus_v45/biomodels_torus_v4_5.py",
 "harness_sv_core": f"{H}/sv_core.py", "harness_sv_contract": f"{H}/sv_contract.py", "harness_sv_export": f"{H}/sv_export.py",
 "harness_sv_scan": f"{H}/sv_scan.py", "harness_run_qualification_v3": f"{H}/run_qualification_v3.py",
 "wrapper_cw_endpoint": f"{W}/cw_endpoint.py", "wrapper_cw_exact": f"{W}/cw_exact.py", "wrapper_cw_accept": f"{W}/cw_accept.py",
 "exact_census": "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py",
 "reader_x": "/mnt/attach/outputs/exact_census_v0_2/exact_census_v0_2_r3.py",
 "item3_code": "/home/claude/torus_repro/torus/torus_paper/review_2026-12-01/ode_scaling.py",
 "reason_table": f"{SV}/v3/fixtures/files/expected_v3.json",
 **{f"aggregator_{n[:-3]}": f"{AG}/{n}" for n in ("agg_ranks.py", "aggregate.py", "check_output.py", "inventory.py")}}
FIXED = {"engine_v43": "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35", "engine_v44": "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170",
         "engine_v45": "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52", "exact_census": "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470",
         "reader_x": "b556a3dfd7ac7723943497f9e4142f80ff0cef375dd5101c80aabff194ce1e68", "item3_code": "94003284d48bbd424ceca37b6375b02c5513293498e8c23413814d179b88709d",
         "wrapper_cw_endpoint": "f20fd4ba188b41e4b5912b490e3110bc57c8c5f4d39709d7f2e544d97888fda5", "wrapper_cw_exact": "afdb5c7091ce7209c0315788ccee95d78a8bf6203d16fa58c03d3076ab9be0a4",
         "wrapper_cw_accept": "695a0655070f865074f516417f27609212bbb3e232fb64f4d7ab8b4d21a6c44c"}
harness_man = {os.path.basename(n): h for h, n in (l.split() for l in open(f"{SV}/v3/HARNESS_v3.sha256") if l[:1] in "0123456789abcdef" and len(l.split()) == 2)}
fixman = {n.replace("./files/", ""): h for h, n in (l.split() for l in open(f"{SV}/v3/fixtures/FIXTURES_v3.sha256"))}
c1 = {os.path.basename(n): h for h, n in (l.split() for l in open(f"{PROTO}/aggregation_v1/C1/C1_PRE_RUN.sha256") if not l.startswith("#"))}
files = {}
for role, p in code.items():
    h = sha(p)
    want = FIXED.get(role) or (harness_man.get(os.path.basename(p)) if role.startswith("harness_") else None) or \
        (fixman.get("expected_v3.json") if role == "reason_table" else None) or (c1.get(os.path.basename(p)) if role.startswith("aggregator_") else None)
    assert want == h, f"{role}: {p} is not the frozen file ({h} vs {want})"
    files[role] = dict(path=p, sha256=h)
common = dict(bindings_version="torus-driver-bindings/1", seed=20261011,
              limits=dict(model_s=900, rerun_s=240, preflight_s=60, task_s=900, l1g_s=900, comparator_s=900),
              side_t={"BM3": "v4.4", "BM2-B": "v4.3", "FIXTURE": "v4.5"}, engines={"v4.3": "engine_v43", "v4.4": "engine_v44", "v4.5": "engine_v45"},
              saved_runs={"A": "saved_census", "D": "saved_v45"}, status_sources={"census": "saved_census", "v4.3": "saved_v43", "v4.5": "saved_v45"})
# qualification
q = dict(common, mode="qualification", files=dict(files))
for role, p in (("inventory", f"{S}/QINV.json"), ("saved_census", f"{S}/reference_runs/census_v44/torus_results.jsonl"),
                ("saved_v43", f"{S}/reference_runs/v43/torus_results.jsonl"), ("saved_v45", f"{S}/reference_runs/v45/torus_results.jsonl"),
                ("item3_results", f"{S}/ITEM3_FIXTURE.jsonl"), ("case_table", f"{S}/CASE_TABLE_FIXTURE.json"),
                ("extraction_FIXTURE", f"{SV}/v3/extraction/julia_extraction_v3.jsonl")):
    q["files"][role] = dict(path=p, sha256=sha(p))
assert q["files"]["extraction_FIXTURE"]["sha256"] == harness_man["julia_extraction_v3.jsonl"], "fixture extraction is not the frozen file"
q["dirs"] = dict(snapshot=f"{S}/snapshot", comparator_sources=f"{SV}/v3/fixtures/files", maps=f"{SV}/v3/fixtures/files", models=f"{SV}/v3/fixtures/files")
q["model_name_rule"] = "fixture: model + '_L2V4.xml' in dirs.models"
json.dump(q, open(f"{OUT}/B_QUAL.json", "w"), indent=1, sort_keys=True)
# production template
pr = dict(common, mode="production", files=dict(files))
for role, p, h in (("inventory_tsv", f"{FR}/COHORT_SOURCE_INVENTORY_v0.2.tsv", "41b0638f4ebabfcc16edd2675f3a419b1fd0d3446a95605e4956af69b9915634"),
                   ("inventory_populations", f"{FR}/COHORT_POPULATIONS_v0.2.json", "7d64f424b948b73e159226206f7a209726f52f5463376aaeab5762096009c506"),
                   ("saved_census", f"{UP}/lie/runs/ebi_user_full_v44_derived/torus_results.jsonl", "7a3cfdfc9ad429751a0eac4af4ab6edba2fb45d67eff5733f962a9be6745cb29"),
                   ("saved_v43", f"{UP}/lie/runs/ebi_user_full_v43/torus_results.jsonl", "2069cf2e9ed43e40fa7efc74f09eee63ddf40265249a32481cc7be891c1973e7"),
                   ("saved_v45", f"{UP}/lie/runs/ebi_user_full_v45/torus_results.jsonl", "502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be"),
                   ("item3_results", "/home/claude/torus_repro/torus/torus_paper/review_2026-12-01/ode_scaling_results.jsonl", "32af2c28136c3b4a37ab7557c058cdd8c88c80466a6c42a7f3accceb8406b604"),
                   ("hist_bm3", f"{UP}/bm3_sijl/sijl_results.tsv", "a2ec3ac8f5618500b3e5daeaabc51db76672f5b51e6d723e71b7eb8032226986"),
                   ("hist_bm2b", f"{UP}/bm2b_sijl/sijl_results.tsv", "ef99603695a66c8338c971fdc9f90de3c48564180304954adaa1a519c9b98703"),
                   ("extraction_BM3", f"{PROTO}/julia_extraction_bm3.jsonl", "7154e742edc327efe6d379d90b840c2291f462f2d061a47f206e68e7319cf361"),
                   ("extraction_BM2-B", f"{PROTO}/julia_extraction_bm2b.jsonl", "20a6172cced8c6ec6abbacc523d27daedd4807860e7a9ca2e07b00bec167418b"),
                   ("symbol_maps", f"{FR}/SYMBOL_MAPS_DRYRUN_v0.2.json", None)):
    hh = sha(p)
    assert h is None or hh == h, f"{role} is not the frozen file"
    pr["files"][role] = dict(path=p, sha256=hh)
pr["files"]["seed_record_v43"] = dict(path=None, sha256="fb04967e72328c1b965cf2deab38785b3821370915fe0f99e7a96d1debd24aa5", transfer="lie/runs/ebi_user_full_v43/torus_summary.json")
pr["files"]["seed_record_v45"] = dict(path=None, sha256="80e0df088096c1bdbe1e4b19b2268c27c546ecf52b3bc358b90c236a26e8cfc4", transfer="lie/runs/ebi_user_full_v45/torus_summary.json")
pr["files"]["predictions_BM3"] = dict(path=None, sha256="b1c705bc78ffca5cf9960412c12b0f8a723958f68fec5f33e2455d397e6beb82", transfer="bm3_sijl/predictions.json")
pr["files"]["predictions_BM2-B"] = dict(path=None, sha256="171247be2cba8be8d30394f5cc2fe35bff85a089c0b9493d69ddf432ce25c3e6", transfer="bm2b_sijl/predictions.json")
pr["files"]["case_table"] = dict(path=None, sha256=None, note="built by build_case_table.py at production preparation; its hash is added then")
pr["dirs"] = dict(snapshot=None, comparator_sources=None, maps=None, models=None,
                  note="snapshot: biomodels_cache_ebi_full (1,058 files, transferred); comparator_sources: the repository root holding bm3_sijl/ and bm2b_sijl/; maps: written by build_case_table.py; models: the snapshot")
pr["model_name_rule"] = "cohort: model + '.xml' in dirs.models"
json.dump(pr, open(f"{OUT}/B_PROD_TEMPLATE.json", "w"), indent=1, sort_keys=True)
print("bindings written:", len(q["files"]), "qualification roles,", len(pr["files"]), "production roles")
