"""drv_components.py — TORUS cohort driver v1: bindings, loading of the frozen components, and the component calls
(driver specification v1, sections 3 and 4, with errata E1 and E2). Every scientific value comes from a frozen function; this
module only loads, calls and transcribes. Functions defined at module level inside frozen scripts are compiled from their own
source text (no line retyped)."""
import ast, hashlib, importlib, importlib.util, json, math, os, sys, tempfile

OUTCOMES = ("value_scaled", "band_rounding_value_scaled", "band_rounding_term_scaled", "term_scaled_only", "outside_qualified_regime",
            "not_formed", "reference_disagreement", "discrepancy")
KMAX = {"L1-C": 3.0, "L1-D": 2874.9}                      # protocol v0.2 §9: largest values in the fixtures
L1H_NOTE = ("no frozen component forms L1-H for a cohort model: the harness specification v0.3 §3.4 requires a libSBML-only "
            "evaluation of the assignment formula, and the frozen harness formed it only against hand-typed fixture formulas")
L3B = ("L3-A", "L3-B", "L3-C", "L3-D", "L3-E", "L3-F", "L3-G", "L3-H")


class BindingError(Exception):
    pass


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def jround(o):
    return json.loads(json.dumps(o, default=str))


# ------------------------------------------------------------------------------------------------------------ bindings
def load_bindings(path):
    B = json.load(open(path))
    if B.get("bindings_version") != "torus-driver-bindings/1":
        raise BindingError(f"bindings version {B.get('bindings_version')!r}")
    B["_path"], B["_sha256"] = path, sha(path)
    return B


def verify_bindings(B, roles=None):
    """[(role, problem)] for every bound file whose path is missing, not transferred, or whose hash differs"""
    out = []
    for role, f in sorted(B["files"].items()):
        if roles is not None and role not in roles:
            continue
        if f.get("path") is None:
            out.append((role, "not transferred")); continue
        if not os.path.isfile(f["path"]):
            out.append((role, f"missing: {f['path']}")); continue
        h = sha(f["path"])
        if h != f.get("sha256"):
            out.append((role, f"hash differs: {h} instead of {f.get('sha256')}"))
    return out


# ------------------------------------------------------------------------------------------------ frozen source parts
def extract(path, names, ns, assigns=()):
    """compile the named top-level function definitions and assignments of a hash-checked file into namespace ns"""
    tree = ast.parse(open(path).read(), filename=path); found = set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node], type_ignores=[]), filename=path, mode="exec"), ns); found.add(node.name)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in assigns:
            exec(compile(ast.Module(body=[node], type_ignores=[]), filename=path, mode="exec"), ns); found.add(node.targets[0].id)
    missing = (set(names) | set(assigns)) - found
    if missing:
        raise BindingError(f"{path}: no top-level definition of {sorted(missing)}")


