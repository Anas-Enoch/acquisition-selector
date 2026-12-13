#!/usr/bin/env python3
"""TORUS historical Julia extraction: argument membership, order and multiplicity against the frozen inventory, and details read
from EXTRACTION_CHECK_v1.json. Written AFTER the extraction (owner instruction of 2026-12-12, item 3). Reads records only.
usage: verify_arguments_v1.py INVENTORY.tsv RUN_DIR OUT.json"""
import collections, csv, hashlib, json, os, sys
inv_p, run, out_p = sys.argv[1:4]
inv = list(csv.DictReader(open(inv_p), delimiter="\t"))
pop = lambda key: [r["path"] for r in inv if r["population"].startswith(key)]
frozen = {"BM3": pop("BM3 Julia source"), "BM2-B": pop("BM2-B Julia source"), "local": pop("BM2-B amendment 3 local")}
args = {"BM3": [l.strip() for l in open(f"{run}/ARGS_bm3.txt") if l.strip()], "BM2-B+local": [l.strip() for l in open(f"{run}/ARGS_bm2b.txt") if l.strip()]}
exp = {"BM3": frozen["BM3"], "BM2-B+local": frozen["BM2-B"] + frozen["local"]}
A = {}
for k in args:
    a, e = args[k], exp[k]
    dup = [p for p, n in collections.Counter(a).items() if n > 1]
    A[k] = dict(arguments=len(a), frozen_inventory_paths=len(e), same_set=set(a) == set(e), in_arguments_not_in_inventory=sorted(set(a) - set(e)),
                in_inventory_not_in_arguments=sorted(set(e) - set(a)), duplicates_in_arguments=dup, every_path_exactly_once=not dup and set(a) == set(e) and len(a) == len(e),
                order_is_the_inventory_order=a == e, order_is_main_files_sorted_then_local_sorted=a == sorted(p for p in a if "/local863/" not in p) + sorted(p for p in a if "/local863/" in p),
                args_sha256=hashlib.sha256(open(f"{run}/ARGS_{'bm3' if k == 'BM3' else 'bm2b'}.txt", "rb").read()).hexdigest())
C = json.load(open(f"{run}/EXTRACTION_CHECK_v1.json")); rows = C["rows"]
hist = [r for r in rows if not r["local_control_copy"]]; loc = [r for r in rows if r["local_control_copy"]]
ok = lambda rs: [r for r in rs if r["record"] == "ok"]
by_frozen = collections.defaultdict(list)
for r in hist:
    by_frozen[r["source_sha256_frozen"]].append(r)
blk = collections.defaultdict(list)
for r in ok(rows):
    blk[r["block_sha256"]].append(r["instance"])
shared = [v for v in blk.values() if len(v) > 1]
kinds = collections.Counter()
for v in shared:
    pops = sorted({("local" if "/local863/" in p else p.split("/")[0]) for p in v})
    names = {p.rsplit("/", 1)[1].replace("_local.jl", ".jl") for p in v}
    kinds[("+".join(pops), "same file name" if len(names) == 1 else "different file names")] += 1
