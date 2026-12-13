#!/usr/bin/env python3
"""cohort_inventory.py v0.3 (DRAFT, not frozen) — inventory of historical TORUS records for the cohort semantic audit.

It reads files and hashes them. It loads no model into any engine, compares no equation, runs no reference
simulator and calls no identifiability function. Standard library only. Output is deterministic (no timestamps).

Usage:  python3 cohort_inventory_v0_3.py <repo_root> <out_dir>

Writes into <out_dir>:
  COHORT_SOURCE_INVENTORY_v0.2.tsv   one row per source file (1,058 SBML, every .jl, the records, the engines)
  COHORT_POPULATIONS_v0.2.json       population counts and the provenance checks listed in the protocol, Section 2
  SYMBOL_MAPS_DRYRUN_v0.2.json       declared symbol maps from the naming rule alone (protocol, Section 4); a dry run

Changes against v0.2 of this script (protocol revision directive v0.2, 12 December 2026):
  - an identifier followed by a bracket whose content is not exactly `t` is a function identifier, not a model symbol;
  - raw count of SBML initialAssignment elements per file (element presence only; nothing is classified or evaluated);
  - the record of where the v4.4 guard fires, and the fields behind the item-3 equality statement;
  - comparator counts stated as source instances and as distinct files.
"""
import collections, hashlib, json, os, re, sys
import xml.etree.ElementTree as ET

R, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rp(*a):
    return os.path.join(R, *a)


# ------------------------------------------------------------------ A. census runs and the SBML snapshot
RUNS = {"v4.3": "lie/runs/ebi_user_full_v43/torus_results.jsonl",
        "v4.4-derived": "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl",
        "v4.5": "lie/runs/ebi_user_full_v45/torus_results.jsonl"}
runs, pop = {}, {"runs": {}}
for tag, p in RUNS.items():
    recs = [json.loads(l) for l in open(rp(p)) if l.strip()]
    runs[tag] = {r["file"]: r for r in recs}
    st = collections.Counter(r.get("status") for r in recs)
    reasons = collections.Counter(r.get("reason") for r in recs if r.get("status") != "ok")
    pop["runs"][tag] = dict(path=p, sha256=sha(rp(p)), records=len(recs), status=dict(sorted(st.items())),
                            reasons=dict(sorted(reasons.items(), key=lambda kv: (-kv[1], str(kv[0])))))
ok = {t: {f for f, r in runs[t].items() if r.get("status") == "ok"} for t in runs}
CACHE = "biomodels_cache_ebi_full"
xml = sorted(f for f in os.listdir(rp(CACHE)) if f.endswith(".xml"))
sbml_sha = {f: sha(rp(CACHE, f)) for f in xml}
prov = json.load(open(rp(CACHE, "provenance.json")))


def count_ia(path):
    """Number of initialAssignment elements in the file. Presence only: no expression is read."""
    n = 0
    for _, el in ET.iterparse(path, events=("start",)):
        if el.tag.rsplit("}", 1)[-1] == "initialAssignment":
            n += 1
    return n


ia = {f: count_ia(rp(CACHE, f)) for f in xml}


def tarball_check(p="torus/biomodels_cache_ebi_full.tar.xz"):
    """The packaged copy of the snapshot against the working copy, member by member."""
    import tarfile
    if not os.path.isfile(rp(p)):
        return dict(path=p, present=False)
    seen, differ = set(), []
    with tarfile.open(rp(p), "r:xz") as tf:
        for m in tf:
            name = os.path.basename(m.name)
            if m.isfile() and name.endswith(".xml"):
                seen.add(name)
                if hashlib.sha256(tf.extractfile(m).read()).hexdigest() != sbml_sha.get(name):
                    differ.append(name)
    return dict(path=p, present=True, sha256=sha(rp(p)), xml_members=len(seen), members_differing_from_working_copy=sorted(differ),
                working_files_not_in_tarball=sorted(set(xml) - seen))
