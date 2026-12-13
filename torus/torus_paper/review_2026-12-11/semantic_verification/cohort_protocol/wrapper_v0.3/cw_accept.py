#!/usr/bin/env python3
"""TORUS cohort wrapper v0.3 — acceptance driver (corrective qualification, owner directive "D2 Corrective Specification
Approval" of 2026-12-12). It is the v0.2 driver, of which the text below is the description, with: the supplementary
manifests D2, S1 and S1-A1 added to the integrity checks; the regression and branch outputs compared field by field with
those of the v0.2 run of record; section 3c, the eleven corrective cases against the frozen corrective expectations v1,
the function-level controls of those expectations and of safeguard S1 with its addendum, the two probe files, and a
search for floating-point numbers in everything the wrapper writes.

--- description of the v0.2 driver ---
TORUS cohort wrapper v0.2 — acceptance driver (branch qualification, owner directive of 2026-12-12).

It is the v0.1 driver with: the expectations of the regression suite read from v2 with erratum E1; the supplementary
manifests E1 and B1 added to the integrity checks; section 3b, the sixteen targeted branch cases against the frozen branch
expectations v1 (values, branch tags, witness verification, tally, controls of rule W2); and a field-by-field comparison of
the regression outputs with those of wrapper v0.1. Sections 0, 1, 2, 3 and 4 are otherwise the v0.1 code.

Runs, on fixtures and acceptance cases only (no cohort model, no identifiability solver, no Julia):
  0. environment record and integrity checks against COHORT_FREEZE_v1.0.txt and the constituent manifests;
  1. the frozen fixture suite, unchanged, with the qualified engine (control: must reproduce results_v3.json);
  2. the frozen fixture suite with engine v4.3 as side T (adapter: one hash constant replaced in memory, no file written);
  3. the endpoint module on the 44 acceptance SBML instances, both contracts, both regimes, against expectations v2;
  4. the E3 qualification steps of amendment A1, section 8.
usage: cw_accept.py OUTDIR
"""
import hashlib, importlib.util, json, os, platform, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SV = "/home/claude/semver"
HARNESS = f"{SV}/v3/harness"
sys.path.insert(0, HARNESS); sys.path.insert(0, HERE)
import libsbml, sympy as sp
import sv_core as sv, sv_contract as sc
import cw_endpoint as ce
import cw_exact as cx

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PROTO = "/mnt/user-data/outputs/torus_cohort_protocol"
RP = "torus_paper/review_2026-12-11/semantic_verification"
# repository-relative path of the freeze manifest  ->  the copy used here
CLOUD = {
    f"{RP}/cohort_protocol/cohort_inventory_v0_3.py": f"{PROTO}/cohort_inventory_v0_3.py",
    f"{RP}/cohort_protocol/COHORT_SEMANTIC_AUDIT_PROTOCOL_DRAFT_v0.2.md": f"{PROTO}/COHORT_SEMANTIC_AUDIT_PROTOCOL_DRAFT_v0.2.md",
    f"{RP}/cohort_protocol/COHORT_SEMANTIC_AUDIT_PROTOCOL_v0.2_AMENDMENT_A1.md": f"{PROTO}/COHORT_SEMANTIC_AUDIT_PROTOCOL_v0.2_AMENDMENT_A1.md",
    f"{RP}/cohort_protocol/COHORT_SEMANTIC_AUDIT_PROTOCOL_v0.2_AMENDMENT_A2.md": f"{PROTO}/COHORT_SEMANTIC_AUDIT_PROTOCOL_v0.2_AMENDMENT_A2.md",
    f"{RP}/fixture_qualification_v3/HARNESS_v3.sha256": f"{SV}/v3/HARNESS_v3.sha256",
    f"{RP}/fixture_qualification_v3/julia/extract_models.jl": f"{SV}/v3/julia/extract_models.jl",
    "lie/biomodels_torus.py": "/home/claude/torus_repro/torus/lie/biomodels_torus.py",
    "biomodels_torus.py": "/home/claude/torus_repro/torus/biomodels_torus.py",
    "biomodels_torus_v4_5.py": "/home/claude/torus_v45/biomodels_torus_v4_5.py",
    "torus_paper/review_2026-11-30/exact_census.py": "/home/claude/torus_repro/torus/torus_paper/review_2026-11-30/exact_census.py",
    "torus_paper/review_2026-12-01/ode_scaling.py": "/home/claude/torus_repro/torus/torus_paper/review_2026-12-01/ode_scaling.py",
    "torus_paper/review_2026-12-01/ode_scaling_results.jsonl": "/home/claude/torus_repro/torus/torus_paper/review_2026-12-01/ode_scaling_results.jsonl",
    "lie/runs/ebi_user_full_v43/torus_results.jsonl": "/mnt/user-data/uploads/github.pathway/lie/runs/ebi_user_full_v43/torus_results.jsonl",
    "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl": "/mnt/user-data/uploads/github.pathway/lie/runs/ebi_user_full_v44_derived/torus_results.jsonl",
    "lie/runs/ebi_user_full_v45/torus_results.jsonl": "/mnt/user-data/uploads/github.pathway/lie/runs/ebi_user_full_v45/torus_results.jsonl",
    "lie/TORUS_SPEC.md": "/mnt/user-data/uploads/github.pathway/lie/TORUS_SPEC.md",
    "lie/TORUS_SPEC_ERRATUM_2026-12-12.md": f"{PROTO}/TORUS_SPEC_ERRATUM_2026-12-12.md",
    "torus_paper/torus_methods.tex": "/home/claude/patch13/work/torus_methods.tex",
}
for _f in ("COHORT_SOURCE_INVENTORY_v0.2.tsv", "COHORT_POPULATIONS_v0.2.json", "SYMBOL_MAPS_DRYRUN_v0.2.json"):
    CLOUD[f"{RP}/cohort_protocol/frozen_v1/{_f}"] = f"/mnt/user-data/uploads/github.pathway/{RP}/cohort_protocol/frozen_v1/{_f}"
ENG = {"v4.3": ("/home/claude/torus_repro/torus/lie/biomodels_torus.py", "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"),
       "v4.4": ("/home/claude/torus_repro/torus/biomodels_torus.py", "21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170"),
       "v4.5": ("/home/claude/torus_v45/biomodels_torus_v4_5.py", "7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52")}
