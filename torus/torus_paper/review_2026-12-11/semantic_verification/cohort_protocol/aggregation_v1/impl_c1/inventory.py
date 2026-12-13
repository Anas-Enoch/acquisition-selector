"""inventory.py — builds the aggregation inventory (torus-aggregation-inventory/1) of the TORUS cohort from frozen files only
(specification v0.2, section 3.1). Every input is checked against its recorded SHA-256 before it is read. No SBML is parsed: the
initialAssignment counts, statuses and hashes are those of the frozen source inventory.

    build(paths) -> inventory dict;  counts(inventory) -> the counts the qualification compares with the frozen record"""
import hashlib, json

HASHES = {
    "tsv": "41b0638f4ebabfcc16edd2675f3a419b1fd0d3446a95605e4956af69b9915634",            # COHORT_SOURCE_INVENTORY_v0.2.tsv (freeze v1.0)
    "populations": "7d64f424b948b73e159226206f7a209726f52f5463376aaeab5762096009c506",    # COHORT_POPULATIONS_v0.2.json (freeze v1.0)
    "run_v4.3": "2069cf2e9ed43e40fa7efc74f09eee63ddf40265249a32481cc7be891c1973e7",
    "run_v4.5": "502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be",
    "item3": "32af2c28136c3b4a37ab7557c058cdd8c88c80466a6c42a7f3accceb8406b604",           # ode_scaling_results.jsonl
    "hist_bm3": "a2ec3ac8f5618500b3e5daeaabc51db76672f5b51e6d723e71b7eb8032226986",
    "hist_bm2b": "ef99603695a66c8338c971fdc9f90de3c48564180304954adaa1a519c9b98703",
}
ENGINES = {"v4.3": "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35", "v4.5": "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52"}
WRAPPER = "52dc5eceefa1a798f065392e756e90b08a5432c5daf62355cc0d9de8e9b2560b"
HARNESS = "2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267"
EXTRACT = "72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976"
ROLE = {"BM3 Julia source (original, frozen)": ("historical", "BM3"), "BM2-B Julia source (original, frozen)": ("historical", "BM2-B"),
        "BM2-B amendment 3 local-identifiability copy": ("local_copy", "BM2-B"), "BM2-B runner script (not a model)": ("runner", None)}


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _checked(paths, key):
    p = paths[key]
    h = _sha(p)
    if h != HASHES[key]:
        raise ValueError(f"input {key} ({p}) is not the frozen file: {h}")
    return p


def _history(path_tsv, key):
    err, res = None, False
    for l in open(path_tsv):
        c = l.rstrip("\n").split("\t")
        if len(c) >= 3 and c[1] == "__error__" and c[0] == key:
            err = c[2]
        elif len(c) >= 2 and f"{c[0]}_{c[1]}" == key:
            res = True
    if err is not None:
        return dict(status="error", first_line=err)
    return dict(status="result", first_line=None) if res else dict(status="absent", first_line=None)


