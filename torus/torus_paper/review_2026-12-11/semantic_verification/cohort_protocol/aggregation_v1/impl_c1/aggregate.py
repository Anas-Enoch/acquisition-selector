"""aggregate.py — production aggregation of the TORUS cohort semantic audit (specification v0.2, owner ruling D5).

A pure function of an inventory (torus-aggregation-inventory/1) and a record set (torus-cohort-record/1). It reads no SBML and runs
no engine, wrapper, harness or solver. The only computation on mathematical content is the exact rank of coordinate projections of
the bases the records carry (agg_ranks.py). Correction C1 (owner ruling D6, declared in C1/AGGREGATION_v1_CORRECTION_C1.md before
this file changed) adds R1 labels, retained evidence and the provenance class "not recorded"; it changes no count of v1. The field `frozen_l2c` is never read. Record checks are checks of records against their
own fields and the inventory, not independent mathematical verification.

    aggregate(inventory, records) -> dict   (on refusal: {"validation": {"accepted": False, ...}} and nothing else)"""
import json
from fractions import Fraction as Q
try:
    from agg_ranks import projected_ranks, RankError
except ImportError:                                                     # imported as a package module
    from .agg_ranks import projected_ranks, RankError

SCHEMA, INV_SCHEMA = "torus-cohort-record/1", "torus-aggregation-inventory/1"
ALG, ABS = "O-alg/O-rel", "O-abs"
REGIMES = (ALG, ABS)
CONTRACTS = ("a", "b")
CC, DR, UN, NAC, MISS = "certified compatible", "demonstrated reduction", "unresolved", "no admissible configuration", "missing or not computed"
STATUSES = (CC, DR, UN, NAC, MISS)
NOIA, NONE, IN, NE = "no initial assignment", "assignments present, none in scope", "assignments in scope", "scope not established"
SCOPES = (NOIA, NONE, IN, NE)
EQ1, LT1, UND, UNDEF, NOINT, NC = ("R = 1 certain", "R < 1 certain", "undecided", "R undefined (projected dimension 0)",
                                    "no interval (no admissible configuration)", "not computed")
RCLS = (EQ1, LT1, UND, UNDEF, NOINT, NC)
Y, N, U = "yes", "no", "not established"
STRATA = ("P1", "P2", "P2 not established", "P4", "P4 not established")
PCT_STRATA = ("P1", "P2", "P4")
JD = "joint domain not established"
R1_LABEL = "diagnostic; R1 failed: v4.5 does not reproduce the census of record (BIOMD 579)"
ENGINES_LABEL = "diagnostic comparison; R1 failed: v4.5 does not reproduce the census of record (BIOMD 579)"
KEYS = {"endpoint": ("engine", "file", "contract"), "steady": ("engine", "file", "contract"), "reconstruction": ("engine", "file"),
        "layer1": ("engine", "file"), "manifest": ("engine", "file"), "l1g": ("file",), "comparator": ("path",)}
PRODUCER = {"endpoint": ("cohort wrapper v0.3", "wrapper_manifest_sha256"), "comparator": ("extraction script v3 with frozen harness v3", "extraction_script_sha256")}
for _k in ("steady", "reconstruction", "layer1", "manifest", "l1g"):
    PRODUCER[_k] = ("frozen harness v3", "harness_manifest_sha256")
EXEC = ("completed", "time limit", "crash", "not run")
EVLEVELS = ("E1", "E2a", "E2b", "E3")
EVVAL = ("PASS", "FAIL", "NOT APPLICABLE", "MISSING")
L1BLOCKS = ("L1-A", "L1-B", "L1-C", "L1-D", "L1-E", "L1-F", "L1-H")
VERDICTS = ("PASS", "FAIL", "UNRESOLVED", "PARTIAL", "NOT APPLICABLE")
OUTCOMES = ("value_scaled", "band_rounding_value_scaled", "band_rounding_term_scaled", "term_scaled_only", "outside_qualified_regime",
            "not_formed", "reference_disagreement", "discrepancy")
EVIDENCE = ("E3", "E3, panel discrepancy", "E2", "E2a only, panel discrepancy", "E2a only", "E1 only", "discrepancy at E1",
            "discrepancy at E2a", "discrepancy at E3", "missing evidence")
STEADY = (NOIA, CC, DR, UN, MISS)
L3BLOCKS = ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H")
L3NAMED = (("L3-B", "binding"), ("L3-E", "equations"), ("L3-G", "observation"), ("L3-H", "call"))
A2_SAME = "not constructed — same error text at construction; historical stage not on record"
A2_DIFF = "not constructed — error text differs from the historical record"
A2_BUILT = "constructed in the present environment; historical record holds an error; historical stage not on record"
CANON = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"))
fs = lambda q: None if q is None else str(q)


def frac(n, d):
    return None if not d else Q(n, d)


# ================================================================================================== validation (section 4)
def _key(r):
    return tuple([r["kind"]] + [(r["engine"]["name"] if k == "engine" else r.get(k)) for k in KEYS[r["kind"]]])