EXACT = CLOUD["torus_paper/review_2026-11-30/exact_census.py"]
XREAD = "/mnt/attach/outputs/exact_census_v0_2/exact_census_v0_2_r3.py"
METHODS = CLOUD["torus_paper/torus_methods.tex"]
JEXT = f"{SV}/v3/extraction/julia_extraction_v3.jsonl"
FIXDIR = f"{SV}/v3/fixtures"
RECORD = f"{SV}/v3/results/results_v3.json"
EXPECT = f"{PROTO}/acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json"
BEXPECT = f"{PROTO}/branch_qualification_v1/BRANCH_EXPECTATIONS_v1.json"
V01_RESULTS = f"{PROTO}/wrapper_v0.1_E1/corrective_run/acceptance_results.json"
V02_RESULTS = f"{PROTO}/wrapper_v0.2/qualification_run/acceptance_results.json"
CEXPECT = f"{PROTO}/corrective_qualification_v1/CORRECTIVE_EXPECTATIONS_v1.json"
SCTRL = f"{PROTO}/corrective_qualification_v1_S1/SAFEGUARD_CONTROLS_S1.json"
SACTRL = f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/SAFEGUARD_CONTROLS_S1_A1.json"
CQ = f"{PROTO}/corrective_qualification_v1/cases"
T0 = time.time()
RES = dict(wrapper="cohort wrapper v0.3", started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), timings={})
sha = sv.sha_file


def tick(name, t):
    RES["timings"][name] = round(time.time() - t, 2)


# ------------------------------------------------------------------------------------------------ 0. environment
import numpy, scipy, flint, mpmath, roadrunner, COPASI
RES["environment"] = dict(python=sys.version.split()[0], platform=platform.platform(), cpu_count=os.cpu_count(),
                          sympy=sp.__version__, numpy=numpy.__version__, scipy=scipy.__version__, python_flint=flint.__version__,
                          flint=getattr(flint, "__FLINT_VERSION__", None), mpmath=mpmath.__version__,
                          libsbml=libsbml.getLibSBMLDottedVersion(), libroadrunner=roadrunner.__version__,
                          copasi=COPASI.CVersion.VERSION.getVersion())
RES["wrapper_files"] = {f: sha(os.path.join(HERE, f)) for f in sorted(os.listdir(HERE)) if f.endswith(".py")}

# -------------------------------------------------------------------------------------------------- 0. integrity
t = time.time()
integ = dict(freeze_manifest=sha(f"{PROTO}/COHORT_FREEZE_v1.0.txt"), entries=[], problems=[])
lines = [l.split(None, 1) for l in open(f"{PROTO}/COHORT_FREEZE_v1.0.txt") if not l.startswith("#") and l.strip()]
for h, rel in lines:
    rel = rel.strip()
    if rel.startswith(f"{RP}/cohort_protocol/acceptance_"):
        local = f"{PROTO}/" + rel[len(f"{RP}/cohort_protocol/"):]
    else:
        local = CLOUD.get(rel)
    if local is None or not os.path.isfile(local):
        integ["entries"].append(dict(path=rel, status="no copy in this workspace")); continue
    ok = sha(local) == h
    integ["entries"].append(dict(path=rel, status="verified" if ok else "MISMATCH"))
    if not ok:
        integ["problems"].append(rel)


def check_manifest(path, base, skip_prefix=("TORUS", "#", "hashed")):
    bad, n = [], 0
    for l in open(path):
        if not l.strip() or l.startswith(skip_prefix):
            continue
        h, name = l.split(None, 1); name = name.strip(); n += 1
        p = os.path.normpath(os.path.join(base, name))
        if not os.path.isfile(p) or not sha(p) == h:
            bad.append(name)
    return dict(manifest=os.path.basename(path), sha256=sha(path), entries=n, bad=bad)


integ["constituent_manifests"] = [
    check_manifest(f"{FIXDIR}/FIXTURES_v3.sha256", FIXDIR),
    check_manifest(f"{SV}/v3/HARNESS_v3.sha256", f"{SV}/v3"),
    check_manifest(f"{PROTO}/acceptance_v1/ACCEPTANCE_v1.sha256", f"{PROTO}/acceptance_v1"),
    check_manifest(f"{PROTO}/acceptance_v2/ACCEPTANCE_v2.sha256", f"{PROTO}/acceptance_v2"),
]
def check_supplement(path):
    bad, n = [], 0
    for l in open(path):
        if not l.strip() or l.startswith("#"):
            continue
        h, rel = l.split(None, 1); rel = rel.strip(); n += 1
        p = f"{PROTO}/" + rel[len(f"{RP}/cohort_protocol/"):]
        if not os.path.isfile(p) or not sha(p) == h:
            bad.append(rel)
    return dict(manifest=os.path.basename(path), sha256=sha(path), entries=n, bad=bad)


integ["supplements"] = [check_supplement(f"{PROTO}/COHORT_FREEZE_v1.0_SUPPLEMENT_{s_}.txt") for s_ in ("E1", "B1", "D2", "S1", "S1_A1")]
for m in integ["supplements"]:
    integ["problems"] += [f"{m['manifest']}: {b}" for b in m["bad"]]
integ["expectations"] = dict(regression=sha(EXPECT), branch=sha(BEXPECT), corrective=sha(CEXPECT), safeguard_controls=sha(SCTRL),
                            safeguard_controls_addendum=sha(SACTRL), v0_2_results_of_record=sha(V02_RESULTS))
integ["fixture_manifest_is_v3_of_record"] = integ["constituent_manifests"][0]["sha256"] == "8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5"
integ["harness_manifest_is_of_record"] = integ["constituent_manifests"][1]["sha256"] == "2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267"
for m in integ["constituent_manifests"]:
    integ["problems"] += [f"{m['manifest']}: {b}" for b in m["bad"]]
for k, (p, h) in ENG.items():
    if not sha(p) == h:
        integ["problems"].append(f"engine {k}")
integ["verified"] = sum(e["status"] == "verified" for e in integ["entries"]); integ["total"] = len(integ["entries"])
integ["without_copy"] = [e["path"] for e in integ["entries"] if e["status"] == "no copy in this workspace"]
RES["integrity"] = integ; tick("integrity", t)
if integ["problems"]:
    json.dump(RES, open(os.path.join(OUT, "acceptance_results.json"), "w"), indent=1, default=str)
    sys.exit(f"INTEGRITY DISCREPANCY, stopped: {integ['problems']}")


# --------------------------------------------------------------------------------- 1 and 2. the frozen fixture suite
def diff(a, b, path="", out=None, skip=("seconds", "started", "finished")):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k in skip:
                continue
            if k not in a or k not in b:
                out.append((f"{path}/{k}", "present in one only"))
            else:
                diff(a[k], b[k], f"{path}/{k}", out, skip)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, skip)
    elif a != b:
        out.append((path, f"{str(a)[:160]}  ->  {str(b)[:160]}"))
    return out