pop["sbml"] = dict(
    files=len(xml),
    digest_of_sha256sum_lines_by_name=hashlib.sha256("".join(f"{sbml_sha[f]}  {f}\n" for f in xml).encode()).hexdigest(),
    same_file_set_in_all_runs=all(set(runs[t]) == set(xml) for t in runs),
    file_hash_differs_from_run_record={t: sorted(f for f in xml if runs[t][f].get("sha256") != sbml_sha[f]) for t in runs},
    provenance_json_entries=len(prov),
    files_without_provenance_json_entry=sorted(f for f in xml if f[:-4] not in prov),
    files_without_provenance_json_entry_in_census_of_record=sum(1 for f in xml if f[:-4] not in prov and f in ok["v4.4-derived"]),
    file_hash_differs_from_provenance_json_entry=sorted(f for f in xml if f[:-4] in prov and prov[f[:-4]].get("sha256") != sbml_sha[f]),
    packaged_tarball=tarball_check(),
    bytes_total=sum(os.path.getsize(rp(CACHE, f)) for f in xml),
    bytes_census_of_record=sum(os.path.getsize(rp(CACHE, f)) for f in ok["v4.4-derived"]))
pop["populations"] = dict(
    snapshot=len(xml), analysed_v43=len(ok["v4.3"]), census_of_record_v44_derived=len(ok["v4.4-derived"]),
    analysed_v45=len(ok["v4.5"]),
    v43_minus_v44=sorted(ok["v4.3"] - ok["v4.4-derived"]), v44_minus_v43=sorted(ok["v4.4-derived"] - ok["v4.3"]),
    v44_minus_v45=sorted(ok["v4.4-derived"] - ok["v4.5"]), v45_minus_v44=sorted(ok["v4.5"] - ok["v4.4-derived"]),
    not_analysed_v44={k: v for k, v in sorted(collections.Counter(
        runs["v4.4-derived"][f].get("status") for f in xml if f not in ok["v4.4-derived"]).items())})
cr = [runs["v4.4-derived"][f] for f in sorted(ok["v4.4-derived"])]
pos = {f for f in ok["v4.4-derived"] if runs["v4.4-derived"][f]["dynamic"]["param_acting_dim"] > 0}
with_ia = {f for f in xml if ia[f] > 0}


def ia_row(S):
    S = set(S)
    return dict(files=len(S), files_with_initial_assignment=len(S & with_ia), elements=sum(ia[f] for f in S))


pop["initial_assignment_elements_raw"] = dict(
    note="element presence in the XML; not a classification and not the in-scope population of any contract",
    snapshot=ia_row(xml), census_of_record=ia_row(ok["v4.4-derived"]), analysed_v45=ia_row(ok["v4.5"]),
    census_param_acting_dim_positive=ia_row(pos),
    census_with_ia_and_param_acting_dim_positive=len(with_ia & pos),
    census_with_ia_and_param_acting_dim_zero=len((with_ia & ok["v4.4-derived"]) - pos))
SCAN = "torus_paper/review_2026-11-30/v44_guard_scan.jsonl"
scan = [json.loads(l) for l in open(rp(SCAN)) if l.strip()]
pop["v44_guard_scan"] = dict(
    path=SCAN, sha256=sha(rp(SCAN)), records=len(scan),
    guard_fires=[dict(file=r["file"], v43_status=r["v43_status"], v43_reason=r.get("v43_reason")) for r in scan if r["guard_fires"]],
    census_models_scanned=sum(r["file"] in ok["v4.4-derived"] for r in scan),
    census_models_where_guard_fires=sum(bool(r["guard_fires"]) for r in scan if r["file"] in ok["v4.4-derived"]),
    census_models_passing_v44_load_and_fix_exponents=sum(r.get("v44_load_fix") == "passes" for r in scan if r["file"] in ok["v4.4-derived"]),
    census_records_identical_v43_and_v44_derived=all(runs["v4.3"][f] == runs["v4.4-derived"][f] for f in ok["v4.4-derived"]))