def _endpoint_payload_problems(r, p, inv):
    out = []
    f, c = r["file"], r["contract"]
    if p.get("file") != f.rsplit("/", 1)[-1] or p.get("contract") != c or p.get("version") != "cohort wrapper v0.3":
        out.append("file, contract or version do not match the key")
    st = p.get("status")
    if st not in (CC, DR, UN, NAC):
        return out + [f"status not allowed: {st!r}"]
    if "g" not in p or "coordinates" not in p:
        return out + ["no g or coordinates"]
    try:
        ranks = projected_ranks(p["g"], p["coordinates"])
    except RankError as e:
        return out + [str(e)]
    ia = inv["models"][f]["ia_elements"]
    prov = (p.get("exact_provenance") or {}).get("status")
    if (prov == "no initial assignment") != (ia == 0):
        out.append(f"provenance {prov!r} disagrees with the inventory count of initialAssignment elements ({ia})")
    if st == NAC:
        present = [k for k in ("dim_h", "U", "L", "cap", "regimes", "movement") if k in p]
        if present:
            out.append(f"no admissible configuration carries {present}")
        return out
    regs = p.get("regimes") or {}
    if set(regs) != set(REGIMES):
        return out + [f"regimes {sorted(regs)}"]
    for rn, i in ((ALG, 0), (ABS, 1)):
        g_ = regs[rn]
        dl, dh, du, dg, cap = g_.get("dim_L"), g_.get("dim_h"), g_.get("dim_U"), g_.get("dim_g"), g_.get("cap")
        if not (isinstance(dh, list) and len(dh) == 2 and dl == dh[0] <= dh[1] <= du <= dg):
            out.append(f"{rn}: dim_L = dim_h[0] <= dim_h[1] <= dim_U <= dim_g fails ({dl}, {dh}, {du}, {dg})")
            continue
        if cap is not None and dh[1] != min(du, cap):
            out.append(f"{rn}: upper end {dh[1]} differs from min(dim_U, cap) = {min(du, cap)}")
        for pn in ("pi_common", "pi_independent"):
            pi = g_.get(pn)
            if not isinstance(pi, dict) or not (isinstance(pi.get("h"), list) and pi["L"] == pi["h"][0] <= pi["h"][1] <= pi["U"] <= pi["g"]):
                out.append(f"{rn}: {pn} chain fails ({pi})")
        pc = g_.get("pi_common") or {}
        R = g_.get("R")
        if pc.get("g") == 0:
            if R is not None:
                out.append(f"{rn}: R set although the projected dimension is 0")
        elif R != list(pc.get("h", [])) + [pc.get("g")]:
            out.append(f"{rn}: R {R} is not h + [g] of the common projection")
        if pc.get("g") != ranks[i]:
            out.append(f"{rn}: projected g {pc.get('g')} differs from the exact rank {ranks[i]}")
    top = p.get("dim_h")
    if top != regs[ALG].get("dim_h"):
        out.append(f"top-level dim_h {top} differs from the O-alg/O-rel interval {regs[ALG].get('dim_h')}")
    dg = regs[ALG].get("dim_g")
    if isinstance(top, list) and len(top) == 2:
        if st == CC and not (top[0] == top[1] == dg):
            out.append(f"certified compatible with interval {top} and dim g {dg}")
        if st == DR and not (top[0] == top[1] < dg):
            out.append(f"demonstrated reduction with interval {top} and dim g {dg}")
        if st == UN and not top[0] != top[1]:
            out.append(f"unresolved with interval {top}")
        if p.get("closure") and p.get("cap") != top[0]:
            out.append(f"closure with cap {p.get('cap')} and lower end {top[0]}")
    if p.get("cap") != regs[ALG].get("cap"):
        out.append(f"top-level cap {p.get('cap')} differs from the O-alg/O-rel cap {regs[ALG].get('cap')}")
    wr = p.get("witness_record") or {}
    if wr.get("member_of_subspace") and p.get("cap") is None:
        out.append("a witness in the subspace without a cap")
    return out