RUNNER = f"{HARNESS}/run_qualification_v3.py"
COMMON = ["--engine44", ENG["v4.4"][0], "--exact", EXACT, "--xreader", XREAD, "--methods", METHODS, "--julia-extraction", JEXT]
record = json.load(open(RECORD))
t = time.time()
d1 = os.path.join(OUT, "suite_control_v45"); os.makedirs(d1, exist_ok=True)
p = subprocess.run([sys.executable, RUNNER, FIXDIR, d1, "--engine45", ENG["v4.5"][0]] + COMMON, capture_output=True, text=True)
open(os.path.join(d1, "stdout.log"), "w").write(p.stdout + "\n--- stderr ---\n" + p.stderr)
ctrl = json.load(open(os.path.join(d1, "results_v3.json"))) if os.path.isfile(os.path.join(d1, "results_v3.json")) else None
RES["suite_control"] = dict(exit=p.returncode, differences_from_record=(None if ctrl is None else diff(record, ctrl)),
                            verdict=(None if ctrl is None else ctrl["verdict"]["qualification"]))
tick("suite_control_v45", t)

t = time.time()
d2 = os.path.join(OUT, "suite_adapter_v43"); os.makedirs(d2, exist_ok=True)
OLD = f'H45 = "{ENG["v4.5"][1]}"'; NEW = f'H45 = "{ENG["v4.3"][1]}"'
src = open(RUNNER).read()
assert src.count(OLD) == 1
code = ("import sys\np=%r\ns=open(p).read()\nassert s.count(%r)==1\ns=s.replace(%r,%r)\n"
        "sys.argv=[p]+%r\nexec(compile(s,p,'exec'),{'__name__':'__main__','__file__':p})\n"
        % (RUNNER, OLD, OLD, NEW, [FIXDIR, d2, "--engine45", ENG["v4.3"][0]] + COMMON))
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
open(os.path.join(d2, "stdout.log"), "w").write(p.stdout + "\n--- stderr ---\n" + p.stderr)
adp = json.load(open(os.path.join(d2, "results_v3.json"))) if os.path.isfile(os.path.join(d2, "results_v3.json")) else None
exp = json.load(open(EXPECT))
ad = exp["adapter_v43"]
if adp is not None:
    dd = diff(record, adp)
    affected = [f[:-4] for f in ad["affected_files"]]
    allowed = lambda path: (path.startswith("/inputs/") or path.startswith("/verdict/") or any(path.startswith(f"/l1g/{a}") for a in affected))
    l1g = {a: dict(verdict=adp["l1g"][a]["verdict"], engine_status=adp["l1g"][a]["engine_status"], scanner=adp["l1g"][a]["scanner"],
                   as_in_expectations_v2=(adp["l1g"][a]["verdict"] == ad["expected_L1G_verdict"] and adp["l1g"][a]["engine_status"] == ad["expected_engine_status"]))
           for a in affected}
    RES["suite_adapter_v43"] = dict(exit=p.returncode, substitution=dict(file="run_qualification_v3.py", old=OLD, new=NEW, where="in memory only"),
                                    differences_from_record=dd, differences_outside_the_expected_ones=[x for x in dd if not allowed(x[0])],
                                    l1g_on_affected_files=l1g, harness_own_verdict=adp["verdict"]["qualification"],
                                    harness_fixture_results_not_as_expected=adp["verdict"]["fixture_results_not_as_expected"],
                                    mutation_and_control_rows=adp["verdict"]["mutation_and_control_rows"])
else:
    RES["suite_adapter_v43"] = dict(exit=p.returncode, error="no results file", tail=(p.stdout + p.stderr)[-1500:])
tick("suite_adapter_v43", t)


# ---------------------------------------------------------------------------------------- 3. endpoint acceptance
def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


X = load_mod(EXACT, "exact_census_v01")
ENGM = {k: sv.load_engine(p, h, f"torus_engine_{k.replace('.', '')}") for k, (p, h) in ENG.items() if k in ("v4.3", "v4.5")}


def case_path(name, case, level):
    if case["source"] == "fixture set v3":
        return f"{FIXDIR}/files/{name}_{level}.xml"
    return f"{PROTO}/acceptance_v2/cases/{name}_{level}.xml" if case["source"].endswith("v2") else f"{PROTO}/acceptance_v1/cases/{name}_{level}.xml"


def vecs(basis, names):
    return sp.Matrix([[sp.Rational(str(b.get(n, 0))) for b in basis] for n in names]) if basis else sp.zeros(len(names), 0)


def same_space(A, B):
    ra, rb = ce._rk(A), ce._rk(B)
    return ra == rb and (ra == 0 or sp.Matrix.hstack(A, B).rank() == ra)


def canon(text):
    a = libsbml.parseL3Formula(text)
    return libsbml.formulaToL3String(libsbml.readMathMLFromString(libsbml.writeMathMLToString(a)))


def polyset_equal(a, b, loc):
    A = [sp.expand(sp.sympify(x.replace("^", "**"), locals=loc)) for x in a]; B = [sp.expand(sp.sympify(x.replace("^", "**"), locals=loc)) for x in b]
    def has(p, S):
        return any(sp.simplify(p / q).is_number and not sp.simplify(p / q) == 0 for q in S)
    return len(A) == len(B) and all(has(p, B) for p in A) and all(has(q, A) for q in B)