pop["census_of_record_saved_fields"] = dict(
    top_level=sorted(cr[0].keys()), dynamic=sorted(cr[0]["dynamic"].keys()),
    holds_algebra_basis=any("basis" in k.lower() or k in ("G", "K") for k in cr[0]["dynamic"]),
    dim_g_positive=sum(r["dynamic"]["dim_g"] > 0 for r in cr),
    param_acting_dim_positive=sum(r["dynamic"]["param_acting_dim"] > 0 for r in cr),
    sum_dim_g=sum(r["dynamic"]["dim_g"] for r in cr),
    sum_param_acting_dim=sum(r["dynamic"]["param_acting_dim"] for r in cr),
    seconds_sum=round(sum((r.get("seconds") or 0) for r in cr), 1),
    seconds_max=max((r.get("seconds") or 0) for r in cr),
    sbml_levels=dict(sorted(collections.Counter(str(r["sbml_level"]) for r in cr).items())))
# lattice fingerprints saved by the ODE-level comparison (item 3)
ODE = "torus_paper/review_2026-12-01/ode_scaling_results.jsonl"
ode = {r["file"]: r for r in (json.loads(l) for l in open(rp(ODE)) if l.strip())}
fp = [f for f in ok["v4.4-derived"] if isinstance(ode.get(f, {}).get("dynamic"), dict) and ode[f]["dynamic"].get("hnf_sha256")]
pop["item3_lattice_fingerprints"] = dict(
    path=ODE, sha256=sha(rp(ODE)), records=len(ode),
    census_models_with_hnf_sha256=len(fp),
    of_which_gT_equals_gODE=sum(bool(ode[f]["dynamic"].get("equal")) for f in fp),
    not_equal=sorted(f for f in fp if not ode[f]["dynamic"].get("equal")),
    inclusion_true_in_all_with_fingerprint=all(bool(ode[f]["dynamic"].get("inclusion")) for f in fp),
    equal_models_with_item3_dim_T_equal_to_census_dim_g=sum(
        ode[f]["dynamic"]["dim_T"] == runs["v4.4-derived"][f]["dynamic"]["dim_g"] for f in fp if ode[f]["dynamic"].get("equal")),
    equal_models_with_item3_pdim_T_equal_to_census_param_acting_dim=sum(
        ode[f]["dynamic"]["pdim_T"] == runs["v4.4-derived"][f]["dynamic"]["param_acting_dim"] for f in fp if ode[f]["dynamic"].get("equal")),
    equal_models_with_dimension_zero=sum(ode[f]["dynamic"]["dim_T"] == 0 for f in fp if ode[f]["dynamic"].get("equal")),
    equal_models_with_initial_assignment=sum(1 for f in fp if ode[f]["dynamic"].get("equal") and ia[f] > 0),
    census_models_with_initial_assignment_nonrational=sum(1 for f in ok["v4.4-derived"] if ia[f] > 0 and ode[f].get("status") == "nonrational"),
    status=dict(sorted(collections.Counter(str(ode[f].get("status")) for f in ok["v4.4-derived"] if f in ode).items())),
    census_models_without_record=len([f for f in ok["v4.4-derived"] if f not in ode]))

# ------------------------------------------------------------------ B. Julia sources
def jl_names(d):
    return sorted(f for f in os.listdir(rp(d)) if f.endswith(".jl"))


def block(text):
    i = text.index("ode = @ODEmodel(")
    j = text.index("\n)\n", i)
    return text[i + len("ode = @ODEmodel("):j]