def _payload_problems(r, inv):
    k, ex, p = r["kind"], r.get("execution") or {}, r.get("payload")
    if ex.get("status") not in EXEC:
        return [f"execution status {ex.get('status')!r}"]
    if (ex["status"] == "completed") != (p is not None):
        return ["payload present exactly when completed fails"]
    if p is None:
        return []
    if k == "endpoint":
        return _endpoint_payload_problems(r, p, inv)
    if k == "steady":
        return [] if p.get("status") in (NOIA, CC, DR, UN) else [f"steady status {p.get('status')!r}"]
    if k == "reconstruction":
        out = [f"{lv} = {p.get(lv)!r}" for lv in EVLEVELS if p.get(lv) not in EVVAL]
        e3na = inv["models"][r["file"]]["e3_applicable"] is False
        if (p.get("E3") == "NOT APPLICABLE") != e3na:
            out.append(f"E3 {p.get('E3')!r} where the inventory says E3 applicable = {not e3na}")
        return out
    if k == "layer1":
        b = p.get("blocks") or {}
        if set(b) != set(L1BLOCKS):
            return [f"blocks {sorted(b)}"]
        out = []
        for bn, v in b.items():
            if v.get("verdict") not in VERDICTS or set(v.get("outcomes") or {}) != set(OUTCOMES):
                out.append(f"{bn} malformed")
        return out
    if k == "manifest":
        return [] if all(isinstance(p.get(x), int) for x in ("CONFORMING", "UNDOCUMENTED", "INCONSISTENT")) and isinstance(p.get("domain_flags"), list) else ["manifest malformed"]
    if k == "l1g":
        v = p.get("verdicts") or {}
        return [] if set(v) == {"census", "v4.3", "v4.5"} and all(x in VERDICTS for x in v.values()) else ["l1g malformed"]
    if k == "comparator":
        L3 = p.get("L3")
        if L3 is not None and set(L3) != set(L3BLOCKS):
            return ["L3 malformed"]
        return []
    return []


def validate(inv, records):
    probs = []                                                          # (class, text)
    if inv.get("inventory_version") != INV_SCHEMA:
        probs.append(("schema", f"inventory version {inv.get('inventory_version')!r}"))
        return probs, None, 0
    good = []
    for i, r in enumerate(records):
        k = r.get("kind")
        if r.get("schema") != SCHEMA or k not in KEYS or any(f not in r for f in KEYS[k]) or (k in ("endpoint", "steady") and r.get("contract") not in CONTRACTS):
            probs.append(("schema", f"record {i}: schema {r.get('schema')!r}, kind {k!r}")); continue
        name, hk = PRODUCER[k]
        if r.get("producer") != {"name": name, "sha256": inv[hk]}:
            probs.append(("producer", f"record {i} ({k}): producer {r.get('producer')}")); continue
        if "engine" in KEYS[k]:
            e = r["engine"]
            if e.get("name") not in inv["engines"] or inv["engines"][e["name"]]["sha256"] != e.get("sha256"):
                probs.append(("engine", f"record {i} ({k}): engine {e}")); continue
        if k == "comparator":
            ci = inv["comparator"].get(r["path"])
            if ci is None or (r.get("payload") is not None and r["payload"].get("role") != ci["role"]):
                probs.append(("population", f"record {i}: comparator path {r['path']} or its role")); continue
            ref = ci["sha256"]
        else:
            m = inv["models"].get(r["file"])
            pop = (m is not None and m["snapshot"]) if k == "l1g" else (m is not None and m["in_engine"].get(r["engine"]["name"]))
            if not pop:
                probs.append(("population", f"record {i} ({k}): {r['file']} outside the population")); continue
            ref = m["sha256"]
        if r.get("sha256") != ref:
            probs.append(("hash", f"record {i} ({k}): sha256 differs from the inventory")); continue
        good.append(r)
    byk, dup = {}, 0
    for r in good:
        kk = _key(r)
        if kk in byk:
            if CANON(byk[kk]) == CANON(r):
                dup += 1
            else:
                probs.append(("conflict", f"key {kk}: two records with different content"))
        else:
            byk[kk] = r
    if probs:
        return probs, None, dup
    for kk, r in byk.items():
        for t in _payload_problems(r, inv):
            probs.append(("payload", f"{kk}: {t}"))
    # same g and coordinates under both contracts
    for kk, r in byk.items():
        if kk[0] != "endpoint":
            continue
        k, e, f, c = kk
        if c == "a" and r["payload"] is not None:
            o = byk.get(("endpoint", e, f, "b"))
            if o is not None and o["payload"] is not None and (CANON(r["payload"]["g"]) != CANON(o["payload"]["g"]) or CANON(r["payload"]["coordinates"]) != CANON(o["payload"]["coordinates"])):
                probs.append(("payload", f"{e} {f}: g or coordinates differ between contracts"))
    return probs, byk, dup


# ===================================================================================================== helpers per model
def _rec(byk, kind, e, f, c=None):
    return byk.get((kind, e, f) + ((c,) if c else ()))


def _done(r):
    return r is not None and r["execution"]["status"] == "completed"


def _evidence(rec):
    if not _done(rec):
        return "not computed", False
    v = rec["payload"]; panel = v["E2b"] == "FAIL"
    for lv in ("E1", "E2a", "E3"):
        if v[lv] == "FAIL":
            return f"discrepancy at {lv}", panel
    if any(v[lv] == "MISSING" for lv in EVLEVELS):
        return "missing evidence", panel
    if v["E3"] == "PASS":
        return ("E3, panel discrepancy" if panel else "E3"), panel
    if v["E2a"] == "PASS":
        if v["E3"] == "NOT APPLICABLE" and v["E2b"] == "PASS":
            return "E2", panel
        return ("E2a only, panel discrepancy" if panel else "E2a only"), panel
    return "E1 only", panel