b12 = [r for r in rows if "BIOMD0000000012" in r["instance"]]
lines2 = [l for l in open(f"{run}/julia_extraction_bm2b.jsonl").read().split("\n") if l.strip()]
b12_raw = [json.loads(l) for l in lines2[1:] if "BIOMD0000000012" in json.loads(l).get("file", "")]
D = dict(arguments=A,
         instances=dict(historical=len(hist), historical_ok=len(ok(hist)), historical_failed=sum(r["record"] == "failed" for r in hist), historical_missing=sum(r["record"] == "missing" for r in hist),
                        historical_partial=sum(r["record"] == "partial" for r in hist), local=len(loc), local_ok=len(ok(loc))),
         distinct_historical_source_contents=dict(in_frozen_inventory=len(by_frozen), every_instance_ok=sum(all(x["record"] == "ok" for x in v) for v in by_frozen.values()),
                                                  every_instance_failed=sum(all(x["record"] == "failed" for x in v) for v in by_frozen.values()),
                                                  mixed=sum(len({x["record"] for x in v}) > 1 for v in by_frozen.values()),
                                                  contents_with_two_instances=sum(len(v) == 2 for v in by_frozen.values()), contents_with_more=sum(len(v) > 2 for v in by_frozen.values())),
         local_control_contents=dict(distinct=len({r["source_sha256_frozen"] for r in loc}), also_a_historical_content=sum(r["source_sha256_frozen"] in by_frozen for r in loc)),
         source_hash=dict(ok_records=len(ok(rows)), extracted_equals_frozen=sum(r.get("source_hash_equals_frozen") is True for r in ok(rows)), failed_records_carry_no_hash=sum(r["record"] == "failed" for r in rows)),
         blocks=dict(distinct_blocks_among_ok_records=len(blk), blocks_shared_by_more_than_one_instance=len(shared), instances_in_shared_blocks=sum(len(v) for v in shared),
                     shared_block_kinds={f"{a}: {b}": n for (a, b), n in sorted(kinds.items())},
                     identical_block_but_different_extraction=C["totals"]["identical_block_but_different_extraction"], identical_source_bytes_but_different_extraction=C["totals"]["identical_source_bytes_but_different_extraction"]),
         structure=dict(ok_records=len(ok(rows)), equations_for_every_state=sum(r["equations_for_every_state"] for r in ok(rows)), equations_for_every_output=sum(r["equations_for_every_output"] for r in ok(rows)),
                        generators_consistent=sum(r["generators_are_states_outputs_inputs_parameters"] for r in ok(rows)), records_with_inputs=sum(bool(r["n_inputs"]) for r in ok(rows)),
                        states_min_max=[min(r["n_states"] for r in ok(rows)), max(r["n_states"] for r in ok(rows))], parameters_min_max=[min(r["n_parameters"] for r in ok(rows)), max(r["n_parameters"] for r in ok(rows))]),
         symbol_maps=dict(historical_ok_with_declared_map=sum(r.get("symbol_map") == "covered" for r in ok(hist)), historical_ok=len(ok(hist)), mismatches=[r["instance"] for r in ok(rows) if r.get("symbol_map") == "MISMATCH"],
                          without_map=[r["instance"] for r in ok(rows) if r.get("symbol_map") == "no declared map for this instance"],
                          symbols_extracted_total=sum(r["symbols_extracted"] for r in ok(hist)), symbols_declared_total=sum(r["symbols_declared"] for r in ok(hist)),
                          outputs_equal_declared=sum(r.get("outputs_match_declared") is True for r in ok(hist)), map_source_hash_equals_extracted=sum(r.get("map_source_sha256_equals_extracted") is True for r in ok(hist)),
                          local_copies_against_the_map_of_their_original=[(r["instance"], r.get("symbol_map_of"), r.get("symbol_map")) for r in loc],
                          failed_instances_not_assessed=[r["instance"] for r in hist if r["record"] == "failed"]),
         biomd12=dict(instances_in_arguments=[r["instance"] for r in b12], records=[dict(instance=r["instance"], record=r["record"], status=r.get("status")) for r in b12],
                      in_bm3_arguments=any(r["population"] == "BM3" for r in b12), full_error=[x.get("error") for x in b12_raw], fields_in_failed_record=[sorted(x) for x in b12_raw]))
json.dump(D, open(out_p, "w"), indent=1)
print(json.dumps({k: v for k, v in D.items() if k != "biomd12"}, indent=1))
print("BIOMD12:", json.dumps({k: v for k, v in D["biomd12"].items() if k != "full_error"}))
print("BIOMD12 error text (first record):"); print(D["biomd12"]["full_error"][0] if D["biomd12"]["full_error"] else None)
print("errors identical:", len(set(D["biomd12"]["full_error"])) == 1)