def _mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class Components:
    """the frozen components, loaded once in the driver process before any child is forked"""

    def __init__(self, B):
        F = B["files"]
        for d in {os.path.dirname(F[r]["path"]) for r in ("harness_sv_core", "wrapper_cw_endpoint")}:
            if d not in sys.path:
                sys.path.insert(0, d)
        import sympy, numpy
        self.sv = importlib.import_module("sv_core"); self.sc = importlib.import_module("sv_contract")
        self.sx = importlib.import_module("sv_export"); self.sg = importlib.import_module("sv_scan")
        self.ce = importlib.import_module("cw_endpoint")
        loaded = {"harness_sv_core": self.sv, "harness_sv_contract": self.sc, "harness_sv_export": self.sx, "harness_sv_scan": self.sg,
                  "wrapper_cw_endpoint": self.ce, "wrapper_cw_exact": importlib.import_module("cw_exact")}
        for role, m in loaded.items():
            if os.path.realpath(m.__file__) != os.path.realpath(F[role]["path"]):
                raise BindingError(f"{role}: imported {m.__file__}, bound {F[role]['path']}")
        self.E = {k: self.sv.load_engine(F[r]["path"], F[r]["sha256"], f"torus_engine_{k.replace('.', '')}") for k, r in B["engines"].items()}
        self.X = _mod(F["exact_census"]["path"], "exact_census_v01")
        self.XR = _mod(F["reader_x"]["path"], "reader_x_r3")
        self.O = _mod(F["item3_code"]["path"], "ode_scaling_item3")
        self.e3ns = dict(sp=sympy, hashlib=hashlib, json=json, O=self.O)
        extract(F["wrapper_cw_accept"]["path"], ("int_rows", "e3_hash"), self.e3ns)
        self.l3ns = dict(sv=self.sv, sc=self.sc, sx=self.sx, sp=sympy, np=numpy, hashlib=hashlib, json=json, math=math, os=os)
        extract(F["harness_run_qualification_v3"]["path"], ("numeric", "eval_case"), self.l3ns, assigns=("JULIA_BLOCKS",))
        self.TABLE = json.load(open(F["reason_table"]["path"]))["engine_reason_class"]

    # ---------------------------------------------------------------------------------------------- component calls
    def endpoint(self, eng, path, contract):
        return jround(self.ce.endpoint(self.E[eng], self.X, path, contract))

    def _md(self, eng, path):
        E = self.E[eng]; info = self.sv.sbml_info(path); md = E.load(path); E.fix_exponents(md)
        return E, info, md

    def steady(self, eng, path, contract):
        E, info, md = self._md(eng, path)
        return jround(self.sc.l2c(E, self.X, md, info, mode="steady", variant=contract))

    def manifest(self, eng, path):
        E, info, md = self._md(eng, path)
        rows = self.sc.manifest(info, md); s = self.sc.manifest_summary(rows)
        return dict(CONFORMING=s.get("CONFORMING", 0), UNDOCUMENTED=s.get("UNDOCUMENTED", 0), INCONSISTENT=s.get("INCONSISTENT", 0),
                    domain_flags=[], rows=jround(rows))

    def exact(self, eng, path):
        E, info, md = self._md(eng, path)
        S = self.X.exact_system(E, md, "dynamic"); G = self.sc._nullspace(S["A"], S["N"])
        return dict(file_sha256=sha(path), e3_hash=self.e3ns["e3_hash"](G, S["N"]), dim=int(G.shape[1]), n=int(S["N"]))

    def layer1(self, eng, path):
        wd = tempfile.mkdtemp(prefix="drv_l1_")
        r = self.sv.run_layer1(self.E[eng], path, wd, xreader=self.XR)
        info = self.sv.sbml_info(path)
        return layer1_payload(jround(r), bool(info["ia"]))

    def l1g(self, path, statuses):
        found = self.sg.scan(path); ver, st = {}, {}
        for src in ("census", "v4.3", "v4.5"):
            status, reason = statuses[src]
            cls = self.sg.engine_class(status, reason, self.TABLE)
            ver[src] = self.sg.verdict(found, cls, None); st[src] = dict(status=status, reason=reason, engine_class=cls)
        return dict(scanner=jround(found), verdicts=ver, statuses=st)

    def layer3(self, cid, case, eng, intended_hash, rec, env, dirs, model_rule):
        ns = self.l3ns
        def F(name):
            if name == case["model"] + "_L2V4.xml":
                return os.path.join(dirs["models"], case["model"] + ("_L2V4.xml" if model_rule == "fixture" else ".xml"))
            if name == case["map"]:
                return os.path.join(dirs["maps"], name)
            return os.path.join(dirs["comparator_sources"], name)
        ns.update(EXP={"julia_cases": {cid: case}}, F=F, SHA={case["intended"]: intended_hash}, JREC=({case["file"]: rec} if rec else {}),
                  JENV=env, E=self.E[eng])
        out = jround(ns["eval_case"](cid))
        return dict(L3={b: out[b] for b in L3B}, domain_flag=bool(out.get("L3-E flags")), layer3_detail=out)