def _summary_row(colA_ok, rec, l1, man):
    if not colA_ok:
        return 1
    v = rec["payload"]
    if any(v[lv] == "MISSING" for lv in EVLEVELS):
        return 2
    if any(v[lv] == "FAIL" for lv in ("E1", "E2a", "E3")):
        return 3
    blocks = l1["payload"]["blocks"].values(); mp = man["payload"]
    if any(b["verdict"] == "FAIL" and b["outcomes"]["reference_disagreement"] == 0 for b in blocks) or mp["INCONSISTENT"] > 0:
        return 4
    if any(b["verdict"] == "UNRESOLVED" for b in blocks):
        return 5
    req = [b for b in blocks if b["verdict"] != "NOT APPLICABLE"]
    if any(b["verdict"] == "PARTIAL" for b in req) or any(b["configs_not_formed"] > 0 or b["outcomes"]["not_formed"] + b["outcomes"]["term_scaled_only"]
                                                          + b["outcomes"]["band_rounding_term_scaled"] + b["outcomes"]["outside_qualified_regime"] > 0 for b in req):
        return 6
    if all(b["verdict"] == "PASS" for b in req):
        return 7 if (mp["UNDOCUMENTED"] > 0 or mp["domain_flags"]) else 8
    return None                                                         # no row of the frozen table applies; reported, never guessed


def _and3(a, b):
    return N if N in (a, b) else (Y if a == b == Y else U)


def _pct(items, strat_yes, strat_u, prop):
    """R6: value over established members, exact range over every membership the records allow"""
    n, u = len(strat_yes), len(strat_u)
    nx = sum(1 for m in strat_yes if prop(m)); ux = sum(1 for m in strat_u if prop(m))
    return dict(value=fs(frac(nx, n)), range=[fs(frac(nx, n + u - ux)), fs(frac(nx + ux, n + ux))])


