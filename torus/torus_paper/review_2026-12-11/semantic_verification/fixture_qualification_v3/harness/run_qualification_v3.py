#!/usr/bin/env python3
"""Corrective fixture qualification of the TORUS semantic-verification harness (v0.3 with amendments A1, A2, A3).

Loads no cohort model. Runs every block on fixture set v2, the mutations and the controls of A2, and writes
results.json with a row per mutation and required block (matched, mismatched or unexecuted). Nothing is dropped.
usage: run_qualification_v3.py FIXDIR OUTDIR --engine45 P --engine44 P --exact P --xreader P --methods P
                               [--julia-extraction JSONL] [--results-name NAME]"""
import argparse, hashlib, importlib.util, json, math, os, re, sys, tempfile
import numpy as np, sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sv_core as sv, sv_contract as sc, sv_export as sx, sv_scan as sg

ap = argparse.ArgumentParser()
ap.add_argument("fixdir"); ap.add_argument("out")
for a in ("engine45", "engine44", "exact", "xreader", "methods"):
    ap.add_argument("--" + a, required=True)
ap.add_argument("--julia-extraction", default=None); ap.add_argument("--results-name", default="results_v3.json")
ap.add_argument("--allow-emulated", action="store_true", help="development only: accept an extraction not of record")
A = ap.parse_args()
H45 = "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52"
H44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
HMETH = "77bf5c17400885fef5e5a031f7e20208ac045992465d143e9afa76efdccc1ed3"
HEXACT = "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470"
HXREAD = "b556a3dfd7ac7723943497f9e4142f80ff0cef375dd5101c80aabff194ce1e68"
HFIX = "8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5"      # fixture set v3
os.makedirs(A.out, exist_ok=True); WD = tempfile.mkdtemp(prefix="svq3_")
F = lambda *p: os.path.join(A.fixdir, "files", *p)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = dict(amendments=["A1", "A2 (with erratum 1)", "A3"], extraction={}, inputs={}, quotations={}, layer1={}, p2={}, p3={}, l1h={}, manifest={}, l2c={}, l1g={}, layer3={}, matrix=[],
           controls={}, loaders={})

# ---------------------------------------------------------------------------------------------- 0. integrity
man = os.path.join(A.fixdir, "FIXTURES_v3.sha256")
if not sv.sha_file(man) == HFIX:
    sys.exit("fixture manifest is not the hashed v3 manifest")
bad = [n for h, n in (l.split() for l in open(man)) if not sv.sha_file(os.path.join(A.fixdir, n)) == h]
if bad:
    sys.exit(f"fixture files changed since hashing: {bad}")
SHA = {os.path.basename(n): h for h, n in (l.split() for l in open(man))}
for path, h in ((A.engine45, H45), (A.engine44, H44), (A.exact, HEXACT), (A.xreader, HXREAD)):
    if not sv.sha_file(path) == h:
        sys.exit(f"not the recorded file: {path}")
E = sv.load_engine(A.engine45, H45); E44 = sv.load_engine(A.engine44, H44, "torus_engine_v44")
spec = importlib.util.spec_from_file_location("exact_census_v01", A.exact); X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
spec = importlib.util.spec_from_file_location("reader_x_r3", A.xreader); XR = importlib.util.module_from_spec(spec); spec.loader.exec_module(XR)
EXP = json.load(open(F("expected_v3.json"))); FIX = EXP["fixtures"]
MV = json.load(open(F("mutations_v3.json")))
JENV, JREC = (sx.read_extraction(A.julia_extraction) if A.julia_extraction else (None, {}))
# A3, section 4: only an extraction made by the hashed v3 script on the owner's machine can count
SCRIPT = os.path.join(HERE, "..", "julia", "extract_models.jl")
OF_RECORD = bool(JENV) and not JENV.get("julia") == "EMULATED" and JENV.get("script_sha256") == sv.sha_file(SCRIPT) \
    and JENV.get("active_project") not in (None, "none")
EXTRACTION_NOTE = None
if JENV is not None and not OF_RECORD:
    EXTRACTION_NOTE = "extraction not of record (emulated, made by another script, or without an active project)"
    if not A.allow_emulated:
        JENV, JREC = None, {}
RES["inputs"] = dict(fixture_manifest=HFIX, engine45=H45, engine44=H44, exact_census=HEXACT, reader_X=HXREAD,
                     julia_extraction=(sv.sha_file(A.julia_extraction) if A.julia_extraction else None), julia_environment=JENV,
                     harness={f: sv.sha_file(os.path.join(HERE, f)) for f in sorted(os.listdir(HERE)) if f.endswith(".py")})
L1 = dict(xreader=XR)

