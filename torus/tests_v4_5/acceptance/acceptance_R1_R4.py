#!/usr/bin/env python3
"""CA-1 v1.0, section 3: acceptance checks R1, R2 and R4 on the full v4.5 run, and the state of R3.

usage: acceptance_R1_R4.py V45_RESULTS.jsonl V45_GUARD.jsonl V45_SUMMARY.json V44_DERIVED.jsonl PROBE.jsonl OUT.json

Reads records only; runs no engine. Standard library only.
R1 compares every key of each v4.4-derived record with the v4.5 record of the same file. Differences are sorted into
  status      status or reason
  substantive every key outside the three groups below
  gate        numeric_check, trajectory_check, parse_check, gap  (numerical gate outputs)
  run time    seconds
  bookkeeping derived_from_v43_status (written by the v4.3 -> v4.4 derivation, not by an engine)
Nothing is tolerated numerically: values are compared with ==. Gate differences are counted and described, not hidden.
R3 needs the exact census v0.2, which does not exist yet. The comparison with the 11 December probe is printed as
exploratory evidence only: that probe builds N from the float sums, not from the attribute decimals."""
import json, sys
from collections import Counter

V45, GUARD, SUMMARY, V44, PROBE, OUT = sys.argv[1:7]
new = {}
for l in open(V45):
    r = json.loads(l); assert r["file"] not in new, r["file"]; new[r["file"]] = r
old = {}
for l in open(V44):
    r = json.loads(l); assert r["file"] not in old, r["file"]; old[r["file"]] = r
guard_lines = [json.loads(l) for l in open(GUARD)]
summary = json.load(open(SUMMARY))
probe = {json.loads(l)["file"]: json.loads(l) for l in open(PROBE)}

GATE = {"numeric_check", "trajectory_check", "parse_check", "gap"}
RUNTIME = {"seconds"}
BOOK = {"derived_from_v43_status"}
R = dict(inputs=dict(n_v45=len(new), n_v44=len(old), n_guard_lines=len(guard_lines)))
assert set(new) == set(old), "file sets differ"

# ---------------------------------------------------------------- R1
diffs = dict(substantive=[], gate=[], runtime=0, bookkeeping=[])


def walk(a, b, where, group):
    """a: v4.4 value, b: v4.5 value. Every key of a must be in b with an equal value."""
    if isinstance(a, dict):
        if not isinstance(b, dict):
            diffs[group].append((where, "type", repr(a)[:80], repr(b)[:80])); return
        for k, v in a.items():
            g = group
            if k in GATE: g = "gate"
            elif k in RUNTIME:
                if k not in b or v != b[k]: diffs["runtime"] += 1
                continue
            elif k in BOOK: g = "bookkeeping"
            if k not in b:
                diffs[g].append((where + [k], "missing in v4.5", repr(v)[:80], None)); continue
            walk(v, b[k], where + [k], g)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and any(isinstance(x, (dict, list)) for x in a):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, where + [i], group)
    elif a != b:
        diffs[group].append((where, "value", repr(a)[:120], repr(b)[:120]))


status_changed = []
for f in sorted(old):
    o, r = old[f], new[f]
    if o["status"] != r["status"] or o.get("reason") != r.get("reason"):
        status_changed.append(dict(file=f, v44=[o["status"], o.get("reason")], v45=[r["status"], r.get("reason")],
                                   v44_seconds=o.get("seconds"), v45_seconds=r.get("seconds"),
                                   timeout_phase=r.get("timeout_phase"), guard_status=r.get("guard_status")))
        continue
    walk(o, r, [f], "substantive")