# ==================================================================================================== the aggregation
def aggregate(inv, records):
    probs, byk, dup = validate(inv, records)
    if probs:
        return dict(validation=dict(accepted=False, refused_classes=sorted({c for c, _ in probs}), problems=[f"{c}: {t}" for c, t in probs]))
    engines = sorted(inv["engines"])
    pop = {e: sorted(f for f, m in inv["models"].items() if m["in_engine"].get(e)) for e in engines}
    snap = sorted(f for f, m in inv["models"].items() if m["snapshot"])
    missing = {k: [] for k in KEYS}
    for e in engines:
        for f in pop[e]:
            for c in CONTRACTS:
                for k in ("endpoint", "steady"):
                    if (k, e, f, c) not in byk:
                        missing[k].append([e, f, c])
            for k in ("reconstruction", "layer1", "manifest"):
                if (k, e, f) not in byk:
                    missing[k].append([e, f])
    missing["l1g"] = [f for f in snap if ("l1g", f) not in byk]
    missing["comparator"] = sorted(p for p in inv["comparator"] if ("comparator", p) not in byk)
    for k in ("endpoint", "steady", "reconstruction", "layer1", "manifest"):
        missing[k].sort()
    out = dict(validation=dict(accepted=True, identical_duplicates=dup, missing=missing),
               labels={"v4.5": R1_LABEL, "applies_to": ["endpoint.v4.5", "per_model.v4.5", "summary_rows.v4.5", "evidence.v4.5", "layer1.v4.5",
                                                         "manifest.v4.5", "steady.v4.5", "engines"]})

    # ---------------------------------------------------------------- per model
    per, info = {}, {}
    for e in engines:
        per[e], info[e] = {}, {}
        for f in pop[e]:
            m = inv["models"][f]
            order = [("endpoint", c) for c in CONTRACTS] + [("steady", c) for c in CONTRACTS] + [("reconstruction", None), ("layer1", None), ("manifest", None)]
            inc = []
            for k, c in order:
                r = _rec(byk, k, e, f, c)
                st = "not run" if r is None else r["execution"]["status"]
                if st != "completed":
                    inc.append(f"{k} {c}: {st}" if c else f"{k}: {st}")
            colA = not inc
            rec = _rec(byk, "reconstruction", e, f)
            ev, panel = _evidence(rec)
            row = _summary_row(colA, rec, _rec(byk, "layer1", e, f), _rec(byk, "manifest", e, f))
            ep, I = {}, dict(panel=panel)
            gsrc = None
            for c in CONTRACTS:
                r = _rec(byk, "endpoint", e, f, c)
                exs = "not run" if r is None else r["execution"]["status"]
                p = r["payload"] if exs == "completed" else None
                st = MISS if p is None else p["status"]
                if m["ia_elements"] == 0:
                    sc = NOIA
                elif c == "b":
                    sc = IN
                elif p is not None and st != NAC and (p.get("exact_provenance") or {}).get("status") in ("exact", "no initial assignment"):
                    sc = IN if (set(p.get("in_scope") or []) | set(p.get("auxiliary_in_scope") or [])) else NONE
                else:
                    sc = NE
                ep[c] = dict(execution=exs, status=st, scope_class=sc)
                I[c] = p
                if p is not None and gsrc is None:
                    gsrc = p
            P3 = {}
            if gsrc is not None:
                ra = projected_ranks(gsrc["g"], gsrc["coordinates"])
                for i, rn in enumerate(REGIMES):
                    P3[rn] = dict(member=(Y if ra[i] > 0 else N), source="reconstruction", d=ra[i])
            else:
                sv = m["saved_param_acting_dim"].get(e)
                P3[ALG] = dict(member=U, source=None, d=None) if sv is None else dict(member=(Y if sv > 0 else N), source="saved record", d=sv)
                P3[ABS] = dict(member=U, source=None, d=None)
            sv = m["saved_param_acting_dim"].get(e)
            I["saved_disagreement"] = (P3[ALG]["source"] == "reconstruction" and sv is not None and (sv > 0) != (P3[ALG]["d"] > 0))
            P2 = {c: (Y if ep[c]["scope_class"] == IN else (U if ep[c]["scope_class"] == NE else N)) for c in CONTRACTS}
            P4 = {c: {rn: _and3(P2[c], P3[rn]["member"]) for rn in REGIMES} for c in CONTRACTS}
            Rc = {}
            for c in CONTRACTS:
                Rc[c] = {}
                for i, rn in enumerate(REGIMES):
                    st, p = ep[c]["status"], I[c]
                    if st == MISS:
                        Rc[c][rn] = NC
                    elif st == NAC:
                        Rc[c][rn] = NOINT
                    else:
                        R = p["regimes"][rn]["R"]
                        Rc[c][rn] = UNDEF if R is None else (EQ1 if R[0] == R[2] else (LT1 if R[1] < R[2] else UND))
            per[e][f] = dict(column_A=("completed" if colA else "not completed"), incomplete=inc, evidence_level=ev, summary_row=row,
                             endpoint=ep, P3=P3, P4=P4, R_class=Rc)
            if ev == "not computed" and rec is not None and rec["execution"].get("available"):          # C1 change 4 (D6 B1)
                per[e][f]["evidence_available"] = rec["execution"]["available"]
            if row is None:                                                                             # C1 change 3 (D6 B2)
                l1r, mnr = _rec(byk, "layer1", e, f), _rec(byk, "manifest", e, f)
                bad = sorted(b for b, v in l1r["payload"]["blocks"].items() if v["verdict"] == "FAIL" and v["outcomes"]["reference_disagreement"] > 0)
                stem = f.rsplit(".", 1)[0]
                per[e][f]["no_row_applies"] = dict(
                    reason=f"a Layer 1 block FAILs with the two references disagreeing ({', '.join(bad)}); no row of the frozen §8.2 table applies",
                    columns=dict(A=dict(status=("completed" if colA else "not completed"), incomplete=inc), B=ev,
                                 C={b: v["verdict"] for b, v in l1r["payload"]["blocks"].items()},
                                 D={k: mnr["payload"][k] for k in ("CONFORMING", "UNDOCUMENTED", "INCONSISTENT", "domain_flags")},
                                 E={c: ep[c]["status"] for c in CONTRACTS},
                                 F=[_instance_view(inv, byk, p_) for p_ in sorted(inv["comparator"]) if p_.rsplit("/", 1)[-1].startswith(stem + "_S_")]))
            I["P2"] = P2
            info[e][f] = I
    out["per_model"] = per

    # ---------------------------------------------------------------- endpoint tables
    out["endpoint"] = {}
    for e in engines:
        out["endpoint"][e] = {"label": "primary (census of record)" if e == "v4.3" else R1_LABEL}
        for c in CONTRACTS:
            out["endpoint"][e][c] = {}
            for i, rn in enumerate(REGIMES):
                out["endpoint"][e][c][rn] = _table(e, c, rn, i, pop[e], per[e], info[e], inv)

    # ---------------------------------------------------------------- summary rows, evidence
    out["summary_rows"], out["evidence"] = {}, {}
    for e in engines:
        sr = {str(k): 0 for k in range(1, 9)}
        nrow = []
        for f in pop[e]:
            r_ = per[e][f]["summary_row"]
            if r_ is None:
                nrow.append(dict(file=f, reason=per[e][f]["no_row_applies"]["reason"]))
            else:
                sr[str(r_)] += 1
        if nrow:
            sr["no row applies"] = nrow
        out["summary_rows"][e] = sr
        lv = {k: 0 for k in EVIDENCE}
        for f in pop[e]:
            lv[per[e][f]["evidence_level"]] = lv.get(per[e][f]["evidence_level"], 0) + 1
        out["evidence"][e] = dict(levels=lv, panel_discrepancy=sum(1 for f in pop[e] if info[e][f]["panel"]))

    # ---------------------------------------------------------------- layer 1, manifest, L1-G, steady
    out["layer1"], out["manifest"], out["steady"] = {}, {}, {}
    for e in engines:
        out["layer1"][e] = {}
        for bn in L1BLOCKS:
            vd = {v: 0 for v in VERDICTS}; oc = {o: 0 for o in OUTCOMES}; kap = None; tested = nf = 0
            for f in pop[e]:
                r = _rec(byk, "layer1", e, f)
                if not _done(r):
                    continue
                b = r["payload"]["blocks"][bn]
                vd[b["verdict"]] += 1
                for o in OUTCOMES:
                    oc[o] += b["outcomes"][o]
                if b["largest_kappa"] is not None:
                    kap = b["largest_kappa"] if kap is None else max(kap, b["largest_kappa"])
                tested += b["configs_tested"]; nf += b["configs_not_formed"]
            out["layer1"][e][bn] = dict(verdicts=vd, outcomes=oc, largest_kappa=kap, configs_tested=tested, configs_not_formed=nf)
        sums = {"CONFORMING": 0, "UNDOCUMENTED": 0, "INCONSISTENT": 0}; mu = mi = md = 0
        for f in pop[e]:
            r = _rec(byk, "manifest", e, f)
            if not _done(r):
                continue
            p = r["payload"]
            for k in sums:
                sums[k] += p[k]
            mu += p["UNDOCUMENTED"] > 0; mi += p["INCONSISTENT"] > 0; md += bool(p["domain_flags"])
        out["manifest"][e] = dict(sums=sums, models_with_undocumented=mu, models_with_inconsistent=mi, models_with_domain_flag=md)
        out["steady"][e] = {}
        for c in CONTRACTS:
            cnt = {s: 0 for s in STEADY}
            for f in pop[e]:
                r = _rec(byk, "steady", e, f, c)
                cnt[r["payload"]["status"] if _done(r) else MISS] += 1
            out["steady"][e][c] = cnt
    srcs = ("census", "v4.3", "v4.5")
    lg = dict(verdicts={s: {v: 0 for v in VERDICTS} for s in srcs}, unresolved={s: [] for s in srcs}, partial={s: [] for s in srcs}, missing=0)
    for f in snap:
        r = byk.get(("l1g", f))
        if not _done(r):
            lg["missing"] += 1; continue
        for s in srcs:
            v = r["payload"]["verdicts"][s]
            lg["verdicts"][s][v] += 1
            if v == "UNRESOLVED":
                lg["unresolved"][s].append(f)
            if v == "PARTIAL":
                lg["partial"][s].append(f)
    out["l1g"] = lg
    out["comparator"] = _comparator(inv, byk)

    # ---------------------------------------------------------------- engines (OC7)
    if len(engines) == 2:
        e1, e2 = engines
        common = sorted(set(pop[e1]) & set(pop[e2]))
        eng = dict(label=ENGINES_LABEL, common=len(common))
        for c in CONTRACTS:
            jc = [f for f in common if per[e1][f]["endpoint"][c]["status"] != MISS and per[e2][f]["endpoint"][c]["status"] != MISS]
            ji = [f for f in jc if per[e1][f]["endpoint"][c]["status"] != NAC and per[e2][f]["endpoint"][c]["status"] != NAC]
            jr = {rn: sum(1 for f in ji if all(info[x][f][c]["regimes"][rn]["R"] is not None for x in (e1, e2))) for rn in REGIMES}
            ct = {}
            for f in jc:
                kk = f"{per[e1][f]['endpoint'][c]['status']} | {per[e2][f]['endpoint'][c]['status']}"
                ct[kk] = ct.get(kk, 0) + 1
            eng[c] = dict(jointly_completed=len(jc), jointly_interval_evaluable=len(ji), jointly_ratio_evaluable=jr, status_crosstab=ct)
        out["engines"] = eng
    if "v4.5" in engines:                                                                       # C1 change 1 (D6 A)
        for t in ("per_model", "summary_rows", "evidence", "layer1", "manifest", "steady"):
            out[t]["v4.5"]["label"] = R1_LABEL
        out["l1g"]["v4.5_column_label"] = R1_LABEL
    return out