def layer1_payload(r, has_ia):
    """driver specification v1, section 4, layer1: the harness counters transcribed into the schema's blocks"""
    stat = r.get("stat") or {}; canc = r.get("cancellation") or {}; rnd = r.get("rounding_labels") or {}
    npts = r.get("n_points") or 0; fin = r.get("finite_points") or {}; rb = r.get("readback_failed") or {}
    blocks = {}
    for b in ("L1-A", "L1-B", "L1-C", "L1-D", "L1-E", "L1-F"):
        v = (r.get("blocks") or {}).get(b, "PARTIAL")
        oc = {k: 0 for k in OUTCOMES}; kap = None; tested = nf = 0
        if b in ("L1-B", "L1-C", "L1-D") and b in stat and v != "NOT APPLICABLE":
            s = stat[b]; T = ("T~R1", "T~R2")
            ok = sum(s[p]["ok"] for p in T); bad = sum(s[p]["bad"] for p in T); sk = sum(s[p]["skipped"] for p in T)
            RND = rnd.get(b, 0); TSO = sum(canc.get(b, {}).get(p, {}).get("term_scale_only", 0) for p in T)
            brt = min(RND, TSO); rem = TSO - brt
            out_flag = b in KMAX and any((canc.get(b, {}).get(p, {}).get("max_kappa") or 0) > KMAX[b] for p in T)
            oc.update(value_scaled=ok - max(RND, TSO), band_rounding_value_scaled=RND - brt, band_rounding_term_scaled=brt,
                      term_scaled_only=(0 if out_flag else rem), outside_qualified_regime=(rem if out_flag else 0), not_formed=sk,
                      reference_disagreement=s["R1~R2"]["bad"] + s["R1~R2"]["band"], discrepancy=bad)
            ks = [d.get("max_kappa") for d in canc.get(b, {}).values() if d.get("max_kappa") is not None]
            kap = max(ks) if ks else None
            tested = npts; nf = (npts - min(fin.values())) if len(fin) == 2 else npts
        elif b == "L1-A":
            tested = npts; nf = max(rb.values()) if len(rb) == 2 else npts
        blocks[b] = dict(verdict=v, outcomes=oc, largest_kappa=kap, configs_tested=tested, configs_not_formed=nf)
    blocks["L1-H"] = dict(verdict=("PARTIAL" if has_ia else "NOT APPLICABLE"), outcomes={k: 0 for k in OUTCOMES}, largest_kappa=None,
                          configs_tested=0, configs_not_formed=0)
    return dict(blocks=blocks, harness=r, L1H_note=(L1H_NOTE if has_ia else None))


# ------------------------------------------------------------------------------------------------ E-levels (section 4)
E2A = ("dim_g", "param_acting_dim", "n_constraints", "rank_abs_conc", "rank_conc_and_flux", "param_dim_after_all_abs_conc", "param_dim_after_all_conc_and_flux")


def _panels(m):
    return dict(abs_panel_theoremA=m.get("abs_panel_theoremA"),
                greedy_conc=(m.get("param_selection_conc") or {}).get("greedy_set"),
                greedy_conc_flux=(m.get("param_selection_conc_flux") or {}).get("greedy_set"))


def e_levels(file_sha, saved, rerun, exact, applicable, saved_hnf):
    """E1, E2a, E2b, E3 from the saved record, the rerun record, the exact result and the item-3 hash; any of rerun/exact may be None"""
    lv, det = {}, {}
    if saved is None or saved.get("status") != "ok":
        lv["E1"] = lv["E2a"] = lv["E2b"] = "MISSING"; det["saved"] = None if saved is None else saved.get("status")
    else:
        if file_sha is not None:
            lv["E1"] = "PASS" if file_sha == saved.get("sha256") else "FAIL"; det["E1"] = dict(file=file_sha, saved=saved.get("sha256"))
        if rerun is not None:
            det["rerun_status"] = rerun.get("status")
            ints = {m: {k: ((saved.get(m) or {}).get(k), (rerun.get(m) or {}).get(k)) for k in E2A} for m in ("dynamic", "steady")}
            pan = {m: {k: (_panels(saved.get(m) or {})[k], _panels(rerun.get(m) or {})[k]) for k in ("abs_panel_theoremA", "greedy_conc", "greedy_conc_flux")}
                   for m in ("dynamic", "steady")}
            ok = rerun.get("status") == "ok"
            lv["E2a"] = "PASS" if ok and all(a == b for d in ints.values() for a, b in d.values()) else "FAIL"
            lv["E2b"] = "PASS" if ok and all(a == b for d in pan.values() for a, b in d.values()) else "FAIL"
            det["E2a"] = ints; det["E2b"] = pan
    if exact is not None:
        if applicable:
            lv["E3"] = "PASS" if exact["e3_hash"] == saved_hnf else "FAIL"
        else:
            lv["E3"] = "NOT APPLICABLE"
        det["E3"] = dict(applicable=applicable, computed=exact["e3_hash"], saved=saved_hnf, dim=exact["dim"], n=exact["n"])
    return lv, det