# -------------------------------------------------------------------------------------------- 1. quotations
QUOTES = {
 "K1": r"Function definitions are expanded, assignment rules are substituted, and local parameters are kept distinct from global ones.",
 "K2": r"where $x$ collects the dynamic species, $p$ collects global parameters, local parameters and boundary-species values, $N$ is the stoichiometric matrix, $v_r$ is the kinetic law of reaction $r$, and $V_i$ is the volume of the compartment of species $i$ ($V_i=1$ for species declared in amount units).",
 "K3": r"Reactions that change no dynamic species do not enter \eqref{eq:ode} and are removed.",
 "K4": r"Exponent parameters, such as Hill coefficients, are fixed at their model values before the analysis.",
 "K5": r"Throughout, compartment volumes and the time unit are treated as known.",
 "K6": r"Every parameter, boundary-species value and initial state is unknown.",
 "K7a": r"Models containing events, rate or algebraic rules, assignment rules on dynamic species,",
 "K7b": r"or a dynamic species in an exponent.",
 "K8": r"States are the dynamic species. The unknown parameters are all non-compartment symbols in the kinetic laws. Compartment sizes are known, exponent parameters are fixed at their model values, and all initial conditions are unknown.",
 "K9a": r"Scenario $S_{\mathrm{rel}}$ observes $y_i=c_ix_i$ with unknown scales $c_i$ for every dynamic species; scenario $S_{\mathrm{abs}}$ observes $y_i=x_i$.",
 "K9b": r"The translation is that of BM2-B (Section~\ref{subsec:bm2b}) with exact rational coefficients; a relative measurement is $y_i=c_ix_i$ with an unknown scale $c_i$",
}
norm = lambda s: re.sub(r"\s+", " ", s)
mtext = norm(open(A.methods).read())
RES["quotations"] = dict(file_sha256=sv.sha_file(A.methods), occurrences={k: mtext.count(norm(q)) for k, q in QUOTES.items()})
RES["quotations"]["pass"] = RES["quotations"]["file_sha256"] == HMETH and all(v == 1 for v in RES["quotations"]["occurrences"].values())


# ------------------------------------------------------------------------------------------------ 2. layer 1
def expected_block(s, block, info):
    if block in s["expected"].get("blocks", {}):
        return s["expected"]["blocks"][block]
    if block == "L1-B":
        return "PASS" if info["rules"] else "NOT APPLICABLE"
    return "PASS"