bm3 = jl_names("bm3_sijl")
bm3_sha = {f: sha(rp("bm3_sijl", f)) for f in bm3}
bm3_manifest = [l for l in open(rp("bm3_sijl/manifest.txt")).read().split() if l]
bm2_all = jl_names("bm2b_sijl")
bm2 = [f for f in bm2_all if f.startswith("BIOMD")]
bm2_sha = {f: sha(rp("bm2b_sijl", f)) for f in bm2_all}
bm2_manifest = [l for l in open(rp("bm2b_sijl/manifest.txt")).read().split() if l]
loc = jl_names("bm2b_sijl/local863")
copies = {}
for a, b in (("bm3_sijl", "torus/bm3_sijl"), ("bm2b_sijl", "torus/bm2b_sijl"), ("bm2b_sijl", "lie/bm2/bm2b_sijl"),
             ("bm2b_sijl/local863", "local863"), ("bm2b_sijl/local863", "torus/bm2b_sijl/local863")):
    na, nb = jl_names(a), jl_names(b)
    copies[f"{a} == {b}"] = (na == nb) and all(sha(rp(a, f)) == sha(rp(b, f)) for f in na)
models3 = sorted({f.split("_S_")[0] for f in bm3})
models2 = sorted({f.split("_S_")[0] for f in bm2})
shared = [f for f in bm2 if f in bm3_sha]
pop["julia"] = dict(
    bm3=dict(files=len(bm3), models=len(models3), scenarios=dict(sorted(collections.Counter(f[:-3].split("_S_")[1] for f in bm3).items())),
             manifest_equals_file_set=sorted(bm3_manifest) == bm3,
             digest_computed=hashlib.sha256("".join(f"{bm3_sha[f]}  {f}\n" for f in bm3).encode()).hexdigest(),
             digest_frozen_BM3_FREEZE_B="be072758e9d91f0a80abf242942c8e1007c7dccca2c22b44ec923453fe513687",
             models_all_in_census_of_record=all(m + ".xml" in ok["v4.4-derived"] for m in models3),
             models_all_in_v45=all(m + ".xml" in ok["v4.5"] for m in models3)),
    bm2b=dict(jl_files_in_folder=len(bm2_all), model_files=len(bm2), models=len(models2),
              runner_script=[f for f in bm2_all if not f.startswith("BIOMD")],
              local863_files=loc, manifest_equals_model_file_set=sorted(bm2_manifest) == bm2,
              digest_concatenated_computed=hashlib.sha256(b"".join(open(rp("bm2b_sijl", f), "rb").read() for f in bm2_all)).hexdigest(),
              digest_frozen_BM2B_FREEZE_amend1="8e8dd237e4547194b585477d4bf5a6031e0657104c111c1ecd73016de81a3202",
              models_not_in_census_of_record=[m for m in models2 if m + ".xml" not in ok["v4.4-derived"]],
              models_also_in_bm3=sum(m in models3 for m in models2),
              files_with_same_name_in_bm3=len(shared),
              of_which_byte_identical=sum(bm2_sha[f] == bm3_sha[f] for f in shared),
              local863_model_block_identical_to_frozen={
                  f: block(open(rp("bm2b_sijl/local863", f)).read()) == block(open(rp("bm2b_sijl", f.replace("_local", ""))).read())
                  for f in loc}),
    copies_byte_identical=copies,
    source_instances=len(bm3) + len(bm2),
    distinct_model_files_to_extract=len(bm3) + len([f for f in bm2 if f not in bm3_sha or bm2_sha[f] != bm3_sha[f]]))
for d in pop["julia"].values():
    if isinstance(d, dict) and "digest_computed" in d:
        d["digest_matches"] = d["digest_computed"] == d["digest_frozen_BM3_FREEZE_B"]
pop["julia"]["bm2b"]["digest_matches"] = (pop["julia"]["bm2b"]["digest_concatenated_computed"]
                                          == pop["julia"]["bm2b"]["digest_frozen_BM2B_FREEZE_amend1"])