def compare(name, case, level, key, want, got):
    rows = []
    def add(field, w, g, ok):
        rows.append(dict(model=name, level=level, contract=key, field=field, expected=w, actual=g, ok=bool(ok)))
    names = got["coordinates"]["parameters"] + got["coordinates"]["states"]
    allnames = sorted(set(names) | set(case["coordinates"]["parameters"]) | set(case["coordinates"]["states"]))
    loc = {n: sp.Symbol(n, positive=True) for n in allnames + ["c1", "q"]}
    add("coordinates.parameters", sorted(case["coordinates"]["parameters"]), sorted(got["coordinates"]["parameters"]),
        sorted(case["coordinates"]["parameters"]) == sorted(got["coordinates"]["parameters"]))
    add("coordinates.states", sorted(case["coordinates"]["states"]), sorted(got["coordinates"]["states"]),
        sorted(case["coordinates"]["states"]) == sorted(got["coordinates"]["states"]))
    add("g", case["g"], got["g"], same_space(vecs(case["g"], allnames), vecs(got["g"], allnames)))
    ga = {a["target"]: a for a in got["assignments"]}
    add("assignments.targets", sorted(a["target"] for a in case["assignments"]), sorted(ga), sorted(a["target"] for a in case["assignments"]) == sorted(ga))
    for a in case["assignments"]:
        g_ = ga.get(a["target"])
        if g_ is None:
            continue
        pre = f"assignment {a['target']}."
        add(pre + "written", a["written"], g_["written"], canon(a["written"]) == canon(g_["written"]))
        for f in ("content", "form", "auxiliary_target"):
            add(pre + f, a[f], g_[f], a[f] == g_[f])
        add(pre + "restriction_polynomials", a["restriction_polynomials"], g_["restriction_polynomials"],
            polyset_equal(a["restriction_polynomials"], g_["restriction_polynomials"], loc))
        S = lambda x: sp.sympify(str(x).replace("^", "**"), locals=loc)
        ea, eg = S(a["after_elimination_and_constants"]), S(g_["after_elimination_and_constants"])
        add(pre + "after_elimination_and_constants", a["after_elimination_and_constants"], g_["after_elimination_and_constants"], sp.simplify(ea - eg) == 0)
        if a["reduced_numerator"] is None or g_["reduced_numerator"] is None:
            add(pre + "reduced form", [a["reduced_numerator"], a["reduced_denominator"]], [g_["reduced_numerator"], g_["reduced_denominator"]],
                a["reduced_numerator"] is None and g_["reduced_numerator"] is None)
        else:
            add(pre + "reduced form", [a["reduced_numerator"], a["reduced_denominator"]], [g_["reduced_numerator"], g_["reduced_denominator"]],
                sp.expand(S(a["reduced_numerator"]) * S(g_["reduced_denominator"]) - S(g_["reduced_numerator"]) * S(a["reduced_denominator"])) == 0)
    for f in ("in_scope", "independent_parameters", "dependent_targets_changing_along_L"):
        add(f, sorted(want[f]), sorted(got.get(f, [])), sorted(want[f]) == sorted(got.get(f, [])))
    mv = {p: want["movement"].get(p, "free") for p in got["coordinates"]["parameters"]}
    add("movement", mv, got.get("movement"), mv == got.get("movement"))
    for f in ("joint_domain", "cap", "closure", "dim_h", "status", "reason"):
        add(f, want[f], got.get(f), want[f] == got.get(f))
    for f in ("U", "L"):
        add(f, want[f], got.get(f), f in got and same_space(vecs(want[f], allnames), vecs(got[f], allnames)))
    if want["witness"] is None or got.get("witness") is None:
        add("witness", want["witness"], got.get("witness"), want["witness"] is None and got.get("witness") is None)
    else:
        wv, gv = vecs([want["witness"]], allnames), vecs([got["witness"]], allnames)
        add("witness", want["witness"], got["witness"], same_space(wv, gv) and bool((got.get("witness_record") or {}).get("member_of_subspace")))
    for rname, wr in want["regimes"].items():
        gr = got.get("regimes", {}).get(rname, {})
        for f, w in wr.items():
            add(f"{rname}.{f}", w, gr.get(f), w == gr.get(f))
    return rows


t = time.time()
ACC = dict(rows=[], outputs={}, errors=[])
for eng in ("v4.3", "v4.5"):
    for name, case in exp["cases"].items():
        for level in exp["levels"]:
            path = case_path(name, case, level)
            for key in ("a", "b"):
                want = case["contracts"][key]
                if isinstance(want, str):
                    want = case["contracts"]["a"]
                t1 = time.time()
                try:
                    got = ce.endpoint(ENGM[eng], X, path, key)
                except Exception as e:
                    ACC["errors"].append(dict(engine=eng, model=name, level=level, contract=key, error=f"{type(e).__name__}: {e}"[:400]))
                    ACC["rows"].append(dict(engine=eng, model=name, level=level, contract=key, field="(execution)", expected="a result", actual=f"{type(e).__name__}", ok=False))
                    continue
                got["seconds"] = round(time.time() - t1, 3)
                ACC["outputs"][f"{eng}|{name}_{level}|{key}"] = got
                for r in compare(name, case, level, key, want, got):
                    r["engine"] = eng; ACC["rows"].append(r)
ACC["summary"] = {eng: dict(compared=sum(1 for r in ACC["rows"] if r["engine"] == eng), mismatched=sum(1 for r in ACC["rows"] if r["engine"] == eng and not r["ok"]),
                            instances=len({(r["model"], r["level"]) for r in ACC["rows"] if r["engine"] == eng}),
                            basis_invariant=all(o.get("basis_invariant", True) for k, o in ACC["outputs"].items() if k.startswith(eng)),
                            S3_holds=all(rg["S3_check"] for k, o in ACC["outputs"].items() if k.startswith(eng) for rg in o.get("regimes", {}).values()))
                  for eng in ("v4.3", "v4.5")}
ACC["frozen_l2c_agreement"] = [dict(key=k, wrapper_dim_L=o["dim_h"][0], frozen_compatible=o["frozen_l2c"]["compatible"], frozen_status=o["frozen_l2c"]["status"],
                                   wrapper_status=o["status"], frozen_interval=o["frozen_l2c"]["interval"], wrapper_dim_h=o["dim_h"])
                              for k, o in ACC["outputs"].items() if "frozen_l2c" in o and (o["dim_h"][0] != o["frozen_l2c"]["compatible"] or o["dim_h"] != o["frozen_l2c"]["interval"])]
RES["endpoint_acceptance"] = ACC; tick("endpoint_acceptance", t)

# ---- regression outputs of v0.2 against those of wrapper v0.1 (corrective run E1), every field v0.1 wrote, clock fields left out
def data_diff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a):
            if k == "seconds":
                continue
            if k not in b:
                out.append((f"{path}/{k}", "missing in v0.2")); continue
            data_diff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if not len(a) == len(b):
            out.append((path, f"length {len(a)} against {len(b)}"))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                data_diff(x, y, f"{path}/{i}", out)
    elif not (a == b and type(a) is type(b)):
        out.append((path, a, b))
    return out


v01 = json.load(open(V01_RESULTS))["endpoint_acceptance"]["outputs"]
vd = {k: data_diff(v01[k], json.loads(json.dumps(ACC["outputs"][k], default=str))) for k in v01 if k in ACC["outputs"]}
RES["regression_against_v0_1"] = dict(v0_1_results=sha(V01_RESULTS), blocks_in_v0_1=len(v01), blocks_compared=len(vd),
                                      blocks_with_a_difference=sum(1 for d_ in vd.values() if d_), differences=[[k] + list(x) for k, d_ in vd.items() for x in d_][:200],
                                      note="list order and numeric values preserved; a field added by v0.2 is not a difference")

# ---- outputs of v0.3 against those of the v0.2 run of record: every field v0.2 wrote; `seconds` is a clock; `version` must
# change from the old label to the new one; `branches` may only gain the two tags the frozen criterion allows, order kept.
ALLOWED_GAIN = {"literals:exact", "known:argument-substituted"}


