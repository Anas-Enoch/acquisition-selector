#!/usr/bin/env python3
"""TORUS historical Julia extraction: reading and bookkeeping of the two extraction outputs, version 1.
Written and hashed BEFORE the extraction was run (owner directive of 2026-12-12).

It reads text records only: the frozen inventory, the frozen declared symbol maps, the argument lists recorded at run
time and the two JSONL outputs. It compares hashes, names and counts. It does not compare any equation with TORUS,
runs no engine, no wrapper and no identifiability code, and repairs nothing: every failure, missing record, partial
record or mismatch is listed as found.

Kept apart, as the directive requires: historical source instances (one per argument, never merged), distinct source
files (by SHA-256 of the file), extracted model blocks (by SHA-256 of the `@ODEmodel` block), local control copies.

usage: check_extraction_v1.py INVENTORY.tsv SYMBOL_MAPS.json ARGS_bm3.txt BM3.jsonl ARGS_bm2b.txt BM2B.jsonl OUT.json
"""
import csv, hashlib, json, sys

inv_p, maps_p, a3_p, j3_p, a2_p, j2_p, out_p = sys.argv[1:8]
EXPECT = {"BM3": dict(instances=450, local=0), "BM2-B": dict(instances=42, local=2)}
SCRIPT = "72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976"
FIXTURE_ENV = dict(julia="1.13.1", manifest_toml_sha256="e6f3fd8b9246876d4b24506201f9922c461569fcb7a84743dfa982bd238625e1",
                   project_toml_sha256="8051cf63ef0a6c80e84d20083c66e143e02df2c901811f915722f4da8f1ff654",
                   StructuralIdentifiability="0.5.34", AbstractAlgebra="0.50.3", Nemo="0.56.2")   # extraction of 12 Dec 01:40Z (fixtures)