gate_files = sorted({d[0][0] for d in diffs["gate"]})
gate_keys = Counter(".".join(str(x) for x in d[0][1:] if not isinstance(x, int)) for d in diffs["gate"])
R["R1"] = dict(
    status_v44=dict(Counter(o["status"] for o in old.values())),
    status_v45=dict(Counter(r["status"] for r in new.values())),
    status_or_reason_changed=status_changed,
    substantive_differences=len(diffs["substantive"]),
    substantive_files=sorted({d[0][0] for d in diffs["substantive"]}),
    substantive_first=[[".".join(map(str, d[0])), d[1], d[2], d[3]] for d in diffs["substantive"][:40]],
    gate_differences=len(diffs["gate"]), gate_files=len(gate_files), gate_file_list=gate_files,
    gate_keys=dict(gate_keys.most_common(40)),
    gate_first=[[".".join(map(str, d[0])), d[1], d[2], d[3]] for d in diffs["gate"][:25]],
    runtime_differences=diffs["runtime"],
    bookkeeping=[[".".join(map(str, d[0])), d[1], d[2], d[3]] for d in diffs["bookkeeping"]],
    keys_added_by_v45=dict(Counter(k for f in new for k in new[f] if k not in old[f]).most_common()),
)
R["R1"]["pass"] = (not status_changed) and not diffs["substantive"]

# ---------------------------------------------------------------- R2
ok = {f: r for f, r in new.items() if r["status"] == "ok"}
r2_checked, r2_viol, r2_missing = 0, [], []
PAIRS = [("rank_conc_and_flux", "rank_conc_and_flux_excl_blocked"),
         ("param_dim_after_all_conc_and_flux", "param_dim_after_all_conc_and_flux_excl_blocked"),
         ("synergy_pairs", "synergy_pairs_excl_blocked"),
         ("param_selection_conc_flux", "param_selection_conc_flux_excl_blocked")]
blocked_models, blocked_total, no_blocked_field = 0, 0, []
for f, r in sorted(ok.items()):
    if "blocked_reactions" not in r:
        no_blocked_field.append(f); continue
    if r["blocked_reactions"]:
        blocked_models += 1; blocked_total += len(r["blocked_reactions"]); continue
    r2_checked += 1; s = r["steady"]
    for a, b in PAIRS[:3]:
        if b not in s: r2_missing.append((f, b))
    bad = [(a, b) for a, b in PAIRS if s.get(a) != s.get(b)]
    if bad: r2_viol.append(dict(file=f, pairs=[[a, repr(s.get(a))[:80], repr(s.get(b))[:80]] for a, b in bad]))
R["R2"] = dict(analysed=len(ok), without_blocked_reaction=r2_checked, with_blocked_reaction=blocked_models,
               blocked_reactions_total=blocked_total, analysed_without_blocked_field=no_blocked_field,
               reduced_fields_missing=r2_missing, violations=r2_viol,
               selection_field_present_both=sum(1 for f, r in ok.items() if r.get("blocked_reactions") == []
                                                and "param_selection_conc_flux" in r["steady"]),
               **{"pass": not r2_viol and not r2_missing and not no_blocked_field})

# ---------------------------------------------------------------- R3 (state only)
pc, pb, pf, pmiss = 0, [], [], []
for f, r in sorted(ok.items()):
    p = probe.get(f)
    if not p or p.get("status") != "ok":
        pmiss.append(f); continue
    pc += 1
    if sorted(p["blocked"]) != sorted(r.get("blocked_reactions", ["?"])): pb.append(f)
    if p["res"]["T"]["conc_flux_nonblocked"][1] != r["steady"].get("param_dim_after_all_conc_and_flux_excl_blocked"):
        pf.append(f)
R["R3"] = dict(status="NOT EVALUATED: the exact census v0.2 (attribute decimals summed exactly, FLINT) does not exist yet",
               exploratory_probe_11dec=dict(compared=pc, analysed_without_probe_record=pmiss, blocked_sets_differ=pb,
                                            reduced_floor_differs=pf,
                                            caveat="the probe builds N from float sums (limit_denominator), so it is not the R3 comparison"))

# ---------------------------------------------------------------- R4
no_status = [f for f, r in new.items() if "guard_status" not in r]
gs = Counter(r.get("guard_status") for r in new.values())
entries_records = [f for f, r in new.items() if r.get("exact_zero_float_nonzero") or r.get("float_zero_exact_nonzero")]
entries_guardfile = [g.get("file") for g in guard_lines
                     if (g.get("guard") or g).get("exact_zero_float_nonzero") or (g.get("guard") or g).get("float_zero_exact_nonzero")]