def diff_v02(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a):
            if k == "seconds":
                continue
            if k not in b:
                out.append((f"{path}/{k}", "missing in v0.3")); continue
            if path == "" and k == "version":
                if not (a[k] == "cohort wrapper v0.2" and b[k] == "cohort wrapper v0.3"):
                    out.append(("/version", a[k], b[k]))
                continue
            if path == "" and k == "branches":
                if not (set(b[k]) - set(a[k]) <= ALLOWED_GAIN and [x for x in b[k] if x not in ALLOWED_GAIN or x in a[k]] == a[k]):
                    out.append(("/branches", a[k], b[k]))
                continue
            diff_v02(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if not len(a) == len(b):
            out.append((path, f"length {len(a)} against {len(b)}"))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                diff_v02(x, y, f"{path}/{i}", out)
    elif not (a == b and type(a) is type(b)):
        out.append((path, a, b))
    return out


def as_data(o):
    return json.loads(json.dumps(o, default=str))


V02 = json.load(open(V02_RESULTS))
v02r = V02["endpoint_acceptance"]["outputs"]
vd2 = {k: diff_v02(v02r[k], as_data(ACC["outputs"][k])) for k in v02r if k in ACC["outputs"]}
RES["regression_against_v0_2"] = dict(
    v0_2_results=sha(V02_RESULTS), blocks_in_v0_2=len(v02r), blocks_compared=len(vd2), blocks_with_a_difference=sum(1 for d_ in vd2.values() if d_),
    differences=[[k] + list(x) for k, d_ in vd2.items() for x in d_][:200],
    version_label=sorted({o.get("version") for o in ACC["outputs"].values()}),
    tags_gained={t_: sum(1 for k in vd2 if t_ in ACC["outputs"][k]["branches"] and t_ not in v02r[k]["branches"]) for t_ in sorted(ALLOWED_GAIN)},
    note="every field v0.2 wrote; `seconds` not compared; `version` must read the new label; `branches` may gain only the two allowed tags")

# ------------------------------------------------------------------------------------------- 3b. targeted branch cases
t = time.time()
import cw_targeted as ct, cw_aggregate as ca
BEXP = json.load(open(BEXPECT))
TG = dict(rows=[], outputs={}, verification_outputs={}, errors=[])
for eng in ("v4.3", "v4.5"):
    for name, case in BEXP["cases"].items():
        for level in BEXP["levels"]:
            path = f"{PROTO}/branch_qualification_v1/cases/{name}_{level}.xml"
            for key in ("a", "b"):
                want = case["contracts"][key]
                if isinstance(want, str):
                    want = case["contracts"]["a"]
                base = dict(engine=eng, model=name, branch=case["branch"], level=level, contract=key)
                try:
                    got = ce.endpoint(ENGM[eng], X, path, key)
                except Exception as e:
                    TG["errors"].append(dict(base, error=f"{type(e).__name__}: {e}"[:400]))
                    TG["rows"].append(dict(base, field="(execution)", expected="a result", actual=type(e).__name__, ok=False)); continue
                TG["outputs"][f"{eng}|{name}_{level}|{key}"] = got
                for r in ct.compare_block(name, case, level, key, want, got):
                    r["engine"] = eng; TG["rows"].append(r)
                for i, spec in enumerate(case.get("verification", [])):
                    try:
                        gv = ce.endpoint(ENGM[eng], X, path, key, supplied_witness=spec)
                    except Exception as e:
                        TG["errors"].append(dict(base, verification=spec["name"], error=f"{type(e).__name__}: {e}"[:400]))
                        TG["rows"].append(dict(base, field=f"verification [{spec['name']}]: (execution)", expected="a result", actual=type(e).__name__, ok=False)); continue
                    TG["verification_outputs"][f"{eng}|{name}_{level}|{key}|{i}"] = gv
                    for r in ct.compare_verification(name, case, level, key, spec, gv):
                        r["engine"] = eng; TG["rows"].append(r)
TG["summary"] = {eng: dict(compared=sum(1 for r in TG["rows"] if r["engine"] == eng), mismatched=sum(1 for r in TG["rows"] if r["engine"] == eng and not r["ok"]),
                           blocks=sum(1 for k in TG["outputs"] if k.startswith(eng)),
                           basis_invariant=all(o.get("basis_invariant", True) for k, o in TG["outputs"].items() if k.startswith(eng)),
                           S3_holds=all(rg["S3_check"] for k, o in TG["outputs"].items() if k.startswith(eng) for rg in o.get("regimes", {}).values()))
                 for eng in ("v4.3", "v4.5")}
TG["by_branch"] = {b: dict(compared=sum(1 for r in TG["rows"] if r["branch"] == b), mismatched=sum(1 for r in TG["rows"] if r["branch"] == b and not r["ok"]),
                           tag_rows=sum(1 for r in TG["rows"] if r["branch"] == b and r["field"].startswith("branch ")),
                           verification_rows=sum(1 for r in TG["rows"] if r["branch"] == b and r["field"].startswith("verification")),
                           cases=sorted(n for n, c in BEXP["cases"].items() if c["branch"] == b))
                   for b in sorted({c["branch"] for c in BEXP["cases"].values()})}
# tally (B3): engine v4.3, Level 3 Version 1, contract b
AG = BEXP["aggregation"]
blocks = {n: TG["outputs"][f"v4.3|{n}_L3V1|b"] for n in BEXP["cases"] if f"v4.3|{n}_L3V1|b" in TG["outputs"]}
T1 = ca.tally(blocks)
T2 = ca.tally({n: o for n, o in blocks.items() if n not in T1["without_interval"]})
keys = ("blocks", "by_status", "with_interval", "without_interval", "sum_dim_g", "sum_dim_h_low", "sum_dim_h_high")
TG["tally"] = dict(expected={k: AG[k] for k in keys}, actual={k: T1[k] for k in keys}, as_expected=all(T1[k] == AG[k] for k in keys),
                   sums_equal_without_the_blocks_that_have_no_interval=all(T1[k] == T2[k] for k in ("sum_dim_g", "sum_dim_h_low", "sum_dim_h_high")),
                   no_interval_rows_carry_no_number=all(r["interval"] is None and r["R"] is None for r in T1["rows"] if r["key"] in T1["without_interval"]),
                   rows=T1["rows"])
# controls of the exact rule W2 (B7)
W2 = [("E/2 - exp(2)", True), ("2*E - E", True), ("2*exp(1/2) - E", True), ("3 - 2", True), ("1/(E + 1)", True),
      ("exp(2) - E**2", False), ("E - E", False), ("0", False), ("1/(E + 1) - 1/(E + 1)", False),
      ("sqrt(2) - 1", False), ("pi - 3", False), ("exp(sqrt(2)) - 1", False), ("log(2) - 1", False)]
TG["rule_W2_controls"] = [dict(expression=s, expected_proved_nonzero=w, actual=bool(ce._proved_nonzero(sp.sympify(s)))) for s, w in W2]
TG["rule_W2_controls_as_expected"] = all(c["expected_proved_nonzero"] == c["actual"] for c in TG["rule_W2_controls"])
RES["targeted"] = TG; tick("targeted_branch_cases", t)
v02t = dict(V02["targeted"]["outputs"]); v02t.update({"verification|" + k: v for k, v in V02["targeted"]["verification_outputs"].items()})
newt = dict(TG["outputs"]); newt.update({"verification|" + k: v for k, v in TG["verification_outputs"].items()})
vdt = {k: diff_v02(v02t[k], as_data(newt[k])) for k in v02t if k in newt}
RES["branch_against_v0_2"] = dict(blocks_in_v0_2=len(V02["targeted"]["outputs"]), verification_runs_in_v0_2=len(V02["targeted"]["verification_outputs"]),
                                  compared=len(vdt), with_a_difference=sum(1 for d_ in vdt.values() if d_),
                                  differences=[[k] + list(x) for k, d_ in vdt.items() for x in d_][:200],
                                  version_label=sorted({o.get("version") for o in newt.values()}))

# ----------------------------------------------------------------------- 3c. corrective cases, controls, probes (v0.3)
t = time.time()
import cw_controls as cc
CEXP = json.load(open(CEXPECT)); SC = json.load(open(SCTRL)); SA = json.load(open(SACTRL))
SKIP_KEYS = {"seconds", "frozen_l2c", "frozen_l2c_error", "file", "version"}


def exact_part(o):
    """Everything the wrapper writes for a block except clock, label, file name, the frozen harness's own answer, and the
    field `written` (libSBML's print of the source, kept from v0.2 for the reader; not an exact path)."""
    d = {k: v for k, v in as_data(o).items() if k not in SKIP_KEYS}
    d["assignments"] = [{k: v for k, v in a.items() if not k == "written"} for a in d.get("assignments", [])]
    return d


CR = dict(rows=[], outputs={}, verification_outputs={}, errors=[], floats=[])
for eng in ("v4.3", "v4.5"):
    for name, case in CEXP["cases"].items():
        for level in CEXP["levels"]:
            path = f"{CQ}/{name}_{level}.xml"
            for key in ("a", "b"):
                want = case["contracts"][key]
                if isinstance(want, str):
                    want = case["contracts"]["a"]
                base = dict(engine=eng, model=name, branch=case["branch"], level=level, contract=key)
                try:
                    got = ce.endpoint(ENGM[eng], X, path, key)
                except Exception as e:
                    CR["errors"].append(dict(base, error=f"{type(e).__name__}: {e}"[:400]))
                    CR["rows"].append(dict(base, field="(execution)", expected="a result", actual=type(e).__name__, ok=False)); continue
                CR["outputs"][f"{eng}|{name}_{level}|{key}"] = got
                rows = ct.compare_block(name, case, level, key, want, got)
                if case.get("witness_values_exact"):
                    fl = cx.floats_in(as_data(got.get("witness_record")))
                    rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field="witness record free of floating-point numbers",
                                     expected=[], actual=fl[:5], ok=(not fl and got.get("witness_record") is not None)))
                for i, spec in enumerate(case.get("verification", [])):
                    try:
                        gv = ce.endpoint(ENGM[eng], X, path, key, supplied_witness=spec)
                    except Exception as e:
                        CR["errors"].append(dict(base, verification=spec["name"], error=f"{type(e).__name__}: {e}"[:400]))
                        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field=f"verification [{spec['name']}]: (execution)",
                                         expected="a result", actual=type(e).__name__, ok=False)); continue
                    CR["verification_outputs"][f"{eng}|{name}_{level}|{key}|{i}"] = gv
                    rows += ct.compare_verification(name, case, level, key, spec, gv)
                    if case.get("witness_values_exact") and spec["expect"]["verified"]:
                        fl = cx.floats_in(as_data(gv.get("witness_record")))
                        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key,
                                         field=f"verification [{spec['name']}]: witness record free of floating-point numbers", expected=[], actual=fl[:5],
                                         ok=(not fl and gv.get("witness_record") is not None)))
                for r in rows:
                    r["engine"] = eng; CR["rows"].append(r)