REQUIRED = ["file", "sha256", "block_sha256", "status", "generators", "states", "parameters", "outputs", "inputs", "x_equations", "y_equations"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
strip = lambda n: n[:-3] if n.endswith("(t)") else n

inv = {r["path"]: r for r in csv.DictReader(open(inv_p), delimiter="\t")}
maps = json.load(open(maps_p))["files"]


def read(args_p, jsonl_p, pop):
    args = [l.strip() for l in open(args_p) if l.strip()]
    lines = [l for l in open(jsonl_p).read().split("\n") if l.strip()]
    recs, bad_json = [], []
    for i, l in enumerate(lines):
        try:
            recs.append(json.loads(l))
        except Exception as e:
            bad_json.append(dict(line=i + 1, error=str(e)[:120])); recs.append(None)
    env = recs[0] if recs and isinstance(recs[0], dict) and recs[0].get("record") == "environment" else None
    body = recs[1:] if env is not None else recs
    rows = []
    for i, path in enumerate(args):
        r = body[i] if i < len(body) else None
        iv = inv.get(path)
        local = "/local863/" in path
        row = dict(population=pop, instance=path, position=i + 1, local_control_copy=local, in_frozen_inventory=iv is not None,
                   inventory_population=iv["population"] if iv else None, source_sha256_frozen=iv["sha256"] if iv else None)
        if r is None:
            row.update(record="missing"); rows.append(row); continue
        base = path.rsplit("/", 1)[1]
        row.update(record_file=r.get("file"), order_matches=r.get("file") == base, status=r.get("status"), error=r.get("error"),
                   source_sha256_extracted=r.get("sha256"), block_sha256=r.get("block_sha256"))
        if r.get("status") == "ok":
            miss = [k for k in REQUIRED if k not in r]
            row["record"] = "partial" if miss else "ok"
            row["missing_fields"] = miss
            row["source_hash_equals_frozen"] = bool(iv) and r.get("sha256") == iv["sha256"]
            if not miss:
                st, pa, ou = [strip(x) for x in r["states"]], list(r["parameters"]), [strip(x) for x in r["outputs"]]
                row.update(n_states=len(st), n_parameters=len(pa), n_outputs=len(ou), n_inputs=len(r["inputs"]),
                           equations_for_every_state=sorted(strip(k) for k in r["x_equations"]) == sorted(st),
                           equations_for_every_output=sorted(strip(k) for k in r["y_equations"]) == sorted(ou),
                           generators_are_states_outputs_inputs_parameters=sorted(strip(g) for g in r["generators"]) == sorted(st + ou + [strip(x) for x in r["inputs"]] + pa))
                key = path if path in maps else None
                if local:                                   # the declared maps cover the 492 instances; a local copy is read against its frozen original
                    key = path.replace("/local863/", "/").replace("_local.jl", ".jl")
                    key = key if key in maps else None
                    row["symbol_map_of"] = key
                if key is None:
                    row["symbol_map"] = "no declared map for this instance"
                else:
                    bound = set(maps[key]["bound"]); have = set(st) | set(pa)
                    row.update(symbol_map="covered" if have == bound else "MISMATCH", symbols_extracted=len(have), symbols_declared=len(bound),
                               extracted_not_declared=sorted(have - bound), declared_not_extracted=sorted(bound - have),
                               outputs_declared=maps[key].get("outputs"), outputs_match_declared=maps[key].get("outputs") == len(ou),
                               map_source_sha256_equals_extracted=maps[key].get("sha256") == r.get("sha256"))
                row["content_sha256"] = hashlib.sha256(json.dumps({k: r[k] for k in REQUIRED if k not in ("file", "sha256")}, sort_keys=True).encode()).hexdigest()
        else:
            row["record"] = "failed"
            row["source_hash_equals_frozen"] = None    # the script writes no hash for a failed file
        rows.append(row)
    extra = len(body) - len(args)
    return dict(population=pop, arguments=len(args), lines=len(lines), unreadable_lines=bad_json, environment=env, records_beyond_arguments=max(extra, 0),
                output_sha256=sha(jsonl_p), args_sha256=sha(args_p)), rows


H3, R3 = read(a3_p, j3_p, "BM3")
H2, R2 = read(a2_p, j2_p, "BM2-B")
rows = R3 + R2


def summary(pop, head, rs):
    main = [r for r in rs if not r["local_control_copy"]]; loc = [r for r in rs if r["local_control_copy"]]
    c = lambda sel, k: sum(1 for r in sel if r.get("record") == k)
    ok = [r for r in rs if r.get("record") == "ok"]
    return dict(expected_instances=EXPECT[pop]["instances"], expected_local_copies=EXPECT[pop]["local"], arguments=head["arguments"],
                instances=len(main), local_copies=len(loc),
                instances_ok=c(main, "ok"), instances_failed=c(main, "failed"), instances_missing=c(main, "missing"), instances_partial=c(main, "partial"),
                local_ok=c(loc, "ok"), local_failed=c(loc, "failed"), local_missing=c(loc, "missing"), local_partial=c(loc, "partial"),
                order_mismatches=[r["instance"] for r in rs if r.get("order_matches") is False],
                not_in_frozen_inventory=[r["instance"] for r in rs if not r["in_frozen_inventory"]],
                source_hash_differs_from_frozen=[r["instance"] for r in ok if r.get("source_hash_equals_frozen") is False],
                structure_problems=[r["instance"] for r in ok if not (r["equations_for_every_state"] and r["equations_for_every_output"] and r["generators_are_states_outputs_inputs_parameters"])],
                symbol_map_covered=sum(1 for r in ok if r.get("symbol_map") == "covered"),
                symbol_map_mismatch=[r["instance"] for r in ok if r.get("symbol_map") == "MISMATCH"],
                symbol_map_absent=[r["instance"] for r in ok if r.get("symbol_map") == "no declared map for this instance"],
                outputs_differ_from_declared=[r["instance"] for r in ok if r.get("outputs_match_declared") is False],
                models_with_inputs=[r["instance"] for r in ok if r.get("n_inputs")],
                failures=[dict(instance=r["instance"], error=(r.get("error") or "")[:300]) for r in rs if r.get("record") == "failed"],
                distinct_source_files_extracted=len({r["source_sha256_extracted"] for r in ok}), distinct_blocks_extracted=len({r["block_sha256"] for r in ok}),
                unreadable_lines=head["unreadable_lines"], records_beyond_arguments=head["records_beyond_arguments"])


ok = [r for r in rows if r.get("record") == "ok"]
by_src, by_blk = {}, {}
for r in ok:
    by_src.setdefault(r["source_sha256_extracted"], []).append(r); by_blk.setdefault(r["block_sha256"], []).append(r)
same_src_diff_content = [[x["instance"] for x in v] for v in by_src.values() if len({x["content_sha256"] for x in v}) > 1]
same_blk_diff_content = [[x["instance"] for x in v] for v in by_blk.values() if len({x["content_sha256"] for x in v}) > 1]
b3 = {r["instance"].rsplit("/", 1)[1]: r for r in R3}
pairs = []
for r in R2:
    if r["local_control_copy"]:
        o = next((x for x in R2 if x["instance"] == r["instance"].replace("/local863/", "/").replace("_local.jl", ".jl")), None)
        pairs.append(dict(kind="local control copy against its frozen original", a=r["instance"], b=o["instance"] if o else None,
                          source_bytes_identical=bool(o) and r.get("source_sha256_frozen") is not None and r.get("source_sha256_frozen") == o.get("source_sha256_frozen"),
                          block_identical=bool(o) and r.get("block_sha256") is not None and r.get("block_sha256") == o.get("block_sha256"),
                          extracted_content_identical=bool(o) and r.get("content_sha256") is not None and r.get("content_sha256") == o.get("content_sha256")))
    else:
        o = b3.get(r["instance"].rsplit("/", 1)[1])
        if o:
            pairs.append(dict(kind="BM2-B instance against the BM3 instance of the same name", a=r["instance"], b=o["instance"],
                              source_bytes_identical=r.get("source_sha256_frozen") is not None and r.get("source_sha256_frozen") == o.get("source_sha256_frozen"),
                              block_identical=r.get("block_sha256") is not None and r.get("block_sha256") == o.get("block_sha256"),
                              extracted_content_identical=r.get("content_sha256") is not None and r.get("content_sha256") == o.get("content_sha256")))
env3, env2 = H3["environment"], H2["environment"]
envchk = dict(bm3=env3, bm2b=env2, both_present=env3 is not None and env2 is not None,
              identical_in_both_runs=env3 is not None and env3 == env2,
              script_is_frozen_v3=bool(env3) and bool(env2) and env3.get("script_sha256") == SCRIPT and env2.get("script_sha256") == SCRIPT,
              against_fixture_extraction_of_12_Dec={k: dict(then=v, now=(env3 or {}).get(k), same=(env3 or {}).get(k) == v) for k, v in FIXTURE_ENV.items()},
              historical_identity="NOT ESTABLISHED by this record: it shows the environment of the extraction, not the environment of the BM3 or BM2-B runs")
frozen_distinct = len({inv[r["instance"]]["sha256"] for r in rows if r["in_frozen_inventory"] and not r["local_control_copy"]})
out = dict(check="check_extraction_v1.py version 1", inputs=dict(inventory=sha(inv_p), symbol_maps=sha(maps_p)), outputs=dict(bm3=H3, bm2b=H2),
           by_population={"BM3": summary("BM3", H3, R3), "BM2-B": summary("BM2-B", H2, R2)},
           totals=dict(source_instances=sum(1 for r in rows if not r["local_control_copy"]), expected_source_instances=492,
                       local_control_copies=sum(1 for r in rows if r["local_control_copy"]), expected_local_control_copies=2,
                       distinct_source_files_in_frozen_inventory=frozen_distinct, expected_distinct_source_files=460,
                       records_ok=len(ok), records_failed=sum(1 for r in rows if r.get("record") == "failed"),
                       records_missing=sum(1 for r in rows if r.get("record") == "missing"), records_partial=sum(1 for r in rows if r.get("record") == "partial"),
                       distinct_source_files_extracted=len(by_src), distinct_blocks_extracted=len(by_blk),
                       identical_source_bytes_but_different_extraction=same_src_diff_content, identical_block_but_different_extraction=same_blk_diff_content),
           pairs=dict(count=len(pairs), source_bytes_identical=sum(p["source_bytes_identical"] for p in pairs), block_identical=sum(p["block_identical"] for p in pairs),
                      extracted_content_identical=sum(p["extracted_content_identical"] for p in pairs),
                      bytes_identical_but_extraction_differs=[p for p in pairs if p["source_bytes_identical"] and not p["extracted_content_identical"]], detail=pairs),
           environment=envchk, rows=rows)
json.dump(out, open(out_p, "w"), indent=1)
for pop in ("BM3", "BM2-B"):
    s = out["by_population"][pop]
    print(pop, {k: v for k, v in s.items() if not isinstance(v, list) or v})
print("totals", {k: v for k, v in out["totals"].items() if not isinstance(v, list) or v})
print("pairs", {k: v for k, v in out["pairs"].items() if k != "detail" and (not isinstance(v, list) or v)})
print("environment", {k: v for k, v in envchk.items() if k not in ("bm3", "bm2b")})