for fid, s in FIX.items():
    for lv in s["levels"]:
        key = f"{fid}_{lv}"; path = F(key + ".xml"); info = sv.sbml_info(path)
        r = sv.run_layer1(E, path, WD, expected=s["expected"], fixed=s["fixed"], targeted=s["targeted"], times=s["times"], **L1)
        grade = {b: dict(verdict=v, expected=expected_block(s, b, info), as_expected=v == expected_block(s, b, info)) for b, v in r["blocks"].items()}
        hd = sum(sum(v.values()) for v in (r.get("hand_disagreements") or {}).values())
        grade["hand"] = dict(disagreements=hd, as_expected=hd == 0)
        if "coverage" in s["expected"]:
            cov = dict(readback_failed=r["readback_failed"],
                       comparisons_formed={b: r["comparisons_formed"].get(b, {}) for b in s["expected"]["coverage"]["comparisons_formed"]})
            grade["coverage"] = dict(reported=cov, expected=s["expected"]["coverage"], as_expected=cov == s["expected"]["coverage"])
        RES["layer1"][key] = dict(grade=grade, sides=r["sides"], readback=r.get("readback"), n_points=r.get("n_points"),
                                  finite_points=r.get("finite_points"), comparisons_formed=r.get("comparisons_formed"),
                                  readback_failed=r.get("readback_failed"), rounding_labels=r.get("rounding_labels"),
                                  R1_R2=r.get("R1-R2"), term_scale_unavailable=r.get("term_scale_unavailable"),
                                  cancellation=r.get("cancellation"), T_r_over_U_r_max=r.get("T_r_over_U_r_max"),
                                  reader_X_equals_libsbml_reader=r.get("reader_X_equals_libsbml_reader"),
                                  stat={b: {p: v for p, v in d.items() if sum(v.values())} for b, d in (r.get("stat") or {}).items()},
                                  notes=sorted(set(r["notes"]))[:6], examples=r.get("examples", [])[:4], removed=r.get("removed_reactions"),
                                  dropped_initial_expressions_R2=r.get("dropped_initial_expressions_R2"))
        try:
            a = E.load(path); E.fix_exponents(a); b = E44.load(path); E44.fix_exponents(b)
            same = a["dyn"] == b["dyn"] and [(x["id"], sp.srepr(x["expr"]), sorted(x["stoich"].items())) for x in a["rxns"]] == \
                [(x["id"], sp.srepr(x["expr"]), sorted(x["stoich"].items())) for x in b["rxns"]]
        except Exception as e:
            same = f"{type(e).__name__}: {e}"
        RES["loaders"][key] = same
        # ---- P3
        for c in sv.valid_compartments(info):
            for fac in (0.5, 3.0):
                cp = sv.copy_with(path, WD, f"P3_{c}_{fac}", lambda m, d, c=c, fac=fac: m.getCompartment(c).setSize(m.getCompartment(c).getSize() * fac))
                r3 = sv.run_layer1(E, cp, WD, expected=s["expected"], fixed=s["fixed"], times=s["times"], tag=f"{key}|P3|{c}|{fac}", **L1)
                RES["p3"][f"{key}|{c}|x{fac}"] = dict(blocks=r3["blocks"], hand=sum(sum(v.values()) for v in (r3.get("hand_disagreements") or {}).values()))
        skipped = [c for c in info["comps"] if c not in sv.valid_compartments(info)]
        if skipped:
            RES["p3"][f"{key}|not perturbed"] = skipped
        # ---- P2
        if any(rx["locals"] for rx in info["reactions"].values()):
            pc = sv.promote_locals(path, WD); pinfo = sv.sbml_info(pc)
            alias = {f"{rid}::{lid}": f"{rid}_{lid}" for rid, rx in info["reactions"].items() for lid in rx["locals"]}
            one_to_one = all(v in pinfo["params"] for v in alias.values()) and len(set(alias.values())) == len(alias) and \
                not any(v in info["params"] for v in alias.values())
            names = sv.sampled_symbols(info, s["fixed"]); eq = True; npts = 0
            for cls in (sv.RoadRunnerSide, sv.CopasiSide):
                o, p_ = cls(path, info), cls(pc, pinfo)
                for fam, cfg, t in sv.points(key + "|P2eq", info, names, n_each=1):
                    o.set(cfg, t); p_.set(cfg, t); ro, rp = o.rates(), p_.rates(); npts += 1
                    eq = eq and all(sv.close(ro[k], rp[k], max(abs(ro[k]), abs(rp[k]))) == "pass" for k in ro)
            res = dict(promoted_ids=alias, one_to_one=one_to_one, equivalent_at_points=eq, points=npts)
            if one_to_one and eq:
                T = sv.TSide(E, path); names2 = sv.sampled_symbols(info, s["fixed"], with_locals=True); st = dict(ok=0, bad=0)
                refs = [sv.RoadRunnerSide(pc, pinfo), sv.CopasiSide(pc, pinfo)]; TSc = sv.TermScale(path, info)
                for fam, cfg, t in sv.points(key + "|P2", info, names2):
                    tr = T.rates(cfg, t); sc_ = {k: (v or 0.0) for k, v in TSc.scales(cfg, t).items()}; td = T.ddt(tr)
                    for R in refs:
                        R.set({alias.get(k, k): v for k, v in cfg.items()}, t); rr_ = R.rates(); rd = R.ddt(T.md["dyn"])
                        ds = sv.deriv_scales(info, list(tr), T.md["dyn"], rr_, [R])
                        for k in tr:
                            st["ok" if sv.close(tr[k], rr_[k], max(sc_[k], abs(tr[k]), abs(rr_[k]))) == "pass" else "bad"] += 1
                        for k in td:
                            st["ok" if sv.close(td[k], rd[k], ds[k]) == "pass" else "bad"] += 1
                res.update(comparisons=st, verdict="PASS" if st["bad"] == 0 and st["ok"] > 0 else "FAIL")
            else:
                res["verdict"] = "PARTIAL"
            RES["p2"][key] = res
        # ---- L1-H
        if info["ia"]:
            rec = dict(configs=0, target_ok=0, target_bad=0, rate_ok=0, rate_bad=0, notes=[],
                       stale_control=dict(targets_that_moved=0, stale_value_rejected=0))
            alld = {d for a in info["ia"].values() for d in a["deps"]}
            deps = sorted(d for d in alld if (d in info["params"] and d not in info["ia"]) or d in info["species"] or d in sv.valid_compartments(info))
            rec["dependencies"] = deps
            ns0 = {n: sv.model_value(info, n) for n in list(info["params"]) + list(info["species"])}
            ns0.update({c: v["size"] for c, v in info["comps"].items() if v["size"] is not None}); ns0["exp"] = math.exp
            for k, fac in enumerate((0.37, 1.9, 4.2)):
                def edit(m, d, fac=fac):
                    for dep in deps:
                        if dep in info["params"]:
                            m.getParameter(dep).setValue(sv.model_value(info, dep) * fac)
                        elif dep in info["comps"]:
                            m.getCompartment(dep).setSize(info["comps"][dep]["size"] * fac)
                        else:
                            sp_ = m.getSpecies(dep)
                            sp_.setInitialConcentration(sp_.getInitialConcentration() * fac) if sp_.isSetInitialConcentration() else sp_.setInitialAmount(sp_.getInitialAmount() * fac)
                cp = sv.copy_with(path, WD, f"H{k}", edit); cinfo = sv.sbml_info(cp); rec["configs"] += 1
                ns = {n: sv.model_value(cinfo, n) for n in list(cinfo["params"]) + list(cinfo["species"])}
                ns.update({c: v["size"] for c, v in cinfo["comps"].items() if v["size"] is not None}); ns["exp"] = math.exp
                want = {t: eval(f, {"__builtins__": {}}, ns) for t, f in s["expected"]["ia_values"].items()}
                stale = {t: eval(f, {"__builtins__": {}}, ns0) for t, f in s["expected"]["ia_values"].items()}
                T = sv.TSide(E, cp)
                for cls in (sv.RoadRunnerSide, sv.CopasiSide):
                    try:
                        R = cls(cp, cinfo, relaxed=False) if cls is sv.CopasiSide else cls(cp, cinfo)
                        if cls is sv.CopasiSide:
                            R.initialise()
                        got = {t: R.value(t) for t in want}
                    except Exception as e:
                        rec["notes"].append(f"{cls.name}: {type(e).__name__}: {str(e)[:80]}"); continue
                    for t in want:
                        rec["target_ok" if sv.close(got[t], want[t], max(abs(got[t]), abs(want[t]))) == "pass" else "target_bad"] += 1
                        if not sv.close(want[t], stale[t], max(abs(want[t]), abs(stale[t]))) == "pass":
                            rec["stale_control"]["targets_that_moved"] += 1
                            if not sv.close(got[t], stale[t], max(abs(got[t]), abs(stale[t]))) == "pass":
                                rec["stale_control"]["stale_value_rejected"] += 1
                    cfg = {n: R.value(n) for n in sv.sampled_symbols(cinfo, s["fixed"])}
                    tr = T.rates(cfg, 0.0); rr_ = R.rates()
                    sc_ = {k: (v or 0.0) for k, v in sv.TermScale(cp, cinfo).scales(cfg, 0.0).items()}
                    for kx in tr:
                        rec["rate_ok" if sv.close(tr[kx], rr_[kx], max(sc_[kx], abs(tr[kx]), abs(rr_[kx]))) == "pass" else "rate_bad"] += 1
            rec["verdict"] = "PASS" if rec["target_bad"] == 0 and rec["rate_bad"] == 0 and rec["target_ok"] > 0 and not rec["notes"] else \
                ("PARTIAL" if rec["notes"] and rec["target_bad"] == 0 and rec["rate_bad"] == 0 else "FAIL")
            RES["l1h"][key] = rec
        # ---- manifest and L2-C
        md = E.load(path); E.fix_exponents(md)
        rows = sc.manifest(info, md)
        want_rows = s["expected"].get("manifest", {})
        diffs = {n: {k: (rows.get(n, {}).get(k), v) for k, v in w.items() if not rows.get(n, {}).get(k) == v} for n, w in want_rows.items()}
        RES["manifest"][key] = dict(summary=sc.manifest_summary(rows), expected_rows_checked=len(want_rows),
                                    differences={n: d for n, d in diffs.items() if d}, absent=sorted(n for n, r_ in rows.items() if r_["absent"]),
                                    non_conforming={n: (r_["verdict"], r_.get("why")) for n, r_ in rows.items() if r_["verdict"] in ("UNDOCUMENTED", "INCONSISTENT")})
        if "l2c" in s["expected"]:
            w = s["expected"]["l2c"]; got = sc.l2c(E, X, md, info, vectorwise=("vectorwise_original_basis" in w))
            chk = {k: (got.get(k), v) for k, v in w.items() if k in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible", "status",
                   "true_dimension_interval", "interval_from_weight_conditions", "diagonal_extension_compatible",
                   "vectorwise_original_basis", "vectorwise_changed_basis")}
            lo, hi = got["true_dimension_interval"]
            chk["analytic dimension within the harness interval"] = (lo <= w["analytic_dimension"] <= hi, True)
            ex = got["exact_witness"]
            chk["exact witness found"] = (ex is not None, bool(w.get("exact_witness_required")))
            if w.get("exact_witness_required") and ex:
                dw = w["exact_witness_direction"]
                chk["exact witness direction as expected"] = (all(n not in ex["direction"] for n in dw["zero_weight"]) and
                                                              all(n in ex["direction"] for n in dw["nonzero_weight"]) and ex["member_of_subspace"], True)
            if "variant_b" in w:
                gb = sc.l2c(E, X, md, info, variant="b")
                chk.update({f"variant_b.{k}": (gb.get(k), v) for k, v in w["variant_b"].items() if not k == "analytic_dimension"})
                if "analytic_dimension" in w["variant_b"]:
                    l_, h_ = gb["true_dimension_interval"]
                    chk["variant_b analytic dimension within the interval"] = (l_ <= w["variant_b"]["analytic_dimension"] <= h_, True)
            chk["basis_invariant"] = (got["basis_invariant"], True)
            steady = sc.l2c(E, X, md, info, mode="steady")
            obs = got["numerical_observation"]
            RES["l2c"][key] = dict(as_expected=all(a == b for a, b in chk.values()), mismatches={k: v for k, v in chk.items() if not v[0] == v[1]},
                                   analytic_dimension=w["analytic_dimension"], harness_interval=[lo, hi], harness_status=got["status"],
                                   interval_from_weight_conditions=got["interval_from_weight_conditions"], exact_witness=ex,
                                   exact_witness_note=got["exact_witness_note"],
                                   numerical_observation=(dict(precision="50 digits", direction=obs["direction"], relation=obs["relation"],
                                                               relative_difference=obs["relative_difference"]) if obs else None),
                                   got={k: got[k] for k in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible", "status",
                                                            "diagonal_extension_compatible", "basis_invariant", "relations")},
                                   steady=dict(d=steady["d"], compatible=steady["compatible"], not_applied=steady["not_applied"], status=steady["status"]))


