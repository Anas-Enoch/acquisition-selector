"""check_output.py — the output check of the aggregation qualification (specification v0.2, section 8; coverage matrix).

check(output, expectations=None) returns a list of problems: typed cells and per-model facts when expectations are given, then the
invariants I1–I11 and the structural rules S1–S3, which need no expectations and hold for any accepted output. It recomputes from
the output's own per-model rows and its own counts; it does not import the aggregator."""
import json
from fractions import Fraction as Q

ALG, ABS = "O-alg/O-rel", "O-abs"
REGIMES = (ALG, ABS)
STRATA = ("P1", "P2", "P2 not established", "P4", "P4 not established")
Y, N, U = "yes", "no", "not established"
MISS, NAC = "missing or not computed", "no admissible configuration"
NC, NOINT = "not computed", "no interval (no admissible configuration)"
R1 = "R1 failed"


def _get(d, path):
    for k in path:
        if not isinstance(d, dict) or k not in d:
            raise KeyError(path)
        d = d[k]
    return d


def _fs(q):
    return None if q is None else str(q)


def _frac(n, d):
    return None if not d else Q(n, d)


def cells(output, expectations):
    probs = []
    for c in expectations["synthetic"]["cells"]:
        try:
            got = _get(output, c["path"])
        except KeyError:
            probs.append(f"cell {c['path']}: absent"); continue
        if json.dumps(got, sort_keys=True) != json.dumps(c["value"], sort_keys=True):
            probs.append(f"cell {c['path']}: expected {json.dumps(c['value'])[:300]} got {json.dumps(got)[:300]}")
    for e, rows in expectations["synthetic"]["per_model"].items():
        got = {k: v for k, v in output.get("per_model", {}).get(e, {}).items() if k != "label"}      # C1: the R1 label is not a model
        if sorted(got) != sorted(rows):
            probs.append(f"per_model {e}: model set differs")
        for f, want in rows.items():
            if json.dumps(got.get(f), sort_keys=True) != json.dumps(want, sort_keys=True):
                probs.append(f"per_model {e} {f}: expected {json.dumps(want, sort_keys=True)[:400]} got {json.dumps(got.get(f), sort_keys=True)[:400]}")
    return probs