def _table(e, c, rn, i, P1, per, info, inv):
    st = {f: per[f]["endpoint"][c]["status"] for f in P1}
    p2 = {f: info[f]["P2"][c] for f in P1}
    p3 = {f: per[f]["P3"][rn] for f in P1}
    p4 = {f: per[f]["P4"][c][rn] for f in P1}
    rc = {f: per[f]["R_class"][c][rn] for f in P1}
    S = {"P1": list(P1), "P2": [f for f in P1 if p2[f] == Y], "P2 not established": [f for f in P1 if p2[f] == U],
         "P4": [f for f in P1 if p4[f] == Y], "P4 not established": [f for f in P1 if p4[f] == U]}
    cnt3 = lambda d: {Y: sum(v == Y for v in d.values()), N: sum(v == N for v in d.values()), U: sum(v == U for v in d.values())}
    srcc = {"reconstruction": 0, "saved record": 0, "none": 0}
    for f in P1:
        srcc[p3[f]["source"] or "none"] += 1
    dis = sorted(f for f in P1 if info[f]["saved_disagreement"]) if rn == ALG else []
    pops = dict(P1=len(P1), P2=cnt3(p2), P3=dict(cnt3({f: p3[f]["member"] for f in P1}), source=srcc, saved_disagreements=dis), P4=cnt3(p4))
    status = {s: {x: sum(1 for f in S[s] if st[f] == x) for x in STATUSES} for s in STRATA}
    U2 = {"P2": S["P2 not established"], "P4": S["P4 not established"]}
    spct = {"P1": {x: dict(value=fs(frac(sum(1 for f in P1 if st[f] == x), len(P1)))) for x in STATUSES}}
    rpct = {"P1": {x: dict(value=fs(frac(sum(1 for f in P1 if rc[f] == x), len(P1)))) for x in RCLS}}
    for s in ("P2", "P4"):
        spct[s] = {x: _pct(None, S[s], U2[s], lambda f, x=x: st[f] == x) for x in STATUSES}
        rpct[s] = {x: _pct(None, S[s], U2[s], lambda f, x=x: rc[f] == x) for x in RCLS}
    bys = {x: {sc: sum(1 for f in P1 if st[f] == x and per[f]["endpoint"][c]["scope_class"] == sc) for sc in SCOPES} for x in STATUSES}
    unr = [f for f in P1 if st[f] == UN]
    ro, rcmb, fbr = {}, {}, {}
    nfb = npu = njd = 0
    for f in unr:
        p = info[f][c]
        rs = [x for x in (p.get("reason") or "").split("; ") if x]
        for x in rs:
            ro[x] = ro.get(x, 0) + 1
        kk = " + ".join(sorted(rs)); rcmb[kk] = rcmb.get(kk, 0) + 1
        if p.get("fallback"):
            nfb += 1
            for x in p["fallback"]:
                fbr[x] = fbr.get(x, 0) + 1
        npu += (p.get("exact_provenance") or {}).get("status") == "unavailable"
        njd += JD in rs
    unresolved = dict(count=len(unr), reasons_overlapping=ro, reason_combinations=rcmb, fallback=nfb, fallback_reasons=fbr,
                      provenance_unavailable=npu, joint_domain_not_established=njd)
    rcls = {s: {x: sum(1 for f in S[s] if rc[f] == x) for x in RCLS} for s in STRATA}
    pooled = {}
    for s in STRATA:
        lo = hi = d = n = 0
        exc = {"projected dimension 0": [0, 0, 0], "no admissible configuration": [0, 0, 0], "not computed": [0, 0, 0]}
        for f in S[s]:
            if st[f] in (MISS, NAC):
                reason = "not computed" if st[f] == MISS else "no admissible configuration"
                exc[reason][0] += 1
                dd = p3[f]["d"]
                if dd is None:
                    exc[reason][2] += 1
                else:
                    exc[reason][1] += dd
                continue
            R = info[f][c]["regimes"][rn]["R"]
            if R is None:
                exc["projected dimension 0"][0] += 1
                continue
            lo += R[0]; hi += R[1]; d += R[2]; n += 1
        pooled[s] = dict(eligible=n, sum_lo=lo, sum_hi=hi, sum_d=d, interval=([fs(Q(lo, d)), fs(Q(hi, d))] if d else None),
                         excluded={k: dict(count=v[0], known_mass=v[1], unknown_mass=v[2]) for k, v in exc.items()})
    tot, prj = {}, {}
    nb = 0
    ret = lost = unrp = rw = cert = dep = chg = zero = 0
    for f in P1:
        if st[f] in (MISS, NAC):
            continue
        p = info[f][c]; g_ = p["regimes"][rn]; nb += 1
        k1 = f"{g_['dim_g'] - g_['dim_h'][1]},{g_['dim_g'] - g_['dim_h'][0]}"
        pc = g_["pi_common"]
        k2 = f"{pc['g'] - pc['h'][1]},{pc['g'] - pc['h'][0]}"
        tot[k1] = tot.get(k1, 0) + 1; prj[k2] = prj.get(k2, 0) + 1
        ret += len(g_["retained"]); lost += len(g_["lost"]); unrp += len(g_["unresolved"]); rw += len(g_["retained_weight_not_moving"])
        cert += len(g_["certificates"]); dep += len(p.get("in_scope") or [])
        chg += len(p.get("dependent_targets_changing_along_L") or [])
        zero += sum(1 for v in (p.get("movement") or {}).values() if v == "identically zero")
    params = dict(retained=ret, lost=lost, unresolved=unrp, retained_weight_not_moving=rw, certificates=cert, dependent_targets=dep,
                  dependent_changing_along_retained=(chg if rn == ALG else None), identically_zero=zero)
    return dict(populations=pops, status=status, status_percent=spct, status_by_scope=bys, unresolved=unresolved, R_classes=rcls,
                R_percent=rpct, pooled=pooled, reductions=dict(blocks=nb, total=tot, projected=prj), parameters=params)


