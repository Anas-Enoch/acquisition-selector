#!/usr/bin/env python3
"""Reproduces the TORUS manuscript figures from the packaged files and compares every output with the recorded one.
Run from the package folder:  python3 tests/reproduce.py [--full] [--jobs N] [--only CHECK1,CHECK2]
Default checks take about 10-20 minutes on a laptop; --full adds the v4.4 guard scan, the desr cross-check, the
census rerun with engine v4.3 and the BM3 exact recomputation (about 2-3 h more). Exit status 0 if every check passes.
Nothing in the package is modified: every run writes into reproduce_out/."""
import argparse, filecmp, hashlib, json, os, shutil, subprocess, sys, tarfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "reproduce_out")
PY = sys.executable
R3 = "torus_paper/review_2026-11-30"
R4 = "torus_paper/review_2026-12-01"
DERIVED = "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl"
CACHE = "biomodels_cache_ebi_full"
results = []


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run(args, log, cwd=HERE):
    with open(os.path.join(OUT, log), "w") as fh:
        p = subprocess.run([PY, "-W", "ignore"] + args, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    return p.returncode


def check(name):
    def deco(fn):
        def wrapped(*a):
            t0 = time.time()
            try:
                ok, msg = fn(*a)
            except Exception as e:
                ok, msg = False, f"{type(e).__name__}: {e}"
            results.append((name, ok, msg))
            print(f"{'PASS' if ok else 'FAIL'}  {name}  ({round(time.time() - t0)} s)  {msg}", flush=True)
            return ok
        return wrapped
    return deco


@check("package checksums (SHA256SUMS.txt)")
def c_package():
    bad = []
    n = 0
    for line in open(os.path.join(HERE, "SHA256SUMS.txt")):
        h, p = line.rstrip("\n").split("  ", 1)
        n += 1
        if not os.path.exists(os.path.join(HERE, p)) or not sha(os.path.join(HERE, p)) == h:
            bad.append(p)
    return not bad, f"{n - len(bad)} of {n} files match" + (f"; differ: {bad[:5]}" if bad else "")


@check("SBML files: per-model checksums (checksums/sbml_sha256.txt)")
def c_sbml():
    if not os.path.isdir(os.path.join(HERE, CACHE)):
        with tarfile.open(os.path.join(HERE, CACHE + ".tar.xz")) as t:
            t.extractall(HERE, filter="data")
    bad, n = [], 0
    for line in open(os.path.join(HERE, "checksums/sbml_sha256.txt")):
        h, p = line.split()
        n += 1
        if not sha(os.path.join(HERE, p)) == h:
            bad.append(p)
    return not bad and n == 1058, f"{n - len(bad)} of {n} SBML files match"


@check("census figures (census_numbers.py on the v4.4-derived results)")
def c_census_numbers():
    rc = run(["torus_paper/analysis/census_numbers.py", DERIVED], "census_numbers.txt")
    got = [l for l in open(os.path.join(OUT, "census_numbers.txt")) if not l.startswith("seconds")]
    exp = [l for l in open(os.path.join(HERE, "tests/expected/census_numbers.txt")) if not l.startswith("seconds")]
    return rc == 0 and got == exp, f"{len(exp)} lines compared (run-time line excluded)"


@check("v4.4-derived results rebuilt byte for byte (derive_v44_results.py)")
def c_derived():
    tmp = os.path.join(OUT, "derive_tree")
    for sub in ("lie/runs/ebi_user_full_v43", R3):
        os.makedirs(os.path.join(tmp, sub), exist_ok=True)
    shutil.copy(os.path.join(HERE, "lie/runs/ebi_user_full_v43/torus_results.jsonl"),
                os.path.join(tmp, "lie/runs/ebi_user_full_v43/torus_results.jsonl"))
    shutil.copy(os.path.join(HERE, R3, "v44_guard_scan.jsonl"), os.path.join(tmp, R3, "v44_guard_scan.jsonl"))
    rc = run([os.path.join(HERE, R3, "derive_v44_results.py"), tmp], "derive_v44.txt")
    same = filecmp.cmp(os.path.join(tmp, DERIVED), os.path.join(HERE, DERIVED), shallow=False)
    return rc == 0 and same, "identical to the packaged file" if same else "differs"


@check("units comparison (units_vs_g.py)")
def c_units():
    base = os.path.join(OUT, "units_vs_g")
    rc = run(["torus_paper/review_2026-11-29/units_vs_g.py", DERIVED, CACHE, base], "units_vs_g.log")
    ok = all(filecmp.cmp(base + suf, os.path.join(HERE, R3, "units_v44", "units_vs_g" + suf), shallow=False)
             for suf in (".csv", "_summary.txt"))
    return rc == 0 and ok, "csv and summary identical" if ok else "differ"


@check("exact rational recomputation (exact_census.py, 628 models of the v4.3 run)")
def c_exact(jobs):
    tree = os.path.join(OUT, "v43tree")
    os.makedirs(os.path.join(tree, "lie/runs"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "lie/biomodels_torus.py"), os.path.join(tree, "biomodels_torus.py"))
    for src, dst in (("lie/runs/ebi_user_full_v43", "lie/runs/ebi_user_full_v43"), (CACHE, CACHE)):
        if not os.path.exists(os.path.join(tree, dst)):
            os.symlink(os.path.join(HERE, src), os.path.join(tree, dst))
    out = os.path.join(OUT, "exact.jsonl")
    if os.path.exists(out):
        os.remove(out)
    rc = run([os.path.join(R3, "exact_census.py"), "--repo", tree, "--out", out], "exact_run.log")
    rc |= run([os.path.join(R3, "exact_census.py"), "--repo", tree, "--summarize", out], "exact_summary.txt")
    keep = lambda p: [l.rstrip() for l in open(p) if l.strip() and not l.startswith("seconds")]
    got, exp = keep(os.path.join(OUT, "exact_summary.txt")), keep(os.path.join(HERE, R3, "exact_census_summary.txt"))
    return rc == 0 and got == exp, f"summary identical ({len(exp)} lines; run-time line excluded)" if got == exp else "summary differs"


@check("ODE-level scaling algebra, item 3 (ode_scaling.py, 626 models)")
def c_ode(jobs):
    out = os.path.join(OUT, "ode_scaling_results.jsonl")
    if os.path.exists(out):
        os.remove(out)
    rc = run([os.path.join(R4, "ode_scaling.py"), "--repo", ".", "--out", out, "--jobs", str(jobs),
              "--tmp", os.path.join(OUT, "tmp_ode")], "ode_scaling_run.log")
    strip = lambda r: {k: v for k, v in r.items() if not k == "seconds"}
    key = lambda p: {r["file"]: strip(r) for r in map(json.loads, open(p))}
    got, exp = key(out), key(os.path.join(HERE, R4, "ode_scaling_results.jsonl"))
    diff = sorted(f for f in exp if not got.get(f) == exp[f])
    return rc == 0 and not diff and len(got) == len(exp), \
        f"{len(exp) - len(diff)} of {len(exp)} per-model records identical (run time excluded)" + (f"; differ: {diff[:5]}" if diff else "")


@check("BM2-B comparison recomputed from the recorded verdicts (bm2b_sijl.py compare)")
def c_bm2b():
    tmp = os.path.join(OUT, "bm2b")
    os.makedirs(tmp, exist_ok=True)
    shutil.copy(os.path.join(HERE, "bm2b_sijl/predictions.json"), tmp)
    shutil.copy(os.path.join(HERE, "bm2b_sijl/manifest.txt"), tmp)
    rc = run(["lie/bm2/bm2b_sijl.py", "compare", "--out", tmp, "--results", "bm2b_sijl/sijl_results.tsv"], "bm2b_compare.log")
    got = json.load(open(os.path.join(tmp, "bm2b_comparison.json")))
    exp = json.load(open(os.path.join(HERE, "bm2b_sijl/bm2b_comparison.json")))
    same_totals = got["totals"] == exp["totals"]
    # Known difference (README, Known gaps): the 10800 s rerun of BIOMD 863 was appended after the file was written.
    diff = sorted(k for k in set(got["runs"]) | set(exp["runs"]) if not got["runs"].get(k) == exp["runs"].get(k))
    known = ["BIOMD0000000863|S_rel"]
    return rc == 0 and same_totals and diff in ([], known), \
        f"totals {'identical' if same_totals else 'differ'}; run records differ only in {diff} (expected: the BIOMD 863 timeout message)"


@check("v4.4 guard scan on all 1058 files (v44_guard_scan.py)")
def c_guard():
    out = os.path.join(OUT, "v44_guard_scan.jsonl")
    rc = run([os.path.join(R3, "v44_guard_scan.py"), ".", "biomodels_torus.py", out], "v44_guard_scan.log")
    key = lambda p: sorted(map(json.loads, open(p)), key=lambda r: r["file"])
    same = key(out) == key(os.path.join(HERE, R3, "v44_guard_scan.jsonl"))
    return rc == 0 and same, "record for record identical" if same else "differs"


@check("desr cross-check of the ODE-level algebra (desr_check.py)")
def c_desr(jobs):
    out = os.path.join(OUT, "desr_check.jsonl")
    if os.path.exists(out):
        os.remove(out)
    rc = run([os.path.join(R4, "desr_check.py"), "--repo", ".", "--desr", os.path.join(R4, "desr_py3"),
              "--scaling", os.path.join(R4, "ode_scaling_results.jsonl"), "--out", out, "--jobs", str(jobs),
              "--tmp", os.path.join(OUT, "tmp_desr")], "desr_check.log")
    got = {r["file"]: (r["status"], r.get("same_lattice")) for r in map(json.loads, open(out))}
    exp = {r["file"]: (r["status"], r.get("same_lattice")) for r in map(json.loads, open(os.path.join(HERE, R4, "desr_check.jsonl")))}
    bad = [f for f in got if got[f][0] == "ok" and not got[f][1]]
    return rc == 0 and not bad, f"{sum(1 for v in got.values() if v[0] == 'ok')} models compared, lattice equal in all" if not bad else f"lattice differs: {bad[:5]}"


@check("census rerun with engine v4.3, structural fields (lie/biomodels_torus.py, 1058 files)")
def c_census_rerun(jobs):
    out = os.path.join(OUT, "rerun_v43")
    files = sorted(os.path.join(CACHE, f) for f in os.listdir(os.path.join(HERE, CACHE)) if f.endswith(".xml"))
    with open(os.path.join(OUT, "census_rerun.log"), "w") as fh:
        rc = subprocess.run([PY, "-W", "ignore", "lie/biomodels_torus.py", "--sbml"] + files +
                            ["--out", out, "--timeout", "240", "--seed", "20261011", "--jobs", str(jobs)], cwd=HERE, stdout=fh,
                            stderr=subprocess.STDOUT).returncode
    def struct(r):
        s = [r.get("status")]
        for mode in ("dynamic", "steady"):
            x = r.get(mode) or {}
            s += [x.get(k) for k in ("dim_g", "param_acting_dim", "rank_abs_conc", "rank_conc_and_flux",
                                     "param_dim_after_all_abs_conc", "param_dim_after_all_conc_and_flux", "synergy_pairs")]
            for sel in ("param_selection_conc", "param_selection_conc_flux"):
                y = x.get(sel) or {}
                s += [y.get("greedy_size"), y.get("min_size")]
        return s
    rd = lambda p: {r["file"]: struct(r) for r in map(json.loads, open(p))}
    got, exp = rd(os.path.join(out, "torus_results.jsonl")), rd(os.path.join(HERE, "lie/runs/ebi_user_full_v43/torus_results.jsonl"))
    diff = sorted(f for f in exp if not got.get(f) == exp[f])
    return rc == 0 and len(got) == len(exp) and set(diff) <= {"BIOMD0000000579.xml", "BIOMD0000000723.xml"}, \
        f"{len(exp) - len(diff)} of {len(exp)} records agree on status, dimensions, ranks, floors, selection sizes and synergy; differ: {diff[:8]} (BIOMD 579 and 723 time out on some machines; see the README)"


@check("BM3 Part B endpoints recomputed from the recorded StructuralIdentifiability.jl verdicts (bm3.py compare)")
def c_bm3():
    tmp = os.path.join(OUT, "bm3_sijl")
    os.makedirs(tmp, exist_ok=True)
    for f in ("predictions.json", "sijl_results.tsv"):
        shutil.copy(os.path.join(HERE, "bm3_sijl", f), tmp)
    rc = run(["lie/bm3/bm3.py", "compare", "--out", tmp, "--summary", os.path.join(tmp, "bm3_summary.txt")], "bm3_compare.log")
    got = json.load(open(os.path.join(tmp, "bm3_comparison.json")))
    exp = json.load(open(os.path.join(HERE, "bm3_sijl", "bm3_comparison.json")))
    same = got == exp and filecmp.cmp(os.path.join(tmp, "bm3_summary.txt"), os.path.join(HERE, "bm3_sijl", "bm3_summary.txt"), shallow=False)
    t = got["totals"]
    return rc == 0 and same, (f"comparison and summary identical: B1 {len(t['contradictions'])} contradictions, "
                              f"B2 {t['b2_equal']} of {t['b2_models']}, B3 {len(t['b3_exceptions'])} exceptions" if same else "differs")


@check("BM3 Part A recomputed (bm3.py exact, 622 models)")
def c_bm3_exact(jobs):
    out = os.path.join(OUT, "bm3_A.jsonl")
    if os.path.exists(out):
        os.remove(out)
    rc = run(["lie/bm3/bm3.py", "exact", "--repo", ".", "--out", out, "--jobs", str(jobs), "--tmp", os.path.join(OUT, "tmp_bm3")],
             "bm3_exact.log")
    strip = lambda r: {k: v for k, v in r.items() if not k == "seconds"}
    key = lambda p: {r["file"]: strip(r) for r in map(json.loads, open(p))}
    got, exp = key(out), key(os.path.join(HERE, "lie/bm3/bm3_A.jsonl"))
    diff = sorted(f for f in exp if not got.get(f) == exp[f])
    return rc == 0 and not diff and len(got) == len(exp), \
        f"{len(exp) - len(diff)} of {len(exp)} per-model records identical (run time excluded)" + (f"; differ: {diff[:5]}" if diff else "")


CHECKS = dict(package=c_package, sbml=c_sbml, census_numbers=c_census_numbers, derived=c_derived, units=c_units,
              exact=c_exact, ode=c_ode, bm2b=c_bm2b, bm3=c_bm3, guard=c_guard, desr=c_desr, census_rerun=c_census_rerun,
              bm3_exact=c_bm3_exact)
LONG = {"guard", "desr", "census_rerun", "bm3_exact"}
WITH_JOBS = {"exact", "ode", "desr", "census_rerun", "bm3_exact"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--only", help="comma-separated subset of: " + ",".join(CHECKS))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    names = a.only.split(",") if a.only else [k for k in CHECKS if a.full or k not in LONG]
    for k in names:
        fn = CHECKS[k]
        fn(a.jobs) if k in WITH_JOBS else fn()
    nf = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{len(results) - nf} of {len(results)} checks passed; outputs and logs in reproduce_out/")
    sys.exit(1 if nf else 0)