# ------------------------------------------------------------------------------------------------- 3. L1-G
def engine_status(path):
    try:
        E.analyze(path, np.random.default_rng([20261212, 7]))
        return "ok", None
    except E.Unsupported as e:
        return "skipped", str(e)
    except Exception as e:
        return "error", f"{type(e).__name__}: {e}"[:200]


TABLE = EXP["engine_reason_class"]
L1G = {}
for fid, g in EXP["l1g"].items():
    for lv in g["levels"]:
        key = f"{fid}_{lv}"; path = F(key + ".xml")
        found = sg.scan(path); st, reason = engine_status(path); ec = sg.engine_class(st, reason, TABLE)
        v = sg.verdict(found, ec, g["hand"])
        scanner_ok = sorted(map(tuple, found)) == sorted(map(tuple, g["hand"]))
        engine_ok = ec == g["engine_class"]
        L1G[key] = dict(scanner=found, hand=g["hand"], engine_status=st, engine_reason=reason, engine_class=ec,
                        expected_engine_class=g["engine_class"], verdict=v, expected_verdict=g["expected_verdict"],
                        scanner_as_expected=scanner_ok, engine_as_expected=engine_ok,
                        as_expected=scanner_ok and engine_ok and v == g["expected_verdict"])
RES["l1g"] = L1G