def _provenance(ex, ci, built):
    """C1 change 2: a constructed instance needs the extraction's own hash; a missing one is never a match. An instance
    not constructed carries no extraction hash by design; its required provenance is the record's hash (validated)."""
    if not built:
        return "matches"
    h = (ex or {}).get("sha256")
    return "not recorded" if h is None else ("matches" if h == ci["sha256"] else "differs")


def _instance_view(inv, byk, p):
    r = byk.get(("comparator", p)); ci = inv["comparator"][p]
    if not _done(r):
        return dict(path=p, construction="not run", provenance=None, math_status=None)
    ex = r["payload"]["extraction"]; built = ex is not None and ex.get("status") == "ok"
    return dict(path=p, construction=("constructed" if built else "not constructed"), provenance=_provenance(ex, ci, built),
                math_status=_math_status(r["payload"]))


def _math_status(p):
    ex = p.get("extraction")
    if ex is not None and ex.get("status") != "ok":
        return "not constructible"
    L3 = p.get("L3")
    if L3 is None:
        return "not assessed"
    fails = [nm for b, nm in L3NAMED if L3[b] == "FAIL"]
    if fails:
        return "inconsistent: " + ", ".join(fails)
    if any(L3[b] in ("UNRESOLVED", "PARTIAL") for b, _ in L3NAMED):
        return "unresolved"
    if L3["L3-E"] == "PASS":
        return "equal as rational functions"
    return "status not determined by R5"