ok_not_completed = [f for f, r in ok.items() if r.get("guard_status") != "completed"]
ok_lists_absent = [f for f, r in ok.items() if r.get("exact_zero_float_nonzero") != [] or r.get("float_zero_exact_nonzero") != []]
ok_unsupported = [f for f, r in ok.items() if r.get("exact_stoichiometry_unsupported")]
incomplete = [dict(file=f, status=r["status"], reason=r.get("reason"), uncomparable=r.get("guard_uncomparable"),
                   pairs_compared=r.get("guard_pairs"))
              for f, r in sorted(new.items()) if r.get("guard_status") == "incomplete"]
notc = [dict(file=f, status=r["status"], reason=r.get("reason"), guard_reason=r.get("guard_reason"),
             guard_phase=r.get("guard_phase")) for f, r in sorted(new.items()) if r.get("guard_status") == "not_completed"]
ALLOWED = {"BIOMD0000000429.xml", "BIOMD0000000499.xml"}
old_to = sorted(f for f, o in old.items() if o["status"] == "timeout")
new_to = sorted(f for f, r in new.items() if r["status"] == "timeout")
to_tab = [dict(file=f, legacy=f in old_to, guard_status=new[f].get("guard_status"), phase=new[f].get("timeout_phase"),
               reason=new[f].get("reason"), v44_status=old[f]["status"], v44_seconds=old[f].get("seconds")) for f in new_to]
unordered = [f for f, r in new.items() if r.get("guard_status") in ("completed", "incomplete")
             and (r.get("guard_times_ns") or {}).get("ordered") is not True]
guard_files = Counter(g.get("file") for g in guard_lines)
stored_missing = [f for f, r in new.items() if r.get("guard_status") in ("completed", "incomplete") and guard_files.get(f, 0) != 1]
stored_extra = [f for f in guard_files if new.get(f, {}).get("guard_status") not in ("completed", "incomplete")]
pairs_total = sum((r.get("guard_pairs") or 0) for r in new.values() if isinstance(r.get("guard_pairs"), int))
a_ok = not entries_records and not entries_guardfile
b_ok = not ok_not_completed and not ok_lists_absent and not ok_unsupported
c_ok = all(x["status"] == "skipped" for x in incomplete)
d_ok = ({x["file"] for x in notc} <= ALLOWED and all(x["status"] == "crash" for x in notc)
        and all(t["guard_status"] == "completed" for t in to_tab if t["legacy"]))
R["R4"] = dict(records=len(new), records_without_guard_status=no_status, guard_status=dict(gs),
               a_entries_in_records=entries_records, a_entries_in_guard_file=entries_guardfile, a_pass=a_ok,
               b_analysed_not_completed=ok_not_completed, b_analysed_lists_not_empty_lists=ok_lists_absent,
               b_analysed_unsupported=ok_unsupported, b_pass=b_ok,
               c_incomplete=incomplete, c_pass=c_ok,
               d_not_completed=notc, d_timeouts=to_tab, d_legacy_timeouts_v44=old_to, d_pass=d_ok,
               new_timeouts_not_in_v44=[t for t in to_tab if not t["legacy"]],
               clock_not_ordered=unordered, guard_file_lines=len(guard_lines), stored_result_missing=stored_missing,
               stored_result_without_status=stored_extra, guard_pairs_total=pairs_total,
               summary_test_hook=summary.get("test_hook", "ABSENT"), summary_engine_version=summary.get("engine_version"),
               summary_code_sha256=summary.get("code_sha256"),
               record_test_hooks=sorted({str(r.get("test_hook")) for r in new.values()}))
R["R4"]["pass"] = bool(not no_status and a_ok and b_ok and c_ok and d_ok)

json.dump(R, open(OUT, "w"), indent=1)
show = json.loads(json.dumps(R))
show["R1"]["gate_file_list"] = "(%d files, in the output file)" % len(gate_files)
print(json.dumps(show, indent=1)[:14000])