# ------------------------------------------------------------------------------------------------ 4. layer 3
JULIA_BLOCKS = ("L3-C", "L3-D", "L3-E", "L3-F")


def numeric(view, MAP, info, md, path, tag):
    inv = {}
    for role in ("states", "parameters", "gains"):
        for sid, j in MAP[role]:
            if j in inv and not inv[j] == sid:
                return "PARTIAL", None
            inv[j] = sid
    S = {str(x) for e in view["rhs"].values() for x in e.free_symbols}
    if not S <= set(inv) or not set(view["rhs"]) <= set(inv):
        return "PARTIAL", None
    names = sv.sampled_symbols(info, []); st = dict(ok=0, bad=0)
    refs = [sv.RoadRunnerSide(path, info), sv.CopasiSide(path, info)]
    for fam, cfg, t in sv.points(tag, info, names):
        sub = {sp.Symbol(j, positive=True): cfg.get(sid, sv.model_value(info, sid)) for j, sid in inv.items()}
        for R in refs:
            R.set(cfg, t); rd = R.ddt(md["dyn"])
            ds = sv.deriv_scales(info, [r["id"] for r in md["rxns"]], md["dyn"], R.rates(), [R])
            for j, e in view["rhs"].items():
                sid = inv[j]
                if sid not in rd:
                    st["bad"] += 1; continue
                try:
                    jv = float(e.xreplace(sub))
                except Exception:
                    st["bad"] += 1; continue
                st["ok" if sv.close(jv, rd[sid], ds[sid]) == "pass" else "bad"] += 1
    return ("PASS" if st["bad"] == 0 and st["ok"] > 0 else "FAIL"), st