CR["summary"] = {eng: dict(compared=sum(1 for r in CR["rows"] if r["engine"] == eng), mismatched=sum(1 for r in CR["rows"] if r["engine"] == eng and not r["ok"]),
                           blocks=sum(1 for k in CR["outputs"] if k.startswith(eng)),
                           basis_invariant=all(o.get("basis_invariant", True) for k, o in CR["outputs"].items() if k.startswith(eng)),
                           S3_holds=all(rg["S3_check"] for k, o in CR["outputs"].items() if k.startswith(eng) for rg in o.get("regimes", {}).values()))
                 for eng in ("v4.3", "v4.5")}
CR["by_defect"] = {b: dict(compared=sum(1 for r in CR["rows"] if r["branch"] == b), mismatched=sum(1 for r in CR["rows"] if r["branch"] == b and not r["ok"]),
                           tag_rows=sum(1 for r in CR["rows"] if r["branch"] == b and r["field"].startswith("branch ")),
                           verification_rows=sum(1 for r in CR["rows"] if r["branch"] == b and r["field"].startswith("verification")),
                           errors=sum(1 for e_ in CR["errors"] if e_["branch"] == b),
                           cases=sorted(n for n, c in CEXP["cases"].items() if c["branch"] == b))
                   for b in ("C1", "C2")}
CR["results_by_case"] = {f"{n.split('_', 1)[0]}|{k_}": sorted({json.dumps([o.get("status"), o.get("dim_h"), o.get("reason"), sorted(o.get("fallback") or []), o.get("branches")])
                                                              for kk, o in CR["outputs"].items() if kk.split("|")[1].startswith(n) and kk.endswith("|" + k_)})
                         for n in CEXP["cases"] for k_ in ("a", "b")}
# function-level controls: those of the corrective expectations, of S1 and of its addendum
CR["controls"] = (cc.d2_controls(CEXP) + cc.s1_controls(SC, ENGM, lambda c: f"{CQ}/{c}.xml", "S1") + cc.s1_controls(SA, ENGM, None, "S1-A1"))
CR["controls_summary"] = {l_: dict(n=sum(1 for r in CR["controls"] if r["list"] == l_), not_as_expected=sum(1 for r in CR["controls"] if r["list"] == l_ and not r["ok"]))
                          for l_ in sorted({r["list"] for r in CR["controls"]})}
# probe files of the addendum
PRB = dict(rows=[], outputs={}, errors=[], files=[])
for pr in SA["probes"]:
    ppath = f"{PROTO}/corrective_qualification_v1_S1/addendum_A1/{pr['file']}"
    PRB["files"].append(dict(file=pr["file"], sha256=sha(ppath), as_frozen=sha(ppath) == pr["sha256"]))
    pcase = pr["case"]
    for eng in ("v4.3", "v4.5"):
        for key in ("a", "b"):
            want = pcase["contracts"][key]
            if isinstance(want, str):
                want = pcase["contracts"]["a"]
            try:
                got = ce.endpoint(ENGM[eng], X, ppath, key)
            except Exception as e:
                PRB["errors"].append(dict(engine=eng, file=pr["file"], contract=key, error=f"{type(e).__name__}: {e}"[:400])); continue
            PRB["outputs"][f"{eng}|{pr['file']}|{key}"] = got
            for r in ct.compare_block(pr["file"][:-4], pcase, "L3V1", key, want, got):
                r["engine"] = eng; PRB["rows"].append(r)
