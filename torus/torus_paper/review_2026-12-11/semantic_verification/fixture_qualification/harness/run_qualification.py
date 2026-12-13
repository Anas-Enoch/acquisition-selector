#!/usr/bin/env python3
"""Fixture qualification of the TORUS semantic-verification harness (v0.3, section 7, with amendment A1).

Loads no cohort model. Reads the hashed fixtures and their hand-derived expected results, runs every block on them,
runs the mutations, and writes results.json. A fixture or mutation that does not give its expected result is
reported as such; nothing is dropped or reclassified.
usage: run_qualification.py FIXTURE_DIR OUT_DIR --engine45 P --engine44 P --exact P --xreader P --methods P
                            [--scale-rule v0.3|A2-proposed] [--results-name NAME.json]
The run of record uses --scale-rule v0.3 (the specification as approved)."""
import argparse, hashlib, importlib.util, itertools, json, math, os, re, sys, tempfile
import libsbml, sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sv_core as sv, sv_contract as sc, sv_export as sx

ap = argparse.ArgumentParser()
ap.add_argument("fixdir"); ap.add_argument("out")
for a in ("engine45", "engine44", "exact", "xreader", "methods"):
    ap.add_argument("--" + a, required=True)
ap.add_argument("--scale-rule", default="v0.3", choices=sv.SCALE_RULES); ap.add_argument("--results-name", default="results.json")
A = ap.parse_args(); RULE = A.scale_rule
H45 = "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52"
H44 = "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"
HMETH = "77bf5c17400885fef5e5a031f7e20208ac045992465d143e9afa76efdccc1ed3"
HEXACT = "857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470"      # exact census v0.1 (weight constraints)
HXREAD = "b556a3dfd7ac7723943497f9e4142f80ff0cef375dd5101c80aabff194ce1e68"      # exact census v0.2 R3 (reader X)
os.makedirs(A.out, exist_ok=True); WD = tempfile.mkdtemp(prefix="svq_")
RES = dict(scale_rule=RULE, inputs={}, quotations={}, layer1={}, p2={}, p3={}, l1h={}, manifest={}, l2c={}, layer3={}, mutations=[], loaders={},
           not_run_as_specified={})
F = lambda *p: os.path.join(A.fixdir, "files", *p)

# ---------------------------------------------------------------------------------------------- 0. integrity
bad = []
for line in open(os.path.join(A.fixdir, "FIXTURES.sha256")):
    h, name = line.split(); p = os.path.join(A.fixdir, name)
    if not sv.sha_file(p) == h:
        bad.append(name)
RES["inputs"] = dict(fixture_manifest_sha256=sv.sha_file(os.path.join(A.fixdir, "FIXTURES.sha256")), fixture_files_changed=bad,
                     engine45=sv.sha_file(A.engine45), engine44=sv.sha_file(A.engine44), exact_census=sv.sha_file(A.exact),
                     reader_X=sv.sha_file(A.xreader),
                     harness={f: sv.sha_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), f))
                              for f in ("sv_core.py", "sv_contract.py", "sv_export.py", "run_qualification.py")})
if bad:
    print("fixture files changed since hashing:", bad); sys.exit(1)
E = sv.load_engine(A.engine45, H45); E44 = sv.load_engine(A.engine44, H44, "torus_engine_v44")
if not (sv.sha_file(A.exact) == HEXACT and sv.sha_file(A.xreader) == HXREAD):
    print("exact-census module or reader X is not the recorded file"); sys.exit(1)
spec = importlib.util.spec_from_file_location("exact_census_v01", A.exact); X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
spec = importlib.util.spec_from_file_location("reader_x_r3", A.xreader); XR = importlib.util.module_from_spec(spec); spec.loader.exec_module(XR)
L1 = dict(xreader=XR, scale_rule=RULE)
EXP = json.load(open(F("expected.json"))); FIX = EXP["fixtures"]; MUT = json.load(open(F("mutations.json")))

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
RES["quotations"] = dict(file_sha256=sv.sha_file(A.methods), hash_as_specified=sv.sha_file(A.methods) == HMETH,
                         occurrences={k: mtext.count(norm(q)) for k, q in QUOTES.items()})
