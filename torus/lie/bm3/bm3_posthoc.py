#!/usr/bin/env python3
"""TORUS-BM3 post-hoc analysis (written after the B2 result was known; exploratory, not part of the frozen endpoints).
usage: python3 bm3_posthoc.py BM3_SIJL_DIR BM2B_RESULTS_TSV [OUT.txt]"""
import json, os, sys


def read(path):
    V = {}
    for line in open(path):
        p = line.rstrip("\n").split("\t")
        if len(p) == 4 and p[2] != "__seconds__":
            V.setdefault((p[0], p[1]), {})[p[2].replace("(t)", "").strip()] = p[3].strip().lstrip(":")
    return V


D = sys.argv[1]
P = json.load(open(os.path.join(D, "predictions.json")))
C = json.load(open(os.path.join(D, "bm3_comparison.json")))
V = read(os.path.join(D, "sijl_results.tsv"))
B = read(sys.argv[2])
ID = ("globally", "locally")
L = []; out = L.append
exc = {e["model"]: e for e in C["totals"]["b2_exceptions"]}
both = [m for m, r in C["models"].items() if r.get("S_panel", {}).get("status") == "ok" and r.get("S_abs", {}).get("status") == "ok"]
nonid_c = sorted(m for m in both if any(k.startswith("c_") and v == "nonidentifiable" for k, v in V[(m, "S_panel")].items()))
out(f"1. Models where S_panel and S_abs both completed: {len(both)}. B2 exceptions: {len(exc)}. Models with at least one "
    f"non-identifiable output scale c_j under S_panel: {len(nonid_c)}. Same set: {set(nonid_c) == set(exc)}.")
cp = sum(1 for m in both if m not in exc for k, v in V[(m, 'S_panel')].items() if k.startswith('c_') and v in ID)
cn = sum(1 for m in both if m not in exc for k, v in V[(m, 'S_panel')].items() if k.startswith('c_') and v == 'nonidentifiable')
out(f"   In the {len(both) - len(exc)} models meeting B2, output scales identifiable: {cp}, non-identifiable: {cn}.")
lost = sum(len(e["only_abs"]) for e in exc.values())
lost_T = sum(len(set(e["only_abs"]) & set(P[m + "|meta"]["targeted"])) for m, e in exc.items())
out(f"2. Parameters identifiable under S_abs but not under S_panel: {lost} in {len(exc)} models; {lost_T} of them targeted, "
    f"{lost - lost_T} not targeted. None identifiable under S_panel but not under S_abs: "
    f"{all(not e['only_panel'] for e in exc.values())}.")
nt = nt_abs = 0
for k, meta in P.items():
    if not k.endswith("|meta"):
        continue
    m = k.split("|")[0]
    if (m, "S_panel") not in V or (m, "S_abs") not in V:
        continue
    for p in meta["targeted"]:
        if V[(m, "S_panel")].get(p) not in ID:
            nt += 1; nt_abs += V[(m, "S_abs")].get(p) in ID
out(f"3. Targeted parameters non-identifiable under S_panel: {nt}; of these, identifiable under S_abs: {nt_abs}; "
    f"non-identifiable under S_abs as well: {nt - nt_abs}.")
same = sum(1 for (m, sc), v in V.items() if sc in ("S_rel", "S_abs") and (m, sc) in B and v == B[(m, sc)])
ndiff = sum(1 for (m, sc), v in V.items() if sc in ("S_rel", "S_abs") and (m, sc) in B and not v == B[(m, sc)])
out(f"4. BM2-B runs repeated in BM3 (S_rel, S_abs): identical verdicts in {same}, different in {ndiff}.")
out("5. Worked example, BIOMD 271 (panel: EpoR): Epo_EpoRi decays at rate kde + kdi; dEpoi' = kdi Epo_EpoRi and "
    "dEpoe' = kde Epo_EpoRi are pure accumulators measured in relative units. The data fix kde + kdi, c_dEpoi kdi and "
    "c_dEpoe kde: three relations for four unknowns, a one-parameter family that is not a diagonal scaling "
    "(kdi -> kdi + e, kde -> kde - e). SI.jl: kde, kdi, c_dEpoi, c_dEpoe non-identifiable under S_panel, all globally "
    "identifiable under S_abs. " + str({k: V[("BIOMD0000000271", "S_panel")][k] for k in ("p_kde", "p_kdi", "c_dEpoi", "c_dEpoe")})
    + " vs S_abs " + str({k: V[("BIOMD0000000271", "S_abs")][k] for k in ("p_kde", "p_kdi")}))
text = "\n".join(L) + "\n"
print(text, end="")
if len(sys.argv) > 3:
    open(sys.argv[3], "w").write(text)