def invariants(o):
    P = []
    if not o.get("validation", {}).get("accepted"):
        return ["output is a refusal"]
    per = {e: {f: r for f, r in rows.items() if f != "label"} for e, rows in o["per_model"].items()}   # C1: the R1 label is not a model
    for t in ("per_model", "summary_rows", "evidence", "layer1", "manifest", "steady"):                 # C1: S2 for every standalone v4.5 table
        if "v4.5" in o.get(t, {}) and R1 not in str(o[t]["v4.5"].get("label")):
            P.append(f"S2: {t}.v4.5 lacks the R1 label")
    if "v4.5" in per and R1 not in str(o.get("l1g", {}).get("v4.5_column_label")):
        P.append("S2: l1g lacks the R1 label of its v4.5 column")
    for e, tabs in o["endpoint"].items():
        rows = per[e]; n = len(rows)
        if e != "v4.3" and R1 not in str(tabs.get("label")):
            P.append(f"S2: endpoint {e} lacks the R1 label")
        for c in ("a", "b"):
            for rn in REGIMES:
                t = tabs[c][rn]; pre = f"{e}/{c}/{rn}"
                pops = t["populations"]
                # I1 population sizes
                if pops["P1"] != n:
                    P.append(f"I1 {pre}: P1 {pops['P1']} differs from the per-model rows {n}")
                for k in ("P2", "P3", "P4"):
                    if pops[k][Y] + pops[k][N] + pops[k][U] != pops["P1"]:
                        P.append(f"I2 {pre}: {k} does not sum to P1")
                # I2 memberships recomputed from per-model rows
                p2 = {f: (Y if r["endpoint"][c]["scope_class"] == "assignments in scope" else (U if r["endpoint"][c]["scope_class"] == "scope not established" else N)) for f, r in rows.items()}
                p4 = {f: r["P4"][c][rn] for f, r in rows.items()}
                p3 = {f: r["P3"][rn]["member"] for f, r in rows.items()}
                for k, d in (("P2", p2), ("P4", p4), ("P3", p3)):
                    want = {Y: sum(v == Y for v in d.values()), N: sum(v == N for v in d.values()), U: sum(v == U for v in d.values())}
                    if any(pops[k][x] != want[x] for x in want):
                        P.append(f"I2 {pre}: {k} counts differ from the per-model rows")
                for f in rows:
                    a, b = p2[f], p3[f]
                    w = N if N in (a, b) else (Y if a == b == Y else U)
                    if p4[f] != w:
                        P.append(f"I2 {pre}: P4 of {f} is not P2 and P3")
                S = {"P1": list(rows), "P2": [f for f in rows if p2[f] == Y], "P2 not established": [f for f in rows if p2[f] == U],
                     "P4": [f for f in rows if p4[f] == Y], "P4 not established": [f for f in rows if p4[f] == U]}
                st = {f: r["endpoint"][c]["status"] for f, r in rows.items()}
                rc = {f: r["R_class"][c][rn] for f, r in rows.items()}
                # I3 status per stratum
                for s in STRATA:
                    want = {}
                    for f in S[s]:
                        want[st[f]] = want.get(st[f], 0) + 1
                    got = t["status"][s]
                    if sum(got.values()) != len(S[s]) or any(got[x] != want.get(x, 0) for x in got):
                        P.append(f"I3 {pre}: status over {s} differs from the per-model rows")
                    gr = t["R_classes"][s]
                    wr = {}
                    for f in S[s]:
                        wr[rc[f]] = wr.get(rc[f], 0) + 1
                    if sum(gr.values()) != len(S[s]) or any(gr[x] != wr.get(x, 0) for x in gr):
                        P.append(f"I5 {pre}: R classes over {s} differ from the per-model rows")
                    if gr.get(NC, 0) != t["status"][s].get(MISS, 0) or gr.get(NOINT, 0) != t["status"][s].get(NAC, 0):
                        P.append(f"I5 {pre}: not computed / no interval disagree with the status over {s}")
                # I4 status by scope
                bys = t["status_by_scope"]
                for x, d in bys.items():
                    if sum(d.values()) != t["status"]["P1"][x]:
                        P.append(f"I4 {pre}: status by scope for {x}")
                    for sc, v in d.items():
                        if v != sum(1 for f, r in rows.items() if st[f] == x and r["endpoint"][c]["scope_class"] == sc):
                            P.append(f"I4 {pre}: status by scope {x} / {sc}")
                # I10 percentages
                for kind, tab, pr in (("status", t["status_percent"], st), ("R", t["R_percent"], rc)):
                    for s in ("P1", "P2", "P4"):
                        if s not in tab:
                            P.append(f"S1 {pre}: {kind} percentages over {s} absent"); continue
                        uset = S.get(s + " not established", []) if s != "P1" else []
                        for x, v in tab[s].items():
                            nx = sum(1 for f in S[s] if pr[f] == x); m = len(S[s])
                            if v.get("value") != _fs(_frac(nx, m)):
                                P.append(f"I10 {pre}: {kind} percentage {s}/{x}")
                            if s != "P1":
                                u = len(uset); ux = sum(1 for f in uset if pr[f] == x)
                                if v.get("range") != [_fs(_frac(nx, m + u - ux)), _fs(_frac(nx + ux, m + ux))]:
                                    P.append(f"I10 {pre}: {kind} percentage range {s}/{x}")
                # I6 pooled
                for s in STRATA:
                    pl = t["pooled"][s]
                    ex = pl["excluded"]
                    if pl["eligible"] + sum(v["count"] for v in ex.values()) != len(S[s]):
                        P.append(f"I6 {pre}: pooled blocks over {s} do not sum to the stratum")
                    if not (0 <= pl["sum_lo"] <= pl["sum_hi"] <= pl["sum_d"]):
                        P.append(f"I6 {pre}: pooled sums over {s} out of order")
                    want = [_fs(Q(pl["sum_lo"], pl["sum_d"])), _fs(Q(pl["sum_hi"], pl["sum_d"]))] if pl["sum_d"] else None
                    if pl["interval"] != want:
                        P.append(f"I6 {pre}: pooled interval over {s} inconsistent with its sums")
                    if ex["projected dimension 0"]["known_mass"] != 0:
                        P.append(f"I6 {pre}: projected dimension 0 with mass")
                    if ex["not computed"]["count"] != t["status"][s][MISS] or ex["no admissible configuration"]["count"] != t["status"][s][NAC]:
                        P.append(f"I6 {pre}: pooled exclusions over {s} disagree with the status table")
                # I7 unresolved
                ur = t["unresolved"]
                if ur["count"] != t["status"]["P1"]["unresolved"] or sum(ur["reason_combinations"].values()) != ur["count"] \
                        or any(v > ur["count"] for v in ur["reasons_overlapping"].values()) or ur["fallback"] > ur["count"]:
                    P.append(f"I7 {pre}: unresolved table")
                rd = t["reductions"]
                if rd["blocks"] != n - t["status"]["P1"][MISS] - t["status"]["P1"][NAC] or sum(rd["total"].values()) != rd["blocks"] or sum(rd["projected"].values()) != rd["blocks"]:
                    P.append(f"I7 {pre}: reductions")
        # I8 summary rows
        sr = o["summary_rows"][e]
        want = {str(k): 0 for k in range(1, 9)}
        listed = {x["file"]: x.get("reason") for x in sr.get("no row applies", [])}                   # C1: explicit unclassified accounting
        for f, r in rows.items():
            if r.get("summary_row") in range(1, 9):
                want[str(r["summary_row"])] += 1
            elif r.get("summary_row") is None and f in listed and listed[f] and r.get("no_row_applies", {}).get("reason") == listed[f]:
                pass
            else:
                P.append(f"I8 {e}: {f} has no summary row and is not accounted for (silent omission)")
        if {k: sr.get(k) for k in want} != want or sum(want.values()) + len(listed) != len(rows) or any(rows.get(f, {}).get("summary_row") is not None for f in listed):
            P.append(f"I8 {e}: summary-row counts differ from the per-model rows")
        # I9 evidence
        ev = o["evidence"][e]
        if sum(ev["levels"].values()) != n or ev["panel_discrepancy"] > n:
            P.append(f"I9 {e}: evidence levels")
        for f, r in rows.items():
            if r["evidence_level"] not in ev["levels"]:
                P.append(f"I9 {e}: level of {f} not in the table")
    # I11 comparator
    h = o["comparator"]["historical"]
    if not (h["instances"] == sum(h["by_family"].values()) == sum(h["construction"].values()) == sum(h["historical_record"].values())
            == sum(h["math_status"].values()) + h["missing"] == sum(h["provenance"].values()) + h["missing"]):
        P.append("I11: comparator historical counts disagree")
    if o["comparator"]["distinct_contents"]["count"] > h["instances"]:
        P.append("I11: more contents than instances")
    for cf in o["comparator"]["distinct_contents"]["conflicting"]:
        if len(set(cf["statuses"].values())) < 2:
            P.append("I11: a conflicting entry without two statuses")
    cont = o["comparator"].get("contents", {})
    want_conf = sorted(cid for cid, s in cont.items() if len(set(s.values())) > 1)
    if sorted(cf["content_id"] for cf in o["comparator"]["distinct_contents"]["conflicting"]) != want_conf:
        P.append("I11: conflicting contents differ from the per-content statuses")
    # engines
    eng = o.get("engines")
    if eng is not None:
        if R1 not in str(eng.get("label")):
            P.append("S2: engines table lacks the R1 label")
        es = sorted(per)
        common = set(per[es[0]]) & set(per[es[1]])
        if eng["common"] != len(common):
            P.append("I11: engines common population")
        for c in ("a", "b"):
            jc = [f for f in common if all(per[x][f]["endpoint"][c]["status"] != MISS for x in es)]
            if eng[c]["jointly_completed"] != len(jc) or sum(eng[c]["status_crosstab"].values()) != len(jc):
                P.append(f"I11: engines jointly completed ({c})")
    if R1 not in str(o.get("labels", {}).get("v4.5")):
        P.append("S2: top-level R1 label absent")
    # S3 the frozen L2-C block never appears in the output
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "frozen_l2c":
                    return True
                if walk(v):
                    return True
        if isinstance(x, list):
            return any(walk(v) for v in x)
        return False
    if walk(o):
        P.append("S3: a frozen_l2c key in the output")
    return P


def check(output, expectations=None):
    probs = []
    if expectations is not None:
        probs += cells(output, expectations)
    return probs + invariants(output)