RES["quotations"]["pass"] = RES["quotations"]["hash_as_specified"] and all(v == 1 for v in RES["quotations"]["occurrences"].values())

# ------------------------------------------------------------------------- expectations for layer-1 blocks
BLOCK_OVERRIDE = {"F03c_zero_size": {"L1-D": "PARTIAL"}}      # from the hashed note of that fixture; nothing else was written


def expected_block(fid, block, info):
    if block == "L1-B":
        return "PASS" if info["rules"] else "NOT APPLICABLE"
    return BLOCK_OVERRIDE.get(fid, {}).get(block, "PASS")


def grade(fid, r, info):
    rows = {}
    for b, v in r["blocks"].items():
        e = expected_block(fid, b, info)
        written = b in BLOCK_OVERRIDE.get(fid, {}) or not fid == "F03c_zero_size"
        rows[b] = dict(verdict=v, expected=e, as_expected=v == e, expectation_written=written)
    hd = r.get("hand_disagreements") or {}
    rows["hand"] = dict(disagreements=sum(sum(v.values()) for v in hd.values()), as_expected=sum(sum(v.values()) for v in hd.values()) == 0)
    return rows

# ------------------------------------------------------------ 2. layer 1, pass P1; loaders; 3. P2; 4. P3; 5. L1-H
for fid, s in FIX.items():
    for lv in s["levels"]:
        key = f"{fid}_{lv}"; path = F(key + ".xml"); info = sv.sbml_info(path)
        r = sv.run_layer1(E, path, WD, expected=s["expected"], fixed=s["fixed"], targeted=s["targeted"], times=s["times"], **L1)
        RES["layer1"][key] = dict(grade=grade(fid, r, info), sides=r["sides"], readback=r.get("readback"), n_points=r.get("n_points"),
                                  compartment_sizes_held={k: {c: sorted(set([v[c]]))[0] for c in v} for k, v in (r.get("compartment_sizes_held") or {}).items()},
                                  reader_X_equals_libsbml_reader=r.get("reader_X_equals_libsbml_reader"), l1f_reader=r.get("L1-F reader"),
                                  stat={b: {p: v for p, v in d.items() if sum(v.values())} for b, d in (r.get("stat") or {}).items()},
                                  finite_points=r.get("finite_points"), notes=sorted(set(r["notes"]))[:6], examples=r.get("examples", [])[:4],
                                  sets=r.get("sets"), removed=r.get("removed_reactions"), dropped_initial_expressions_R2=r.get("dropped_initial_expressions_R2"))
        # the two engine versions must give the same symbolic model
        try:
            a = E.load(path); E.fix_exponents(a); b = E44.load(path); E44.fix_exponents(b)
            same = a["dyn"] == b["dyn"] and [(x["id"], sp.srepr(x["expr"]), sorted(x["stoich"].items())) for x in a["rxns"]] == \
                [(x["id"], sp.srepr(x["expr"]), sorted(x["stoich"].items())) for x in b["rxns"]]
        except Exception as e:
            same = f"{type(e).__name__}: {e}"
        RES["loaders"][key] = same
        # ---- P3: valid compartments, size x 0.5 and x 3, every side reloads the copy
        for c in sv.valid_compartments(info):
            for fac in (0.5, 3.0):
                cp = sv.copy_with(path, WD, f"P3_{c}_{fac}", lambda m, d, c=c, fac=fac: m.getCompartment(c).setSize(m.getCompartment(c).getSize() * fac))
                r3 = sv.run_layer1(E, cp, WD, expected=s["expected"], fixed=s["fixed"], times=s["times"], tag=f"{key}|P3|{c}|{fac}", **L1)
                RES["p3"][f"{key}|{c}|x{fac}"] = dict(blocks=r3["blocks"], hand=sum(sum(v.values()) for v in (r3.get("hand_disagreements") or {}).values()))
        skipped = [c for c in info["comps"] if c not in sv.valid_compartments(info)]
        if skipped:
            RES["p3"][f"{key}|not perturbed"] = skipped
        # ---- P2: local parameters, references on a promoted copy after an equivalence check
        if any(rx["locals"] for rx in info["reactions"].values()):
            pc = sv.promote_locals(path, WD); pinfo = sv.sbml_info(pc)
            alias = {f"{rid}::{lid}": f"{rid}_{lid}" for rid, rx in info["reactions"].items() for lid in rx["locals"]}
            one_to_one = all(v in pinfo["params"] for v in alias.values()) and len(set(alias.values())) == len(alias) and \
                not any(v in info["params"] for v in alias.values())
            names = sv.sampled_symbols(info, s["fixed"])
            eq = True; npts = 0
            for cls in (sv.RoadRunnerSide, sv.CopasiSide):
                o, p_ = cls(path, info), cls(pc, pinfo)
                for fam, cfg, t in sv.points(key + "|P2eq", info, names, n_each=1):
                    o.set(cfg, t); p_.set(cfg, t); ro, rp = o.rates(), p_.rates(); npts += 1
                    eq = eq and all(sv.close(ro[k], rp[k], max(abs(ro[k]), abs(rp[k]))) == "pass" for k in ro)
            res = dict(promoted_ids=alias, one_to_one=one_to_one, equivalent_at_points=eq, points=npts)
            if one_to_one and eq:
                T = sv.TSide(E, path); names2 = sv.sampled_symbols(info, s["fixed"], with_locals=True)
                st = dict(ok=0, bad=0)
                refs = [sv.RoadRunnerSide(pc, pinfo), sv.CopasiSide(pc, pinfo)]
                for fam, cfg, t in sv.points(key + "|P2", info, names2):
                    tr = T.rates(cfg, t); sc_ = T.rate_scales(cfg, t); td = T.ddt(tr)
                    for R in refs:
                        R.set({alias.get(k, k): v for k, v in cfg.items()}, t); rr_ = R.rates(); rd = R.ddt(T.md["dyn"])
                        ds = sv.deriv_scales(info, list(tr), T.md["dyn"], rr_, [R])
                        for k in tr:
                            st["ok" if sv.close(tr[k], rr_[k], sv.pair_scale(RULE, sc_[k], tr[k], rr_[k])) == "pass" else "bad"] += 1
                        for k in td:
                            st["ok" if sv.close(td[k], rd[k], ds[k]) == "pass" else "bad"] += 1
                res.update(comparisons=st, verdict="PASS" if st["bad"] == 0 and st["ok"] > 0 else "FAIL")
            else:
                res["verdict"] = "PARTIAL"
            RES["p2"][key] = res
        # ---- L1-H: constrained configurations; dependencies written into a copy, every side loads the copy, the
        #      references evaluate the assignment at load (amendment A1, part C)
        if info["ia"]:
            rec = dict(configs=0, target_ok=0, target_bad=0, rate_ok=0, rate_bad=0, notes=[], dependencies=None,
                       stale_control=dict(targets_that_moved=0, stale_value_rejected=0))
            alld = {d for a in info["ia"].values() for d in a["deps"]}
            deps = sorted(d for d in alld if (d in info["params"] and d not in info["ia"]) or d in info["species"]
                          or d in sv.valid_compartments(info))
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
                        if not sv.close(want[t], stale[t], max(abs(want[t]), abs(stale[t]))) == "pass":     # supplementary control
                            rec["stale_control"]["targets_that_moved"] += 1
                            if not sv.close(got[t], stale[t], max(abs(got[t]), abs(stale[t]))) == "pass":
                                rec["stale_control"]["stale_value_rejected"] += 1
                    cfg = {n: R.value(n) for n in sv.sampled_symbols(cinfo, s["fixed"])}
                    tr = T.rates(cfg, 0.0); sc_ = T.rate_scales(cfg, 0.0); rr_ = R.rates()
                    for kx in tr:
                        rec["rate_ok" if sv.close(tr[kx], rr_[kx], sv.pair_scale(RULE, sc_[kx], tr[kx], rr_[kx])) == "pass" else "rate_bad"] += 1
            rec["verdict"] = "PASS" if rec["target_bad"] == 0 and rec["rate_bad"] == 0 and rec["target_ok"] > 0 and not rec["notes"] else \
                ("PARTIAL" if rec["notes"] and rec["target_bad"] == 0 and rec["rate_bad"] == 0 else "FAIL")
            RES["l1h"][key] = rec
        # ---- layer 2: manifest and L2-C
        md = E.load(path); E.fix_exponents(md)
        rows = sc.manifest(info, md)
        want_rows = s["expected"].get("manifest", {})
        diffs = {n: {k: (rows.get(n, {}).get(k), v) for k, v in w.items() if not rows.get(n, {}).get(k) == v} for n, w in want_rows.items()}
        RES["manifest"][key] = dict(summary=sc.manifest_summary(rows), expected_rows_checked=len(want_rows),
                                    differences={n: d for n, d in diffs.items() if d},
                                    non_conforming={n: (r_["verdict"], r_.get("why")) for n, r_ in rows.items() if r_["verdict"] in ("UNDOCUMENTED", "INCONSISTENT")})
        if "l2c" in s["expected"]:
            w = s["expected"]["l2c"]; got = sc.l2c(E, X, md, info, vectorwise=("vectorwise_original_basis" in w))
            chk = {k: (got.get(k), v) for k, v in w.items() if k in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible", "status",
                   "true_dimension_interval", "diagonal_extension_compatible", "vectorwise_original_basis", "vectorwise_changed_basis")}
            if w.get("witness_required"):
                chk["witness_found"] = (got["witness"] is not None, True)
            if "variant_b" in w:
                gb = sc.l2c(E, X, md, info, variant="b")
                chk.update({f"variant_b.{k}": (gb.get(k), v) for k, v in w["variant_b"].items()})
            chk["basis_invariant"] = (got["basis_invariant"], True)
            steady = sc.l2c(E, X, md, info, mode="steady")
            RES["l2c"][key] = dict(as_expected=all(a == b for a, b in chk.values()), mismatches={k: v for k, v in chk.items() if not v[0] == v[1]},
                                   got={k: got[k] for k in ("d", "compatible", "dpi", "dpi_compatible", "support", "support_compatible", "status", "true_dimension_interval",
                                                            "diagonal_extension_compatible", "basis_invariant", "relations", "auxiliary_symbols", "witness")},
                                   steady=dict(d=steady["d"], compatible=steady["compatible"], not_applied=steady["not_applied"], status=steady["status"]))