PRB["summary"] = dict(blocks=len(PRB["outputs"]), compared=len(PRB["rows"]), mismatched=sum(1 for r in PRB["rows"] if not r["ok"]),
                      files_as_frozen=all(f_["as_frozen"] for f_ in PRB["files"]))
CR["probes"] = PRB
# no floating-point number in anything the wrapper writes on an exact path, in any block of the three suites and the probes
allout = {"regression|" + k: v for k, v in ACC["outputs"].items()}
allout.update({"branch|" + k: v for k, v in TG["outputs"].items()}); allout.update({"branch verification|" + k: v for k, v in TG["verification_outputs"].items()})
allout.update({"corrective|" + k: v for k, v in CR["outputs"].items()}); allout.update({"corrective verification|" + k: v for k, v in CR["verification_outputs"].items()})
allout.update({"probe|" + k: v for k, v in PRB["outputs"].items()})
for k, o in allout.items():
    fl = cx.floats_in(exact_part(o))
    if fl:
        CR["floats"].append(dict(block=k, places=fl[:5]))
CR["float_search"] = dict(blocks_searched=len(allout), blocks_with_a_floating_point_number=len(CR["floats"]),
                          provenance={s_: sum(1 for o in allout.values() if (o.get("exact_provenance") or {}).get("status") == s_)
                                      for s_ in ("exact", "unavailable", "no initial assignment")},
                          blocks_without_provenance_record=sum(1 for o in allout.values() if "exact_provenance" not in o))
RES["corrective"] = CR; tick("corrective_cases_controls_probes", t)

# ------------------------------------------------------------------------------------------ 4. E3 qualification
t = time.time()
repo = tempfile.mkdtemp(prefix="e3repo_")
os.makedirs(f"{repo}/torus_paper/review_2026-11-30"); os.makedirs(f"{repo}/biomodels_cache_ebi_full"); os.makedirs(f"{repo}/tmp")
shutil.copy(ENG["v4.4"][0], f"{repo}/biomodels_torus.py"); shutil.copy(EXACT, f"{repo}/torus_paper/review_2026-11-30/exact_census.py")
O = load_mod(CLOUD["torus_paper/review_2026-12-01/ode_scaling.py"], "ode_scaling_item3")
files = sorted(f for f in os.listdir(f"{FIXDIR}/files") if f.endswith(".xml") and not f.startswith("FG"))
files = [(f, f"{FIXDIR}/files/{f}") for f in files]
for name, case in exp["cases"].items():
    if not case["source"] == "fixture set v3":
        files += [(f"{name}_{lv}.xml", case_path(name, case, lv)) for lv in exp["levels"]]
for f, p_ in files:
    shutil.copy(p_, f"{repo}/biomodels_cache_ebi_full/{f}")


def int_rows(M):
    """Columns of a rational matrix as integer rows (each column cleared of denominators)."""
    rows = []
    for j in range(M.shape[1]):
        col = [sp.Rational(M[i, j]) for i in range(M.shape[0])]
        l = sp.ilcm(*[c.q for c in col]) if col else 1
        rows.append([int(c * l) for c in col])
    return rows


def e3_hash(G, n):
    """v0.2 section 3.3: saturated integer lattice of span(G) in the normal form of item 3, hashed as item 3 hashes."""
    B = int_rows(G)
    comp = sp.Matrix(B).nullspace() if B else [sp.eye(n)[:, j] for j in range(n)]
    crows = int_rows(sp.Matrix.hstack(*comp)) if comp else []
    BF, _dim = O.kernel(crows, n)
    return hashlib.sha256(json.dumps(O.rows_of(BF)).encode()).hexdigest()


E3 = dict(models=[], controls={})
E43 = ENGM["v4.3"]
for f, p_ in files:
    rec = dict(file=f)
    try:
        r3 = O.run_model(repo, f, f"{repo}/tmp")
        rec.update(item3_status=r3.get("status"), tier1=r3.get("tier1"))
        if r3.get("status") == "ok" and r3.get("tier1") == "done":
            rec.update(item3_equal=r3["dynamic"]["equal"], item3_hash=r3["dynamic"]["hnf_sha256"], dim_T=r3["dynamic"]["dim_T"], dim_F=r3["dynamic"]["dim_F"])
    except BaseException as e:
        rec.update(item3_status="error", item3_error=f"{type(e).__name__}: {e}"[:200])
    try:
        md = E43.load(p_); E43.fix_exponents(md); S = X.exact_system(E43, md, "dynamic"); G = sc._nullspace(S["A"], S["N"]); n = S["N"]
        rec.update(n=n, dim=G.shape[1], wrapper_hash=e3_hash(G, n))
        if G.shape[1]:
            G2 = G.copy(); G2[:, 0] = 2 * G2[:, 0]
            rec["saturation_control_same_hash"] = e3_hash(G2, n) == rec["wrapper_hash"]
            swap = None
            for i in range(n):
                for j in range(i + 1, n):
                    Pm = sp.eye(n); Pm[i, i] = Pm[j, j] = 0; Pm[i, j] = Pm[j, i] = 1
                    Gs = Pm * G
                    if not same_space(Gs, G):
                        swap = (i, j, e3_hash(Gs, n) != rec["wrapper_hash"]); break
                if swap:
                    break
            rec["order_control"] = None if swap is None else dict(coordinates=[S["names"][swap[0]], S["names"][swap[1]]], hash_changes=swap[2])
    except BaseException as e:
        rec.update(wrapper_error=f"{type(e).__name__}: {e}"[:200])
    if rec.get("item3_equal") and "wrapper_hash" in rec:
        rec["hash_equal_to_item3"] = rec["wrapper_hash"] == rec["item3_hash"]
    E3["models"].append(rec)
empty = hashlib.sha256(b"[]").hexdigest()
E3["controls"]["dimension_zero_hash_is_hash_of_empty_list"] = (e3_hash(sp.zeros(3, 0), 3) == empty) and all(
    m["wrapper_hash"] == empty for m in E3["models"] if m.get("dim") == 0)
