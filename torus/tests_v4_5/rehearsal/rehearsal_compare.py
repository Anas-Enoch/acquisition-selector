#!/usr/bin/env python3
"""Cloud rehearsal, part 2 (EXPLORATORY): engine v4.5 records on a sample against the v4.4-derived records of the Mac
and against the 11 December probe. Not the acceptance run.

usage: rehearsal_compare.py V45_RESULTS.jsonl V44_RECORDS.jsonl CENSUS_PROBE.jsonl OUT.json
Platform-dependent gate outputs (numeric_check, trajectory_check, parse_check, gap) and run time are not compared."""
import json, sys
new = {json.loads(l)["file"]: json.loads(l) for l in open(sys.argv[1])}
old = {json.loads(l)["file"]: json.loads(l) for l in open(sys.argv[2])}
probe = {json.loads(l)["file"]: json.loads(l) for l in open(sys.argv[3])}
SKIP = {"seconds", "numeric_check", "trajectory_check", "parse_check", "gap"}
diffs = []


def same(a, b, where):
    if isinstance(a, dict):
        if not isinstance(b, dict):
            diffs.append((where, "type")); return
        for k, v in a.items():
            if k in SKIP:
                continue
            if k not in b:
                diffs.append((where + (k,), "missing")); continue
            same(v, b[k], where + (k,))
    elif a != b:
        diffs.append((where, a, b))


S = dict(files=len(new), status_v45={}, status_changed=[], files_with_field_differences=[], guard={}, guard_entries=[],
         no_guard_status=[], unsupported=[], r2_checked=0, r2_violations=[], probe_checked=0, probe_floor_differs=[],
         probe_blocked_differs=[], clock_not_ordered=[], blocked_models=0, legacy_timeouts=[], seconds_ratio=[])
for f, r in sorted(new.items()):
    o = old.get(f)
    S["status_v45"][r["status"]] = S["status_v45"].get(r["status"], 0) + 1
    S["guard"][r.get("guard_status")] = S["guard"].get(r.get("guard_status"), 0) + 1
    if "guard_status" not in r:
        S["no_guard_status"].append(f)
    if r.get("exact_zero_float_nonzero") or r.get("float_zero_exact_nonzero"):
        S["guard_entries"].append(f)
    if r.get("exact_stoichiometry_unsupported"):
        S["unsupported"].append(f)
    t = r.get("guard_times_ns", {})
    if r.get("guard_status") in ("completed", "incomplete") and t.get("ordered") is not True:
        S["clock_not_ordered"].append(f)
    if r["status"] == "timeout":
        S["legacy_timeouts"].append((f, r.get("timeout_phase"), r.get("guard_status")))
    if o is None:
        continue
    if o["status"] != r["status"] or o.get("reason") != r.get("reason"):
        S["status_changed"].append((f, o["status"], o.get("reason"), r["status"], r.get("reason")))
        continue
    n0 = len(diffs); same(o, r, (f,))
    if len(diffs) > n0:
        S["files_with_field_differences"].append(f)
    if r["status"] == "ok":
        S["seconds_ratio"].append(round(r["seconds"] / max(o["seconds"], 0.1), 2))
        s = r["steady"]
        if r.get("blocked_reactions") == []:
            S["r2_checked"] += 1
            if not (s["rank_conc_and_flux"] == s["rank_conc_and_flux_excl_blocked"]
                    and s["param_dim_after_all_conc_and_flux"] == s["param_dim_after_all_conc_and_flux_excl_blocked"]
                    and s["synergy_pairs"] == s["synergy_pairs_excl_blocked"]
                    and s.get("param_selection_conc_flux") == s.get("param_selection_conc_flux_excl_blocked")):
                S["r2_violations"].append(f)
        S["blocked_models"] += bool(r.get("blocked_reactions"))
        p = probe.get(f)
        if p and p.get("status") == "ok" and "blocked_reactions" in r:
            S["probe_checked"] += 1
            if sorted(p["blocked"]) != sorted(r["blocked_reactions"]):
                S["probe_blocked_differs"].append(f)
            if p["res"]["T"]["conc_flux_nonblocked"][1] != s["param_dim_after_all_conc_and_flux_excl_blocked"]:
                S["probe_floor_differs"].append((f, p["res"]["T"]["conc_flux_nonblocked"][1], s["param_dim_after_all_conc_and_flux_excl_blocked"]))
S["n_field_differences"] = len(diffs); S["first_differences"] = [str(d)[:300] for d in diffs[:12]]
sr = sorted(S.pop("seconds_ratio"))
S["seconds_ratio_cloud_v45_over_mac_v44"] = dict(median=sr[len(sr) // 2] if sr else None, max=sr[-1] if sr else None, n=len(sr))
json.dump(S, open(sys.argv[4], "w"), indent=1)
print(json.dumps(S, indent=1)[:5000])