# ------------------------------------------------------------------ C. records and engines
RECORDS = [
    ("engine v4.3 (computed the 626 records; generated BM2-B)", "lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
    ("engine v4.4 (eligibility of the census of record; generated BM3)", "biomodels_torus.py", "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"),
    ("engine v4.5 (diagnostic; failed R1)", "biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52"),
    ("exact census v0.1", "torus_paper/review_2026-11-30/exact_census.py", "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470"),
    ("ODE-level comparison (item 3)", "torus_paper/review_2026-12-01/ode_scaling.py", "94003284d48bbd424ceca37b6375b02c5513293498e8c23413814d179b88709d"),
    ("item 3 results", ODE, "32af2c28136c3b4a37ab7557c058cdd8c88c80466a6c42a7f3accceb8406b604"),
    ("BM3 generator", "lie/bm3/bm3.py", "76129efb668292ba1acc49154c28cce178fcbdd18343b977d8fe2ca133ee7c46"),
    ("BM3 Part A results", "lie/bm3/bm3_A.jsonl", "14f01c865b7e262124223f54f6e81af5fee02ead714671ce897c22226b43ddea"),
    ("BM3 manifest", "bm3_sijl/manifest.txt", "7a3ded0e749c51728319b91d7a9d24935515f1f2d1d105f7e8a644275214e342"),
    ("BM3 predictions (export record)", "bm3_sijl/predictions.json", "b1c705bc78ffca5cf9960412c12b0f8a723958f68fec5f33e2455d397e6beb82"),
    ("BM3 SI.jl results", "bm3_sijl/sijl_results.tsv", None),
    ("BM2-B generator", "lie/bm2/bm2b_sijl.py", "611330e0ed9b2a611c4dc9bdb9baaca889b7f8300c303326669efc46fc9d0cee"),
    ("BM2-B translation", "lie/bm2/bm2b_strikepy.py", "4d29ffd464be878c554ce858ab028b1f080e2cdf5ca23302031a66be0f50e8d1"),
    ("BM2-B manifest", "bm2b_sijl/manifest.txt", "c47c7d531b46bbd12b0f9be318358530cd8ba1670306b7145e25fd8df8ed041c"),
    ("BM2-B predictions (export record)", "bm2b_sijl/predictions.json", "171247be2cba8be8d30394f5cc2fe35bff85a089c0b9493d69ddf432ce25c3e6"),
    ("BM2-B SI.jl results", "bm2b_sijl/sijl_results.tsv", None),
    ("BM2-B StrikePy results (model inputs not in the repository)", "lie/bm2/bm2b_strikepy_runs/bm2b_results.jsonl", None),
    ("BM2-B Julia package log (run 1)", "lie/bm2/sijl_user_run1/sijl_version.txt", None),
    ("census v4.4-derived results", RUNS["v4.4-derived"], "7a3cfdfc9ad429751a0eac4af4ab6edba2fb45d67eff5733f962a9be6745cb29"),
]
pop["records"] = []
for role, p, frozen in RECORDS:
    h = sha(rp(p)) if os.path.isfile(rp(p)) else None
    pop["records"].append(dict(role=role, path=p, sha256=h, frozen_sha256=frozen,
                               matches_frozen=(None if frozen is None else h == frozen)))

# ------------------------------------------------------------------ D. declared symbol maps, from names alone
def tagname(t):
    return t.rsplit("}", 1)[-1]


def sbml_ids(path):
    model = [e for e in ET.parse(path).getroot() if tagname(e.tag) == "model"][0]
    ids = dict(species={}, params=set(), comps=set(), locals={})
    for lst in model:
        n = tagname(lst.tag)
        if n == "listOfSpecies":
            for s in lst:
                ids["species"][s.get("id")] = dict(boundary=s.get("boundaryCondition", "false") == "true",
                                                   constant=s.get("constant", "false") == "true")
        elif n == "listOfParameters":
            ids["params"] |= {p.get("id") for p in lst}
        elif n == "listOfCompartments":
            ids["comps"] |= {c.get("id") for c in lst}
        elif n == "listOfReactions":
            for r in lst:
                for kl in r:
                    if tagname(kl.tag) == "kineticLaw":
                        for l2 in kl:
                            if tagname(l2.tag) in ("listOfParameters", "listOfLocalParameters"):
                                ids["locals"].setdefault(r.get("id"), set()).update(lp.get("id") for lp in l2)
    return ids


def candidates(name, ids):
    """Every SBML object the naming rule allows for a Julia symbol. The rule never looks at an equation."""
    pre, rest = name[:2], name[2:]
    if pre == "x_":
        return [["state", rest]] if rest in ids["species"] else []
    if pre == "c_":
        return [["observation gain of species", rest]] if rest in ids["species"] else []
    if pre == "p_":
        c = []
        if rest in ids["params"]:
            c.append(["global parameter", rest])
        if rest in ids["species"]:
            a = ids["species"][rest]
            c.append(["species value used as a parameter (%s)" % ("boundaryCondition" if a["boundary"] else "constant" if a["constant"] else "neither attribute set"), rest])
        if rest in ids["comps"]:
            c.append(["compartment", rest])
        for rid in sorted(ids["locals"]):
            if rest.startswith(rid + "__") and rest[len(rid) + 2:] in ids["locals"][rid]:
                c.append(["local parameter", rid + "|" + rest[len(rid) + 2:]])
        return c
    return None


IDENT = re.compile(r"(?<![0-9.A-Za-z_])[A-Za-z_][A-Za-z_0-9]*")
CALL = re.compile(r"(?<![0-9.A-Za-z_])([A-Za-z_][A-Za-z_0-9]*)('?)\(\s*([^()]*)")


def lex(text):
    """Model symbols and function identifiers of an @ODEmodel block. `name(t)` and `name'(t)` are model variables;
    `name(` followed by anything else is a function call, and its name is a function identifier, not a symbol."""
    funcs = set()
    for m in CALL.finditer(text):
        if m.group(3).strip() != "t" or not text[m.end():m.end() + 1] == ")":
            funcs.add(m.group(1))
    toks = set(IDENT.findall(text)) - {"t"} - funcs
    return toks, sorted(funcs)
maps = dict(rule="protocol Section 4", files={}, totals={})
for label, d, preds_path, files in (("BM3", "bm3_sijl", "bm3_sijl/predictions.json", bm3),
                                    ("BM2-B", "bm2b_sijl", "bm2b_sijl/predictions.json", bm2)):
    preds = json.load(open(rp(preds_path)))
    tot = collections.Counter()
    for f in files:
        mid, sc = f[:-3].split("_S_")
        ids = sbml_ids(rp(CACHE, mid + ".xml"))
        rec = preds[f"{mid}|S_{sc}"]
        declared = list(rec["all_states"]) + list(rec["all_params"])
        toks, funcs = lex(block(open(rp(d, f)).read()))
        outs = sorted(t for t in toks if re.fullmatch(r"y[0-9]+", t))
        toks -= set(outs)
        entry = dict(sha256=(bm3_sha if label == "BM3" else bm2_sha)[f], sbml=mid + ".xml", sbml_sha256=sbml_sha[mid + ".xml"],
                     outputs=len(outs), function_identifiers=funcs, bound={}, missing=[], ambiguous={}, unrecognised=[], many_to_one={},
                     in_source_not_in_export_record=sorted(toks - set(declared)),
                     in_export_record_not_in_source=sorted(set(declared) - toks),
                     duplicate_names_in_export_record=len(declared) != len(set(declared)))
        back = collections.defaultdict(list)
        for s in sorted(toks | set(declared)):
            c = candidates(s, ids)
            if c is None:
                entry["unrecognised"].append(s)
            elif not c:
                entry["missing"].append(s)
            elif len(c) > 1:
                entry["ambiguous"][s] = c
            else:
                entry["bound"][s] = c[0]
                back[tuple(c[0])].append(s)
                tot["bound: " + c[0][0]] += 1
        entry["many_to_one"] = {" | ".join(k): v for k, v in sorted(back.items()) if len(v) > 1}
        tot["files"] += 1
        tot["files with a function identifier"] += bool(funcs)
        for fn in funcs:
            tot["function identifier: " + fn] += 1
        tot["symbols"] += len(toks | set(declared))
        tot["bound"] += len(entry["bound"])
        for k in ("missing", "ambiguous", "unrecognised", "many_to_one", "in_source_not_in_export_record", "in_export_record_not_in_source"):
            tot[k] += len(entry[k])
            tot["files with " + k] += bool(entry[k])
        tot["files fully bound"] += not (entry["missing"] or entry["ambiguous"] or entry["unrecognised"] or entry["many_to_one"]
                                         or entry["in_source_not_in_export_record"] or entry["in_export_record_not_in_source"])
        maps["files"][f"{d}/{f}"] = entry
    maps["totals"][label] = dict(sorted(tot.items()))
pop["symbol_map_dry_run"] = maps["totals"]

# ------------------------------------------------------------------ E. write
with open(os.path.join(OUT, "COHORT_SOURCE_INVENTORY_v0.2.tsv"), "w") as fh:
    fh.write("population\tpath\tsha256\tbytes\tv4.3\tv4.4-derived\tv4.5\tinitialAssignment_elements\tnote\n")
    def st(t, f):
        r = runs[t][f]
        return r.get("status", "") + ("" if r.get("status") == "ok" else ": " + str(r.get("reason")))
    for f in xml:
        m = f[:-4]
        note = ";".join(x for x in ("BM3" if m in models3 else "", "BM2-B" if m in models2 else "") if x)
        fh.write(f"SBML snapshot\t{CACHE}/{f}\t{sbml_sha[f]}\t{os.path.getsize(rp(CACHE, f))}\t{st('v4.3', f)}\t{st('v4.4-derived', f)}\t{st('v4.5', f)}\t{ia[f]}\t{note}\n")
    for f in bm3:
        fh.write(f"BM3 Julia source (original, frozen)\tbm3_sijl/{f}\t{bm3_sha[f]}\t{os.path.getsize(rp('bm3_sijl', f))}\t\t\t\t\t\n")
    for f in bm2_all:
        role = "BM2-B Julia source (original, frozen)" if f.startswith("BIOMD") else "BM2-B runner script (not a model)"
        note = "byte-identical to bm3_sijl/" + f if (f in bm3_sha and bm3_sha[f] == bm2_sha[f]) else ""
        fh.write(f"{role}\tbm2b_sijl/{f}\t{bm2_sha[f]}\t{os.path.getsize(rp('bm2b_sijl', f))}\t\t\t\t\t{note}\n")
    for f in loc:
        p = rp("bm2b_sijl/local863", f)
        fh.write(f"BM2-B amendment 3 local-identifiability copy\tbm2b_sijl/local863/{f}\t{sha(p)}\t{os.path.getsize(p)}\t\t\t\t\tmodel block copied from the frozen file\n")
    for r in pop["records"]:
        size = os.path.getsize(rp(r["path"])) if r["sha256"] else ""
        fh.write(f"record\t{r['path']}\t{r['sha256']}\t{size}\t\t\t\t\t{r['role']}; frozen hash {'matches' if r['matches_frozen'] else 'none recorded' if r['matches_frozen'] is None else 'DIFFERS'}\n")
json.dump(pop, open(os.path.join(OUT, "COHORT_POPULATIONS_v0.2.json"), "w"), indent=1, sort_keys=True)
json.dump(maps, open(os.path.join(OUT, "SYMBOL_MAPS_DRYRUN_v0.2.json"), "w"), indent=0, sort_keys=True)
print(json.dumps({k: pop[k] for k in ("populations", "initial_assignment_elements_raw", "v44_guard_scan", "item3_lattice_fingerprints", "symbol_map_dry_run")}, indent=1, sort_keys=True))
print(json.dumps(pop["julia"], indent=1, sort_keys=True))
print("records:", [(r["path"], r["matches_frozen"]) for r in pop["records"]])
print("sbml:", json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in pop["sbml"].items()}, default=str)[:1500])
