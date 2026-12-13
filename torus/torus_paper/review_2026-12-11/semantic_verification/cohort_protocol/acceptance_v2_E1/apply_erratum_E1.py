#!/usr/bin/env python3
"""TORUS cohort audit: erratum E1 to acceptance expectations v2 (owner ruling of 2026-12-12).

Reads the frozen file ACCEPTANCE_EXPECTATIONS_v2.json (never written), writes the corrected set
ACCEPTANCE_EXPECTATIONS_v2_E1.json and the difference record EXPECTATION_DIFF_E1.json, and stops with an error
unless the difference is exactly the authorised one.

Authorised change, and nothing else:
    O-abs.cap   FIA6_nonrational                 null -> 1
    O-abs.cap   NC08_witness_closure             null -> 0
    O-abs.cap   NC11_mixed_rational_nonrational  null -> 1
at both SBML levels and under both contracts.

The file stores each case once for both SBML levels, and stores contract b of these three cases as the text
"same as a". Three stored values therefore carry the twelve expectation entries (3 cases x 2 levels x 2 contracts).
Both counts are checked below: 3 stored values, 12 expanded entries.

No wrapper code is imported. No model is read. usage: apply_erratum_E1.py FROZEN_V2_JSON OUTDIR
"""
import hashlib, json, os, sys

FROZEN_SHA = "98400b3d8df8ac1ab0c5988290afe2f3940f848de6c193d65e4bd90ecc54390f"   # as in COHORT_FREEZE_v1.0.txt
AUTHORISED = {"FIA6_nonrational": 1, "NC08_witness_closure": 0, "NC11_mixed_rational_nonrational": 1}
REGIME, FIELD = "O-abs", "cap"

src, outdir = sys.argv[1], sys.argv[2]
raw = open(src, "rb").read()
assert hashlib.sha256(raw).hexdigest() == FROZEN_SHA, "the input is not the frozen expectations v2 file"
doc = json.loads(raw)
dump = lambda d: json.dumps(d, indent=1, sort_keys=True).encode()        # the writer's own serialisation (v1 and v2 scripts)
assert dump(doc) == raw, "re-serialising the frozen file does not reproduce its bytes"

new = json.loads(raw)
for case, value in AUTHORISED.items():
    blk = new["cases"][case]["contracts"]
    assert blk["b"] == "same as a", case
    reg = blk["a"]["regimes"][REGIME]
    assert reg[FIELD] is None, (case, reg[FIELD])
    # the conditions under which amendment A1, section 3.4, gives c_O = c: the restricted upper algebra is zero, so the
    # (non-zero) witness is not in it, and the global cap c is the corrected value
    assert reg["dim_U"] == 0 and blk["a"]["witness"] is not None and blk["a"]["cap"] == value, case
    reg[FIELD] = value
out = dump(new)


def flat(o, pre=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{pre}/{k}")
    elif isinstance(o, list):
        if not o:
            yield pre, "[]"
        for i, v in enumerate(o):
            yield from flat(v, f"{pre}/{i}")
    else:
        yield pre, o


def expanded(d):
    """Every expectation entry as the acceptance driver reads it: one per case, level, contract and leaf."""
    E = {}
    for name, case in d["cases"].items():
        for level in d["levels"]:
            for key in ("a", "b"):
                want = case["contracts"][key]
                if isinstance(want, str):
                    want = case["contracts"]["a"]
                for path, v in flat(want):
                    E[(name, level, key, path)] = v
                for k in case:
                    if k != "contracts":
                        for path, v in flat(case[k], f"/(case){'/' + k}"):
                            E[(name, level, key, path)] = v
    for k in d:
        if k != "cases":
            for path, v in flat(d[k], f"/(file)/{k}"):
                E[("(file)", "-", "-", path)] = v
    return E


A, B = dict(flat(doc)), dict(flat(new))
assert A.keys() == B.keys()
stored = [dict(path=p, frozen=A[p], corrected=B[p]) for p in A if A[p] != B[p] or type(A[p]) is not type(B[p])]
EA, EB = expanded(doc), expanded(new)
assert EA.keys() == EB.keys()
entries = [dict(case=k[0], level=k[1], contract=k[2], field=f"{REGIME}.{FIELD}", path=k[3], frozen=EA[k], corrected=EB[k])
           for k in EA if EA[k] != EB[k] or type(EA[k]) is not type(EB[k])]
la, lb = raw.decode().split("\n"), out.decode().split("\n")
assert len(la) == len(lb)
lines = [dict(line=i + 1, frozen=x.strip(), corrected=y.strip()) for i, (x, y) in enumerate(zip(la, lb)) if x != y]

want_entries = {(c, lv, k): v for c, v in AUTHORISED.items() for lv in doc["levels"] for k in ("a", "b")}
got_entries = {(e["case"], e["level"], e["contract"]): e["corrected"] for e in entries}
checks = dict(
    stored_values_changed=len(stored), stored_values_expected=3,
    expanded_entries_changed=len(entries), expanded_entries_expected=12,
    text_lines_changed=len(lines), text_lines_expected=3,
    every_change_is_O_abs_cap=all(e["path"] == f"/regimes/{REGIME}/{FIELD}" for e in entries)
                              and all(s["path"].endswith(f"/contracts/a/regimes/{REGIME}/{FIELD}") for s in stored),
    every_frozen_value_is_null=all(e["frozen"] is None for e in entries),
    changes_equal_the_authorised_table=got_entries == want_entries,
    expanded_entries_total=len(EA), stored_values_total=len(A),
    file_metadata_unchanged=all(doc[k] == new[k] for k in doc if k != "cases"),
    all_other_cases_identical=all(doc["cases"][c] == new["cases"][c] for c in doc["cases"] if c not in AUTHORISED))
ok = (checks["stored_values_changed"] == 3 and checks["expanded_entries_changed"] == 12 and checks["text_lines_changed"] == 3
      and checks["every_change_is_O_abs_cap"] and checks["every_frozen_value_is_null"] and checks["changes_equal_the_authorised_table"]
      and checks["file_metadata_unchanged"] and checks["all_other_cases_identical"])
checks["exactly_the_authorised_difference"] = ok
if not ok:
    sys.exit(f"NOT the authorised difference, nothing written: {checks}")

os.makedirs(outdir, exist_ok=True)
open(os.path.join(outdir, "ACCEPTANCE_EXPECTATIONS_v2_E1.json"), "wb").write(out)
rec = dict(erratum="E1 to acceptance expectations v2", date="2026-12-12",
           frozen=dict(file="acceptance_v2/ACCEPTANCE_EXPECTATIONS_v2.json", sha256=FROZEN_SHA),
           corrected=dict(file="acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json", sha256=hashlib.sha256(out).hexdigest()),
           authorised={k: f"null -> {v}" for k, v in AUTHORISED.items()}, checks=checks,
           expanded_entries=sorted(entries, key=lambda e: (e["case"], e["level"], e["contract"])), stored_values=stored, text_lines=lines)
json.dump(rec, open(os.path.join(outdir, "EXPECTATION_DIFF_E1.json"), "w"), indent=1)
print(json.dumps(checks, indent=1))
for e in rec["expanded_entries"]:
    print(f"  {e['case']:34s} {e['level']} contract {e['contract']}  {e['field']}: {e['frozen']} -> {e['corrected']}")
print("corrected sha256:", rec["corrected"]["sha256"])