# --------------------------------------------------------------------------------------------- 7. layer 3
def bijection_equal(J, T):
    """Equality of the two systems up to a one-to-one renaming of states and of parameters (small systems only)."""
    js, ts = list(J), list(T)
    jp = sorted({str(x) for e in J.values() for x in e.free_symbols} - set(js)); tp = sorted({str(x) for e in T.values() for x in e.free_symbols} - set(ts))
    if not (len(js) == len(ts) and len(jp) == len(tp)) or len(js) > 5 or len(jp) > 6:
        return None
    for ps in itertools.permutations(ts):
        for pp in itertools.permutations(tp):
            ren = {sp.Symbol(a, positive=True): sp.Symbol(b, positive=True) for a, b in list(zip(js, ps)) + list(zip(jp, pp))}
            if all(sx.rational_equal(J[a].xreplace(ren), T[b]) for a, b in zip(js, ps)):
                return True
    return False


REC = ("L3-C", "L3-D", "L3-E", "L3-F")      # need the Julia-side extraction (v0.2 Part IV, v0.3 section 4.1): PARTIAL here
PARSER = ("L3-A", "L3-B", "E-parser", "F-parser", "L3-G", "L3-H")


def layer3(fn, text, original_sha=None):
    """Blocks L3-C to L3-F are defined on the model Julia constructs and are PARTIAL without it. "E-parser" and "F-parser"
    are the same comparisons made on the source text as read by an independent parser; they are not L3-E and L3-F."""
    meta = EXP["julia"][fn]; je = EXP["julia_expected"][fn.split("_")[0]]
    path = F(meta["model"] + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
    out = {"L3-A": "PASS" if (original_sha is None or hashlib.sha256(text.encode()).hexdigest() == original_sha) else "FAIL", "notes": []}
    out.update({b: "PARTIAL" for b in REC})
    try:
        P = sx.parse_jl(text)
    except Exception as e:
        out.update({"L3-B": "FAIL", "E-parser": "PARTIAL", "F-parser": "PARTIAL", "L3-G": "PARTIAL", "L3-H": "PARTIAL"}); out["notes"].append(str(e)); return out, None
    roles, unmapped, collisions = sx.comparator_roles(P, info, md)
    Trhs = sx.torus_exact_rhs(E, md, info); Hrhs = sx.hand_rhs(je)
    tparams = sorted({str(x) for e in Trhs.values() for x in e.free_symbols} - set(Trhs))
    jparams = sorted({str(x) for e in P["rhs"].values() for x in e.free_symbols if str(x).startswith("p_")})
    out["L3-B"] = "PASS" if (not unmapped and not collisions and sorted("x_" + s for s in md["dyn"]) == sorted(P["states"]) and tparams == jparams) else "FAIL"
    out["unmapped"], out["parameters_file"], out["parameters_torus"] = unmapped, jparams, tparams
    out["hand_equals_T"] = sorted(Hrhs) == sorted(Trhs) and all(sx.rational_equal(Hrhs[k], Trhs[k]) for k in Trhs)
    if not unmapped:
        eq = all(k in P["rhs"] and sx.rational_equal(P["rhs"][k], Trhs[k]) for k in Trhs)
        out["E-parser"] = "PASS" if eq else "FAIL"
        out["hand_equals_parser"] = all(k in P["rhs"] and sx.rational_equal(P["rhs"][k], Hrhs[k]) for k in Hrhs)
        out["domain_flags"] = {k: f for k in Trhs if k in P["rhs"] for f in [sx.domain_factor(P["rhs"][k], Trhs[k])] if f} if eq else None
    else:
        b = bijection_equal(P["rhs"], Trhs)
        out["E-parser"] = "PASS" if b else "FAIL" if b is False else "PARTIAL"
        out["notes"].append("names do not follow the naming rule; compared up to a one-to-one renaming")
    probs = sx.check_outputs(P, meta["scenario"], md["dyn"], je.get("panel", ())) if not unmapped else ["outputs not checked: unmapped symbols"]
    out["L3-G"] = "PASS" if not probs else ("PARTIAL" if unmapped else "FAIL"); out["output_problems"] = probs
    out["L3-H"] = "PASS" if P["calls"] == [sx.CALL] else "FAIL"; out["calls"] = P["calls"]
    if not unmapped and not collisions:
        names = sv.sampled_symbols(info, []); st = dict(ok=0, bad=0)
        refs = [sv.RoadRunnerSide(path, info), sv.CopasiSide(path, info)]
        for fam, cfg, t in sv.points(fn, info, names):
            sub = {}
            for sname, sym in P["symbols"].items():
                sid = sname[2:].replace("__", "::")
                if sname.startswith(("x_", "p_")) and (sid in cfg or sv.model_value(info, sid) is not None):
                    sub[sym] = cfg.get(sid, sv.model_value(info, sid))
            for R in refs:
                R.set(cfg, t); rd = R.ddt(md["dyn"])
                ds = sv.deriv_scales(info, [r["id"] for r in md["rxns"]], md["dyn"], R.rates(), [R])
                for sid in md["dyn"]:
                    try:
                        jv = float(P["rhs"]["x_" + sid].xreplace(sub))
                    except Exception:
                        st["bad"] += 1; continue
                    st["ok" if sv.close(jv, rd[sid], ds[sid]) == "pass" else "bad"] += 1
        out["F-parser"] = "PASS" if st["bad"] == 0 and st["ok"] > 0 else "FAIL"; out["F-parser counts"] = st
    else:
        out["F-parser"] = "PARTIAL"
    return out, roles


SHA = {l.split()[1].split("/")[-1]: l.split()[0] for l in open(os.path.join(A.fixdir, "FIXTURES.sha256"))}
for fn in EXP["julia"]:
    o, roles = layer3(fn, open(F(fn)).read(), SHA[fn])
    meta = EXP["julia"][fn]; path = F(meta["model"] + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
    rows = sc.manifest(info, md, jl_roles=roles) if roles is not None else {}
    o["manifest_inconsistent"] = {n: r["why"] for n, r in rows.items() if r["verdict"] == "INCONSISTENT"}
    o["parser_based_as_expected"] = all(o[b] == "PASS" for b in PARSER) and not o["manifest_inconsistent"] and \
        o.get("hand_equals_T") is True and o.get("hand_equals_parser") is True
    RES["layer3"][fn] = o

# -------------------------------------------------------------------------------------------- 8. mutations
def run_mut(mu):
    n = mu["n"]; fx = mu["fixture"]
    if n in ("1", "2", "3", "5", "6", "7", "4", "8"):
        s = FIX[fx]; path = F(fx + "_L2V4.xml"); kw = dict(expected=None, fixed=s["fixed"], targeted=s["targeted"], times=s["times"])
        mut = {"1": "unit_volumes", "2": "flip_hosu", "3": "boundary_dynamic", "5": "swap_local_global", "6": "stoich_sign", "7": "time_frozen"}.get(n)
        tp = None
        if n == "4":
            tp = sv.copy_with(path, WD, "mut4", lambda m, d: m.removeRuleByVariable("kd"))
        if n == "8":
            mut = "stale_rules"
        r = sv.run_layer1(E, path, WD, mut=mut, t_path=tp, **kw, **L1)
        got = r["blocks"].get(mu["block"]); res = dict(got=got, as_expected=got == mu["expect"], blocks=r["blocks"])
        if n == "4":     # the specification (v0.2 Part VI) names L1-B as well; the hashed mutation list names L1-C only
            res["spec_also_expects"] = dict(block="L1-B", expect="FAIL", got=r["blocks"].get("L1-B"), as_expected=r["blocks"].get("L1-B") == "FAIL")
        return res
    if n in ("9", "10", "11"):
        path = F(fx + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
        if n == "9":
            md["kinds"]["c1"] = "parameter"; rows = sc.manifest(info, md); got = rows["c1"]["verdict"]
        elif n == "10":
            md["fixed_exponent_params"] = list(md.get("fixed_exponent_params", [])) + ["k1"]; rows = sc.manifest(info, md); got = rows["k1"]["verdict"]
        else:
            rows = sc.manifest(info, md, drop_ia=("p2",)); w = FIX[fx]["expected"]["manifest"]["p2"]
            got = "differs from the expected manifest" if any(not rows["p2"].get(k) == v for k, v in w.items()) else "same as expected"
        return dict(got=got, as_expected=got == mu["expect"])
    if n == "16":
        path = F(fx + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
        g = sc.l2c(E, X, md, info, vectorwise=True)
        got = "invariance check fails" if not g["vectorwise_invariant"] else "invariance check passes"
        return dict(got=got, as_expected=got == mu["expect"] and g["basis_invariant"], vectorwise=(g["vectorwise_original_basis"], g["vectorwise_changed_basis"]),
                    subspace_invariant=g["basis_invariant"])
    text = open(F(fx)).read()
    edits = {"12": lambda t: t.replace(sx.CALL, "res = assess_identifiability(ode, known_ic = [x_A])"),
             "13": lambda t: t.replace("c_B", "c_A"),
             "14": lambda t: t.replace("y1(t) = x_A(t)", "y1(t) = c_A * x_A(t)"),
             "15a": lambda t: t.replace("x_B'(t) = 2*p_k1*x_A(t)/5 - p_k2*x_B(t)", "x_B'(t) = 2*p_k2*x_A(t)/5 - p_k1*x_B(t)"),
             "15b": lambda t: t.replace("p_k2", "p_k1"),
             "15c": lambda t: t.replace("p_k3", "(11//10)").replace("(11//10)", "11/10"),
             "15d": lambda t: t.replace("p_k1", "p_kA").replace("p_k2", "p_kB").replace("p_k3", "p_kC").replace("x_A", "x_U").replace("x_B", "x_W")}
    mt = edits[n](text)
    if mt == text:
        return dict(got="mutation did not change the text", as_expected=False)
    o, roles = layer3(fx, mt, SHA[fx])
    path = F(EXP["julia"][fx]["model"] + "_L2V4.xml"); info = sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
    inc = {k: r["why"] for k, r in sc.manifest(info, md, jl_roles=roles).items() if r["verdict"] == "INCONSISTENT"} if roles is not None else {}
    blocks = {b: o[b] for b in ("L3-A", "L3-B", "L3-D", "E-parser", "L3-G", "L3-H")}
    if n == "12":
        ok = o["L3-H"] == "FAIL"
    elif n in ("13", "14"):
        ok = o["L3-G"] == "FAIL"
    elif n == "15a":
        ok = o["L3-A"] == "FAIL" and o["E-parser"] == "FAIL"      # L3-D needs Julia: PARTIAL here
    elif n == "15b":
        ok = o["L3-B"] == "FAIL" and bool(inc)
    elif n == "15c":
        ok = o["E-parser"] == "FAIL" and bool(inc)
    else:
        ok = o["E-parser"] == "PASS"
    return dict(got=blocks, manifest_inconsistent=inc, as_expected=ok, notes=o["notes"],
                pending="L3-D and L3-E proper need the Julia-side extraction" if n.startswith("15") else None)


for mu in MUT:
    try:
        r = run_mut(mu)
    except Exception as e:
        r = dict(got=f"HARNESS ERROR {type(e).__name__}: {e}", as_expected=False)
    RES["mutations"].append(dict(mu, **r))

RES["not_run_as_specified"] = {
    "L1-G": "support audit: defined over the cohort files; the hashed fixture set holds no file with an excluded construct and no scanner was written",
    "L3-C": "Julia-side extraction: not available in this workspace; script prepared for the owner's machine, not executed",
    "L3-D": "needs L3-C", "L3-E": "needs L3-C; the comparison was made on the parser's reading instead (E-parser)",
    "L3-F": "needs L3-C; the comparison was made on the parser's reading instead (F-parser)"}
l1 = RES["layer1"]
fails = []
for k, v in l1.items():
    fails += [f"layer 1 {k} {b}: {g['verdict']} (expected {g['expected']}{'' if g.get('expectation_written', True) else '; no expectation was written for this block'})"
              for b, g in v["grade"].items() if not b == "hand" and not g["as_expected"]]
    if not v["grade"]["hand"]["as_expected"]:
        fails.append(f"layer 1 {k}: {v['grade']['hand']['disagreements']} disagreements with the hand-derived values")
    if v["reader_X_equals_libsbml_reader"] is False:
        fails.append(f"layer 1 {k}: reader X and the libSBML reader differ")
fails += [f"loader {k}: v4.4 and v4.5 differ" for k, v in RES["loaders"].items() if v is not True]
fails += [f"P3 {k}: {v['blocks']} hand {v['hand']}" for k, v in RES["p3"].items() if isinstance(v, dict) and not (all(x in ("PASS", "NOT APPLICABLE") for x in v["blocks"].values()) and v["hand"] == 0)]
fails += [f"P2 {k}: {v['verdict']}" for k, v in RES["p2"].items() if not v["verdict"] == "PASS"]
fails += [f"L1-H {k}: {v['verdict']}" for k, v in RES["l1h"].items() if not v["verdict"] == "PASS"]
fails += [f"manifest {k}: {v['differences']}" for k, v in RES["manifest"].items() if v["differences"]]
fails += [f"L2-C {k}: {v['mismatches']}" for k, v in RES["l2c"].items() if not v["as_expected"]]
fails += [f"layer 3 {k} (parser-based)" for k, v in RES["layer3"].items() if not v["parser_based_as_expected"]]
mfails = [f"mutation {m['n']}: expected {m['expect']}, got {m['got']}" for m in RES["mutations"] if not m["as_expected"]]
mfails += [f"mutation {m['n']} in {m['spec_also_expects']['block']}: expected FAIL, got {m['spec_also_expects']['got']}" for m in RES["mutations"]
           if m.get("spec_also_expects") and not m["spec_also_expects"]["as_expected"]]
RES["verdict"] = dict(quotations=RES["quotations"]["pass"], fixture_results_not_as_expected=fails, mutations_not_as_expected=mfails,
                      blocks_not_run_as_specified=sorted(RES["not_run_as_specified"]),
                      qualification="PASSED" if (RES["quotations"]["pass"] and not fails and not mfails and not RES["not_run_as_specified"]) else "NOT PASSED")
json.dump(RES, open(os.path.join(A.out, A.results_name), "w"), indent=1, default=str)
# ------------------------------------------------------------------------------------------------ summary
def line(*a): print(*a)
print("scale rule:", RULE)
nb = sum(1 for v in l1.values() for b, g in v["grade"].items() if not b == "hand")
ok = sum(1 for v in l1.values() for b, g in v["grade"].items() if not b == "hand" and g["as_expected"])
line(f"quotations: {'PASS' if RES['quotations']['pass'] else 'FAIL'}  {RES['quotations']['occurrences']}")
line(f"layer 1, pass P1: {ok} of {nb} block results as expected over {len(l1)} files; hand disagreements in {sum(1 for v in l1.values() if not v['grade']['hand']['as_expected'])} files")
for k, v in l1.items():
    for b, g in v["grade"].items():
        if not g["as_expected"]:
            line("   NOT AS EXPECTED:", k, b, g)
line("loaders v4.4 = v4.5:", sum(1 for v in RES["loaders"].values() if v is True), "of", len(RES["loaders"]), [k for k, v in RES["loaders"].items() if v is not True])
p3 = {k: v for k, v in RES["p3"].items() if isinstance(v, dict)}
line(f"P3: {sum(1 for v in p3.values() if all(x in ('PASS', 'NOT APPLICABLE') for x in v['blocks'].values()) and v['hand'] == 0)} of {len(p3)} perturbed copies pass; not perturbed: { {k: v for k, v in RES['p3'].items() if not isinstance(v, dict)} }")
line("P2:", {k: (v["verdict"], v.get("comparisons")) for k, v in RES["p2"].items()})
line("L1-H:", {k: v["verdict"] for k, v in RES["l1h"].items()}); line("   L1-H notes:", sorted({n for v in RES["l1h"].values() for n in v["notes"]})[:6])
line("manifest: files with differences from expected rows:", {k: v["differences"] for k, v in RES["manifest"].items() if v["differences"]})
line("L2-C:", {k: v["as_expected"] for k, v in RES["l2c"].items()})
for k, v in RES["l2c"].items():
    if not v["as_expected"]:
        line("   L2-C mismatch", k, v["mismatches"])
line("L1-H supplementary stale control:", {k: v["stale_control"] for k, v in RES["l1h"].items()})
line("reader X equals libSBML reader:", sum(1 for v in l1.values() if v["reader_X_equals_libsbml_reader"] is True), "of", len(l1))
line("layer 3:", {k: {b: v[b] for b in ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "E-parser", "F-parser", "L3-G", "L3-H")} | {"hand=T": v.get("hand_equals_T"), "hand=parser": v.get("hand_equals_parser")} for k, v in RES["layer3"].items()})
for m in RES["mutations"]:
    line(f"mutation {m['n']:>3}: {'as expected' if m['as_expected'] else 'NOT AS EXPECTED'} | expected {m['expect']} | got {m['got']}")
    if m.get("spec_also_expects"):
        line("              specification also names", m["spec_also_expects"])
line("QUALIFICATION:", RES["verdict"]["qualification"])
for x in fails + mfails:
    line("   ", x)
line("    blocks not run as specified:", RES["verdict"]["blocks_not_run_as_specified"])