def _comparator(inv, byk):
    H = sorted(p for p, ci in inv["comparator"].items() if ci["role"] == "historical")
    LC = sorted(p for p, ci in inv["comparator"].items() if ci["role"] == "local_copy")
    RU = sorted(p for p, ci in inv["comparator"].items() if ci["role"] == "runner")
    fam, cons, hist, lab, ms, prov = {}, {"constructed": 0, "not constructed": 0, "not run": 0}, {"result": 0, "error": 0, "absent": 0}, {}, {}, {"matches": 0, "differs": 0}
    miss = dom = 0
    status_of = {}
    for p in H:
        ci = inv["comparator"][p]
        fam[ci["family"]] = fam.get(ci["family"], 0) + 1
        hist[ci["historical_record"]["status"]] += 1
        r = byk.get(("comparator", p))
        if not _done(r):
            miss += 1; cons["not run"] += 1; continue
        pl = r["payload"]; ex = pl["extraction"]
        built = ex is not None and ex.get("status") == "ok"
        cons["constructed" if built else "not constructed"] += 1
        hr = ci["historical_record"]
        if not built:
            today = (ex or {}).get("error") or ""
            today = today.split("\n", 1)[0]
            k = A2_SAME if (hr["status"] == "error" and hr["first_line"] == today) else A2_DIFF
            lab[k] = lab.get(k, 0) + 1
        elif hr["status"] == "error":
            lab[A2_BUILT] = lab.get(A2_BUILT, 0) + 1
        s = _math_status(pl); ms[s] = ms.get(s, 0) + 1; status_of[p] = s
        pk = _provenance(ex, ci, built)                                   # C1 change 2 (D6 A)
        prov[pk] = prov.get(pk, 0) + 1
        dom += bool(pl.get("domain_flag"))
    contents = {}
    for p in H:
        contents.setdefault(inv["comparator"][p]["content_id"], {})
        if p in status_of:
            contents[inv["comparator"][p]["content_id"]][p] = status_of[p]
    conflicting = [dict(content_id=cid, statuses=dict(sorted(sts.items()))) for cid, sts in sorted(contents.items()) if len(set(sts.values())) > 1]
    lms, lmiss = {}, 0
    for p in LC:
        r = byk.get(("comparator", p))
        if not _done(r):
            lmiss += 1; continue
        s = _math_status(r["payload"]); lms[s] = lms.get(s, 0) + 1
    rprov, rmiss = {"matches": 0, "differs": 0}, 0
    for p in RU:
        r = byk.get(("comparator", p))
        if r is None:
            rmiss += 1; continue
        rprov["matches"] += 1                                           # the record's hash equals the inventory's (validated)
    nd = [dict(path=p, construction=("constructed" if (byk[("comparator", p)]["payload"]["extraction"] or {}).get("status") == "ok" else "not constructed"),
               L3=byk[("comparator", p)]["payload"]["L3"], domain_flag=bool(byk[("comparator", p)]["payload"].get("domain_flag")))
          for p in H if status_of.get(p) == "status not determined by R5"]                     # C1 change 5 (D6 B3)
    extra = dict(not_determined_by_R5=nd) if nd else {}
    return dict(historical=dict(instances=len(H), by_family=fam, construction=cons, historical_record=hist, labels=lab, math_status=ms,
                                provenance=prov, missing=miss, domain_flag=dom), **extra,
                distinct_contents=dict(count=len(contents), conflicting=conflicting),
                contents={cid: dict(sorted(v.items())) for cid, v in sorted(contents.items())},
                local_copies=dict(count=len(LC), math_status=lms, missing=lmiss),
                runner=dict(count=len(RU), provenance=rprov, missing=rmiss))