def eval_case(cid):
    c = EXP["julia_cases"][cid]
    text = open(F(c["file"])).read(); MAP = sx.load_map(F(c["map"]))
    path = F(c["model"] + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
    trhs = sx.torus_exact_rhs(E, md, info)
    tsyms = set(trhs) | {str(x) for e in trhs.values() for x in e.free_symbols}
    out = dict(file=c["file"], map=c["map"], notes=[])
    out["L3-A"] = "PASS" if hashlib.sha256(text.encode()).hexdigest() == SHA[c["intended"]] else "FAIL"
    P = sx.parse_jl(text)
    rec = JREC.get(c["file"])
    out["L3-C"], why = sx.l3c(rec, JENV, text); out["julia_missing"] = rec is None
    if why:
        out["notes"].append(f"L3-C: {why}")
    J = sx.julia_view(rec) if out["L3-C"] == "PASS" else None
    out["L3-B"], issues, unmapped = sx.binding(P, MAP, tsyms, md["dyn"]); out["binding_issues"] = issues; out["unmapped"] = unmapped
    fwd = sx.forward(MAP)
    tj = sx.to_julia(trhs, fwd) if (fwd is not None and not unmapped) else None
    # parser reading against TORUS (labelled; never counts for L3-E)
    if tj is None:
        out["E-parser"], out["E-parser flags"] = "PARTIAL", None
    else:
        out["E-parser"], det, out["E-parser flags"] = sx.compare(P, tj)
    out["F-parser"], out["F-parser counts"] = numeric(P, MAP, info, md, path, c["file"] + "|parser") if not out["L3-B"] in ("PARTIAL",) and fwd is not None else ("PARTIAL", None)
    # Julia model
    if J is None:
        for b in ("L3-D", "L3-E", "L3-F"):
            out[b] = "PARTIAL"
        out["L3-D flags"] = out["L3-E flags"] = None
    else:
        same_sets = sorted(P["rhs"]) == sorted(J["rhs"]) and sorted(P["y"]) == sorted(J["y"]) and \
            sorted({str(x) for e in list(P["rhs"].values()) + list(P["y"].values()) for x in e.free_symbols} - set(P["rhs"])) == sorted(J["parameters"])
        d, det, fl = sx.compare(P, J["rhs"], J["den"])
        ys = all(sx.rational_equal(P["y"][k], J["y"][k]) for k in P["y"] if k in J["y"])
        out["L3-D"] = "PASS" if (same_sets and d == "PASS" and ys) else "FAIL"; out["L3-D flags"] = fl
        if tj is None:
            out["L3-E"], out["L3-E flags"] = "PARTIAL", None
        else:
            out["L3-E"], det, out["L3-E flags"] = sx.compare(J, tj)
        out["L3-F"], out["L3-F counts"] = numeric(J, MAP, info, md, path, c["file"] + "|julia") if fwd is not None and not unmapped else ("PARTIAL", None)
    view = J if J is not None else P
    out["outputs_from"] = view["source"]
    probs = sx.check_outputs(view, MAP, c["scenario"], c.get("panel", ()))
    out["L3-G"] = "PASS" if not probs else "FAIL"; out["output_problems"] = probs
    out["L3-H"] = "PASS" if P["calls"] == [sx.CALL] else "FAIL"; out["calls"] = P["calls"]
    rows = sc.manifest(info, md, jl_roles=sx.comparator_roles(view, MAP))
    out["manifest_roles_from"] = view["source"]
    out["manifest"] = {n: r["verdict"] for n, r in rows.items()}
    out["manifest_inconsistent"] = {n: r["why"] for n, r in rows.items() if r["verdict"] == "INCONSISTENT"}
    out["groups"] = dict(extraction=out["L3-C"], source_fidelity=dict(A=out["L3-A"], D=out["L3-D"]),
                         agreement_with_torus=dict(B=out["L3-B"], E=out["L3-E"], F=out["L3-F"], G=out["L3-G"], H=out["L3-H"]))
    if "expect" in c:
        out["expected"] = c["expect"]
        out["matrix"] = {b: ("unexecuted" if (b in JULIA_BLOCKS and out["julia_missing"]) else ("matched" if out[b] == v else "mismatched"))
                         for b, v in c["expect"].items()}
    return out


for cid in EXP["julia_cases"]:
    RES["layer3"][cid] = eval_case(cid)


# ------------------------------------------------------------------------------- 5. mutations and controls
def observe(mu):
    """Observed verdict for each required block of a mutation, and flags raised elsewhere."""
    n = mu["n"]; fx = mu["fixture"]; obs = {}; extra = {}; missing = False
    if n in ("1", "2", "3", "4", "5", "6", "7", "8"):
        s = FIX[fx]; path = F(fx + "_L2V4.xml")
        mut = {"1": "unit_volumes", "2": "flip_hosu", "3": "boundary_dynamic", "5": "swap_local_global", "6": "stoich_sign",
               "7": "time_frozen", "8": "stale_rules"}.get(n)
        tp = sv.copy_with(path, WD, "mut4", lambda m, d: m.removeRuleByVariable("kd")) if n == "4" else None
        r = sv.run_layer1(E, path, WD, mut=mut, t_path=tp, fixed=s["fixed"], targeted=s["targeted"], times=s["times"], **L1)
        obs = dict(r["blocks"])
    elif n in ("9", "10", "11"):
        path = F(fx + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
        if n == "9":
            md["kinds"]["c1"] = "parameter"; rows = sc.manifest(info, md)
        elif n == "10":
            md["fixed_exponent_params"] = list(md.get("fixed_exponent_params", [])) + ["k1"]; rows = sc.manifest(info, md)
        else:
            rows = sc.manifest(info, md, drop_ia=("p2",))
        for k in mu["required"]:
            sym = k.split(":")[1]
            if n == "11":
                w = FIX[fx]["expected"]["manifest"][sym]
                obs[k] = "differs from the expected row" if any(not rows[sym].get(a) == b for a, b in w.items()) else "same as the expected row"
            else:
                obs[k] = rows[sym]["verdict"]
    elif n == "16":
        path = F(fx + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
        g = sc.l2c(E, X, md, info, vectorwise=True)
        obs["L2-C invariance"] = "invariance check fails" if not g["vectorwise_invariant"] else "invariance check passes"
        extra["subspace computation invariant"] = g["basis_invariant"]
    elif n == "17":
        path = F(fx + "_L3V1.xml")
        cp = sv.copy_with(path, WD, "noevents", lambda m, d: [m.removeEvent(0) for _ in range(m.getNumEvents())])
        st, reason = engine_status(cp); ec = sg.engine_class(st, reason, TABLE)
        obs["L1-G"] = sg.verdict(sg.scan(path), ec, EXP["l1g"][fx]["hand"])
        extra["engine status on the copy"] = st
    else:
        r = RES["layer3"][fx] if fx in RES["layer3"] else eval_case(fx); missing = r["julia_missing"]
        for k in mu["required"]:
            if k.startswith("manifest:"):
                sym = k.split(":")[1]
                obs[k] = ("no INCONSISTENT" if not r["manifest_inconsistent"] else "INCONSISTENT for " + ", ".join(sorted(r["manifest_inconsistent"]))) \
                    if sym == "any" else r["manifest"].get(sym)
            else:
                obs[k] = r[k]
        extra = {b: r[b] for b in ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H", "E-parser") if b not in mu["required"]}
        extra["manifest INCONSISTENT"] = sorted(r["manifest_inconsistent"])
    rows = []
    for k, v in mu["required"].items():
        o = obs.get(k)
        outcome = "unexecuted" if (missing and k in JULIA_BLOCKS) else ("matched" if o == v else "mismatched")
        rows.append(dict(n=n, what=mu["what"], block=k, expected=v, observed=o, outcome=outcome))
    return rows, extra


for mu in MV["mutations"]:
    try:
        rows, extra = observe(mu)
    except Exception as e:
        rows, extra = [dict(n=mu["n"], what=mu["what"], block=k, expected=v, observed=f"HARNESS ERROR {type(e).__name__}: {e}"[:200],
                            outcome="mismatched") for k, v in mu["required"].items()], {}
    for r_ in rows:
        r_["elsewhere"] = extra
    RES["matrix"] += rows

# controls of A2 on F01_assembly_volume
s01 = FIX["F01_assembly_volume"]; p01 = F("F01_assembly_volume_L2V4.xml")
run01 = lambda **kw: sv.run_layer1(E, p01, WD, fixed=s01["fixed"], targeted=s01["targeted"], times=s01["times"], **L1, **kw)
plain = run01()
CTRL = {
 "C-O1a": (dict(inj={"zero_rate": "r1"}), {}),
 "C-O1b": (dict(inj={"inflate_Tr": 1e12}, r2_perturb=("r1", 1e-4)), dict(r2_perturb=("r1", 1e-4))),
 "C-O1c": (dict(inj={"scale_expr": ("r1", 1e-4), "inflate_Tr": 1e12}), {}),
 "C-B1": (dict(inj={"band_double": ("r1", 5e-8)}), None),
 "C-B2": (dict(inj={"scale_expr": ("r1", 5e-8)}), None),
}
for c in MV["controls"]:
    n = c["n"]; obs = {}
    if n in CTRL:
        kw, kw_without = CTRL[n]
        r = run01(**kw)
        obs["L1-C"] = r["blocks"]["L1-C"]; obs["L1-D"] = r["blocks"]["L1-D"]
        obs["R1-R2 (L1-C)"] = r["R1-R2"]["L1-C"]
        obs["rounding labels in L1-C"] = r["rounding_labels"]["L1-C"]; obs["rounding labels in L1-D"] = r["rounding_labels"]["L1-D"]
        if kw_without is not None:
            w = run01(**kw_without) if kw_without else plain
            obs["invariance of R1-R2"] = "unchanged" if (w["stat"]["L1-C"]["R1~R2"] == r["stat"]["L1-C"]["R1~R2"]) else "changed"
        if n == "C-O1c":                                   # A3: T_r enters no acceptance decision
            w2 = run01(inj={"scale_expr": ("r1", 1e-4)})
            obs["block verdicts without the T_r inflation"] = "unchanged" if w2["blocks"] == r["blocks"] else f"changed: {w2['blocks']}"
        extra = dict(blocks=r["blocks"], T_r_over_U_r_max=r.get("T_r_over_U_r_max"))
    else:                                            # C-D1, the domain flag
        r = RES["layer3"]["FX3_S_abs"]
        fmt = lambda f: "none" if f == {} else (None if f is None else "; ".join(sorted(set(f.values()))))
        obs = {"E-parser flag": fmt(r["E-parser flags"]), "L3-D flag": fmt(r["L3-D flags"]), "L3-E flag": fmt(r["L3-E flags"])}
        extra = {}
    rows = []
    for k, v in c["required"].items():
        o = obs.get(k)
        if k.startswith("rounding labels"):
            ok = isinstance(o, int) and o >= 1
        else:
            ok = o == v
        missing = n == "C-D1" and k in ("L3-D flag", "L3-E flag") and RES["layer3"]["FX3_S_abs"]["julia_missing"]
        rows.append(dict(n=n, what=c["what"], block=k, expected=v, observed=o, outcome="unexecuted" if missing else ("matched" if ok else "mismatched")))
    RES["controls"][n] = dict(rows=rows, elsewhere=extra)
    RES["matrix"] += rows

# ------------------------------------------------------------------------------------------------ 6. verdict
fails = []
for k, v in RES["layer1"].items():
    for b, g in v["grade"].items():
        if not g["as_expected"]:
            fails.append(f"layer 1 {k} {b}: {g.get('verdict', g)}")
    if v["reader_X_equals_libsbml_reader"] is False:
        fails.append(f"layer 1 {k}: reader X and the libSBML reader differ")
fails += [f"loader {k}: v4.4 and v4.5 differ" for k, v in RES["loaders"].items() if v is not True]
fails += [f"P3 {k}: {v['blocks']} hand {v['hand']}" for k, v in RES["p3"].items() if isinstance(v, dict) and not (all(x in ("PASS", "NOT APPLICABLE") for x in v["blocks"].values()) and v["hand"] == 0)]
fails += [f"P2 {k}: {v['verdict']}" for k, v in RES["p2"].items() if not v["verdict"] == "PASS"]
fails += [f"L1-H {k}: {v['verdict']}" for k, v in RES["l1h"].items() if not v["verdict"] == "PASS"]
fails += [f"manifest {k}: {v['differences']}" for k, v in RES["manifest"].items() if v["differences"]]
fails += [f"L2-C {k}: {v['mismatches']}" for k, v in RES["l2c"].items() if not v["as_expected"]]
fails += [f"L1-G {k}: scanner {v['scanner']} engine {v['engine_status']} {v['engine_reason']} verdict {v['verdict']}" for k, v in RES["l1g"].items() if not v["as_expected"]]
l3rows = [dict(n=cid, block=b, expected=v, observed=r[b], outcome=o) for cid, r in RES["layer3"].items() if "matrix" in r for b, (v, o) in
          ((b, (r["expected"][b], o)) for b, o in r["matrix"].items())]
RES["layer3_matrix"] = l3rows
jfiles = sorted({c["file"] for c in EXP["julia_cases"].values()})
RES["extraction"] = dict(environment_record=JENV is not None, records=len(JREC), expected_files=len(jfiles),
                         ok=[f for f in jfiles if JREC.get(f, {}).get("status") == "ok"],
                         missing=[f for f in jfiles if f not in JREC], not_ok=[f for f in jfiles if f in JREC and not JREC[f].get("status") == "ok"],
                         StructuralIdentifiability=(JENV or {}).get("StructuralIdentifiability"))
RES["extraction"]["complete"] = RES["extraction"]["environment_record"] and len(RES["extraction"]["ok"]) == len(jfiles)
if not RES["extraction"]["complete"]:
    fails.append(f"Julia extraction incomplete: {len(RES['extraction']['ok'])} of {len(jfiles)} records ok, environment record {RES['extraction']['environment_record']}")
fails += [f"layer 3 {x['n']} {x['block']}: {x['observed']} (expected {x['expected']})" for x in l3rows if x["outcome"] == "mismatched"]
mism = [x for x in RES["matrix"] if x["outcome"] == "mismatched"]
unexe = [x for x in RES["matrix"] + l3rows if x["outcome"] == "unexecuted"]
RES["verdict"] = dict(quotations=RES["quotations"]["pass"], fixture_results_not_as_expected=fails,
                      mutation_and_control_rows=dict(matched=sum(1 for x in RES["matrix"] if x["outcome"] == "matched"),
                                                     mismatched=len(mism), unexecuted=sum(1 for x in RES["matrix"] if x["outcome"] == "unexecuted")),
                      unexecuted_rows=len(unexe),
                      extraction_note=EXTRACTION_NOTE,
                      qualification=("DEVELOPMENT ONLY: extraction not of record" if EXTRACTION_NOTE else
                                     "PASSED" if (RES["quotations"]["pass"] and not fails and not mism and not unexe) else "NOT PASSED"))
json.dump(RES, open(os.path.join(A.out, A.results_name), "w"), indent=1, default=str)

# ------------------------------------------------------------------------------------------------ summary
P = print
P("quotations:", "PASS" if RES["quotations"]["pass"] else "FAIL")
P("Julia extraction:", {k: v for k, v in RES["extraction"].items() if not k == "ok"}, "ok:", len(RES["extraction"]["ok"]))
kmax = max((v2["max_kappa"] for v in RES["layer1"].values() for d in (v["cancellation"] or {}).values() for v2 in d.values()), default=None)
tso = sum(v2["term_scale_only"] for v in RES["layer1"].values() for d in (v["cancellation"] or {}).values() for v2 in d.values())
P("cancellation: largest kappa", kmax, "| comparisons agreeing only under the term scale", tso,
  "| largest T_r/U_r", max((v["T_r_over_U_r_max"] or 0) for v in RES["layer1"].values()))
nb = sum(1 for v in RES["layer1"].values() for b in v["grade"] if b.startswith("L1-"))
ok = sum(1 for v in RES["layer1"].values() for b, g in v["grade"].items() if b.startswith("L1-") and g["as_expected"])
P(f"layer 1: {ok} of {nb} block results as expected over {len(RES['layer1'])} files")
P("L1-G:", sum(1 for v in RES["l1g"].values() if v["as_expected"]), "of", len(RES["l1g"]), "files as expected")
P("L2-C:", sum(1 for v in RES["l2c"].values() if v["as_expected"]), "of", len(RES["l2c"]))
P("manifest files with differences:", [k for k, v in RES["manifest"].items() if v["differences"]])
for cid, r in RES["layer3"].items():
    P(f"layer 3 {cid:12s}", {b: r[b] for b in ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "E-parser", "F-parser", "L3-G", "L3-H")},
      "flags", r.get("E-parser flags"), r.get("L3-D flags"), r.get("L3-E flags"))
for x in RES["matrix"]:
    P(f"  {x['n']:>6} {x['block']:<28} expected {str(x['expected']):<22} observed {str(x['observed'])[:60]:<40} {x['outcome']}")
P("QUALIFICATION:", RES["verdict"]["qualification"], RES["verdict"]["mutation_and_control_rows"], "unexecuted rows (all):", len(unexe))
for f in fails:
    P("   ", f)