app = [m for m in E3["models"] if m.get("item3_equal") and "wrapper_hash" in m]
E3["summary"] = dict(files=len(E3["models"]), item3_tier1_done=sum(1 for m in E3["models"] if m.get("tier1") == "done"),
                     applicable=len(app), hash_equal=sum(1 for m in app if m["hash_equal_to_item3"]),
                     item3_not_equal=[m["file"] for m in E3["models"] if m.get("item3_equal") is False],
                     item3_other=sorted({str(m.get("item3_status")) + " / " + str(m.get("tier1")) for m in E3["models"] if not m.get("tier1") == "done"}),
                     saturation_tested=sum(1 for m in E3["models"] if "saturation_control_same_hash" in m),
                     saturation_ok=sum(1 for m in E3["models"] if m.get("saturation_control_same_hash")),
                     order_tested=sum(1 for m in E3["models"] if m.get("order_control")),
                     order_ok=sum(1 for m in E3["models"] if m.get("order_control") and m["order_control"]["hash_changes"]),
                     models_of_dimension_zero=sum(1 for m in E3["models"] if m.get("dim") == 0),
                     wrapper_errors=[m["file"] for m in E3["models"] if "wrapper_error" in m])
s = E3["summary"]
E3["qualified"] = bool(s["applicable"] > 0 and s["hash_equal"] == s["applicable"] and s["saturation_ok"] == s["saturation_tested"] > 0
                       and s["order_ok"] == s["order_tested"] > 0 and E3["controls"]["dimension_zero_hash_is_hash_of_empty_list"] and not s["wrapper_errors"])
RES["e3"] = E3; tick("e3_qualification", t)
shutil.rmtree(repo, ignore_errors=True)

# ----------------------------------------------------------------------------------------------------- decision
sa = RES["suite_adapter_v43"]
RES["decision"] = dict(
    control_reproduces_record=RES["suite_control"]["differences_from_record"] == [],
    adapter_only_expected_differences=("error" not in sa and sa["differences_outside_the_expected_ones"] == []
                                       and all(v["as_in_expectations_v2"] for v in sa["l1g_on_affected_files"].values())),
    endpoint_v43_all_as_expected=ACC["summary"]["v4.3"]["mismatched"] == 0 and not ACC["errors"],
    endpoint_v45_all_as_expected=ACC["summary"]["v4.5"]["mismatched"] == 0,
    e3_qualified=E3["qualified"])
RES["decision"]["acceptance"] = "PASS" if all(RES["decision"][k] for k in ("control_reproduces_record", "adapter_only_expected_differences",
                                                                           "endpoint_v43_all_as_expected", "endpoint_v45_all_as_expected")) else "FAIL"
RES["freeze_manifest_after"] = sha(f"{PROTO}/COHORT_FREEZE_v1.0.txt")
RES["integrity_after"] = [e["path"] for e in integ["entries"] if e["status"] == "verified" and not
                          sha((f"{PROTO}/" + e["path"][len(f"{RP}/cohort_protocol/"):]) if e["path"].startswith(f"{RP}/cohort_protocol/acceptance_") else CLOUD[e["path"]])
                          == dict((r.strip(), h) for h, r in lines)[e["path"]]]
RES["timings"]["total"] = round(time.time() - T0, 2)
try:
    import resource
    RES["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    RES["children_peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, 1)
except Exception:
    pass
json.dump(RES, open(os.path.join(OUT, "acceptance_results.json"), "w"), indent=1, default=str)
print("integrity:", integ["verified"], "of", integ["total"], "freeze entries verified here; without a copy:", len(integ["without_copy"]))
print("control (v4.5) differences from the record:", len(RES["suite_control"]["differences_from_record"] or []), "exit", RES["suite_control"]["exit"])
print("adapter (v4.3):", {k: v for k, v in sa.items() if k in ("exit", "differences_outside_the_expected_ones", "l1g_on_affected_files", "harness_own_verdict", "mutation_and_control_rows", "error")})
print("endpoint:", ACC["summary"], "errors:", len(ACC["errors"]))
for r in [r for r in ACC["rows"] if not r["ok"]][:60]:
    print("  MISMATCH", r["engine"], r["model"], r["level"], r["contract"], r["field"], "| expected", str(r["expected"])[:90], "| actual", str(r["actual"])[:90])
for e in ACC["errors"][:10]:
    print("  ERROR", e)
print("frozen l2c differences:", len(ACC["frozen_l2c_agreement"]))
print("E3:", E3["summary"], "controls", E3["controls"], "qualified", E3["qualified"])
print("timings:", RES["timings"]); print("DECISION:", RES["decision"])
print("regression against v0.1 outputs:", RES["regression_against_v0_1"]["blocks_compared"], "blocks compared,", RES["regression_against_v0_1"]["blocks_with_a_difference"], "with a difference")
print("targeted:", TG["summary"], "errors:", len(TG["errors"]))
print("targeted by branch:", {b: (v["compared"], v["mismatched"]) for b, v in TG["by_branch"].items()})
for r in TG["rows"]:
    if not r["ok"]:
        print("  TARGETED MISMATCH", r["engine"], r["model"], r["level"], r["contract"], r["field"], "| expected", r["expected"], "| actual", str(r["actual"])[:200])
print("tally:", {k: v for k, v in TG["tally"].items() if k not in ("rows", "expected", "actual")}, "| rule W2 controls as expected:", TG["rule_W2_controls_as_expected"])
print("supplements:", [(m["manifest"], m["sha256"][:8], m["entries"], len(m["bad"])) for m in integ["supplements"]])
print("against v0.2, regression blocks:", RES["regression_against_v0_2"]["blocks_compared"], "compared,", RES["regression_against_v0_2"]["blocks_with_a_difference"],
      "with a difference; labels", RES["regression_against_v0_2"]["version_label"], "; tags gained", RES["regression_against_v0_2"]["tags_gained"])
print("against v0.2, branch blocks and verification runs:", RES["branch_against_v0_2"]["compared"], "compared,", RES["branch_against_v0_2"]["with_a_difference"], "with a difference")
print("corrective:", CR["summary"], "errors:", len(CR["errors"]), "| by defect:", {b: (v["compared"], v["mismatched"]) for b, v in CR["by_defect"].items()})
for r in CR["rows"]:
    if not r["ok"]:
        print("  CORRECTIVE MISMATCH", r["engine"], r["model"], r["level"], r["contract"], r["field"], "| expected", str(r["expected"])[:120], "| actual", str(r["actual"])[:200])
print("controls:", CR["controls_summary"])
for r in CR["controls"]:
    if not r["ok"]:
        print("  CONTROL NOT AS EXPECTED", r["list"], "|", r["name"], "| expected", r["expected"], "| actual", str(r["actual"])[:200])
print("probes:", PRB["summary"], "errors:", len(PRB["errors"]))
for r in PRB["rows"]:
    if not r["ok"]:
        print("  PROBE MISMATCH", r["engine"], r["model"], r["contract"], r["field"], "| expected", str(r["expected"])[:120], "| actual", str(r["actual"])[:200])
print("floating-point search:", CR["float_search"])
for f_ in CR["floats"][:10]:
    print("  FLOAT", f_)