def build(paths):
    tsv = _checked(paths, "tsv"); _checked(paths, "populations")
    saved = {}
    for e in ("v4.3", "v4.5"):
        saved[e] = {}
        for l in open(_checked(paths, f"run_{e}")):
            d = json.loads(l)
            if d.get("status") == "ok":
                saved[e][d["file"]] = (d.get("dynamic") or {}).get("param_acting_dim")
    eq = {}
    for l in open(_checked(paths, "item3")):
        d = json.loads(l)
        eq[d["file"]] = (d.get("dynamic") or {}).get("equal") is True
    hist = {"BM3": _checked(paths, "hist_bm3"), "BM2-B": _checked(paths, "hist_bm2b")}
    inv = dict(inventory_version="torus-aggregation-inventory/1", label="cohort inventory built from frozen files",
               engines={k: dict(sha256=h) for k, h in ENGINES.items()}, wrapper_manifest_sha256=WRAPPER, harness_manifest_sha256=HARNESS,
               extraction_script_sha256=EXTRACT, models={}, comparator={})
    for l in open(tsv):
        c = l.rstrip("\n").split("\t")
        if c[0] == "SBML snapshot":
            f = c[1].rsplit("/", 1)[-1]
            census = c[5] == "ok"                                       # census of record: eligibility of the v4.4-derived column
            inv["models"][f] = dict(sha256=c[2], snapshot=True, in_engine={"v4.3": census, "v4.5": c[6] == "ok"},
                                    status_source={"census": c[5], "v4.3": c[4], "v4.5": c[6]}, ia_elements=int(c[7]),
                                    saved_param_acting_dim={"v4.3": saved["v4.3"].get(f) if census else None,
                                                            "v4.5": saved["v4.5"].get(f) if c[6] == "ok" else None},
                                    e3_applicable=(census and eq.get(f, False)))
        elif c[0] in ROLE:
            role, fam = ROLE[c[0]]
            key = c[1].rsplit("/", 1)[-1][:-3]
            inv["comparator"][c[1]] = dict(sha256=c[2], role=role, family=fam, content_id=c[2],
                                           historical_record=(_history(hist[fam], key) if role == "historical" else dict(status="absent", first_line=None)))
    return inv


def counts(inv):
    M = inv["models"]; C = inv["comparator"]
    census = [f for f, m in M.items() if m["in_engine"]["v4.3"]]
    v45 = [f for f, m in M.items() if m["in_engine"]["v4.5"]]
    sv = {f: M[f]["saved_param_acting_dim"]["v4.3"] for f in census}
    H = {p: c for p, c in C.items() if c["role"] == "historical"}
    errs = lambda fam: {p: c["historical_record"]["first_line"] for p, c in sorted(H.items()) if c["family"] == fam and c["historical_record"]["status"] == "error"}
    return {"snapshot": sum(1 for m in M.values() if m["snapshot"]),
            "population v4.3 (census of record)": len(census),
            "population v4.5": len(v45),
            "census minus v4.5": sorted(set(census) - set(v45)),
            "census files with an initial assignment": sum(1 for f in census if M[f]["ia_elements"] > 0),
            "census initialAssignment elements": sum(M[f]["ia_elements"] for f in census),
            "census saved parameter-acting dimension above 0": sum(1 for f in census if (sv[f] or 0) > 0),
            "census sum of saved parameter-acting dimension": sum(sv[f] or 0 for f in census),
            "census with initial assignment and saved parameter-acting dimension above 0": sum(1 for f in census if M[f]["ia_elements"] > 0 and (sv[f] or 0) > 0),
            "E3 applicable (item-3 algebras equal)": sum(1 for f in census if M[f]["e3_applicable"]),
            "E3 applicable with initial assignment": sum(1 for f in census if M[f]["e3_applicable"] and M[f]["ia_elements"] > 0),
            "comparator historical instances": len(H),
            "comparator BM3": sum(1 for c in H.values() if c["family"] == "BM3"),
            "comparator BM2-B": sum(1 for c in H.values() if c["family"] == "BM2-B"),
            "comparator local copies": sum(1 for c in C.values() if c["role"] == "local_copy"),
            "comparator runner": sum(1 for c in C.values() if c["role"] == "runner"),
            "comparator distinct historical contents": len({c["content_id"] for c in H.values()}),
            "BM2-B historical errors": errs("BM2-B"),
            "BM3 historical errors": errs("BM3")}


def historical_error_accounting(paths):
    """C1 change 6 (D6 A): per family, the historical error rows, the instances with an error and the models with an error,
    read from the two frozen historical result files. counts() is unchanged."""
    out = {}
    for fam, key in (("BM2-B", "hist_bm2b"), ("BM3", "hist_bm3")):
        rows, inst = 0, set()
        for l in open(_checked(paths, key)):
            c = l.rstrip("\n").split("\t")
            if len(c) >= 3 and c[1] == "__error__":
                rows += 1; inst.add(c[0])
        out[fam] = dict(error_rows=rows, instances_with_error=len(inst), models_with_error=sorted({i.split("_S_")[0] for i in inst}))
    return out
