"""Rerun the separate implementation of 7-8 December 2026 from a clean copy of this package, without editing any archived file.

The scripts in recomputation_21/code, final_qualification/code and median_tie/ are kept exactly as they were run, so that they
match their logs and the MANIFEST.txt of each directory. They load one another from /home/claude/p3/code and use
/tmp/_a09_scratch. This runner copies them into a work directory, replaces those two path prefixes in the copies only, runs
every step in the recorded order, and compares each output with the archived file of the same name.

Usage:
  python3 -I autodry/reproduce/run_pipeline.py --xlsx Data_File_S2.xlsx --work WORKDIR [--rscript Rscript] [--python python3]
                                               [--with-bootstrap] [--only STEP[,STEP...]]

  --xlsx            Data_File_S2.xlsx from https://doi.org/10.5061/dryad.cfxpnvxdh (checked against its SHA-256 before use)
  --work            an empty or new directory outside the package; everything is written there
  --rscript         Rscript of R 4.3.3 with sicegar 0.2.4 and minpack.lm 1.2-4 (default: Rscript on PATH)
  --python          Python 3.13 with the packages of requirements.txt (default: the interpreter running this script)
  --with-bootstrap  also run the second bootstrap (b02), about 35 minutes per threshold on two cores; by default the archived
                    bootstrap results are copied in as inputs of the later steps and marked as such in the comparison
  --only            run only the named steps (their inputs must already be in WORKDIR)

Writes WORKDIR/staging.csv (each staged copy, its hash before and after the path replacement), WORKDIR/logs/ (one log per step),
WORKDIR/comparison.csv (every compared output: identical, differs, missing) and WORKDIR/SUMMARY.txt.
"""
import argparse, csv, hashlib, os, re, shutil, subprocess, sys, time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S2_SHA256 = "a016f8b36468dba0a737fcf7e485a63918338d4dad49a0ef2481419a37dfb240"
CODE_DIRS = ["recomputation_21/code", "final_qualification/code", "median_tie"]
R21, FQ, MT = "recomputation_21", "final_qualification", "median_tie"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def steps(W):
    """(name, kind, script, args, cwd, [(work output, archived file)], archived log). Paths in args are inside W."""
    s2, wl, out, outB, wB = f"{W}/s2csv", f"{W}/p3/wells", f"{W}/p3/out", f"{W}/p3/outB", f"{W}/p3/wellsB"
    fits, curves = f"{out}/fits_R_with_python.csv", f"{out}/curves_R_with_python.csv"
    std = [s2, wl, fits, curves]
    o = lambda name, arch: (f"{out}/{name}", arch)
    ob = lambda name: (f"{outB}/{name}", f"{FQ}/outB/{name}")
    wells = [(f"{wl}/{f}", f"{R21}/wells/{f}") for f in sorted(os.listdir(os.path.join(PKG, R21, "wells")))]
    return [
        ("s2_map", "py", "s2_map.py", [None, s2], W, [], f"{R21}/logs/s2_map_log.txt"),
        ("a01", "py", "a01_global_checks_and_export.py", [s2, wl], W, wells, f"{R21}/logs/a01_log.txt"),
        ("a02_R", "R", "a02_fits.R", [wl, out], W, [o("fits_R.csv", f"{R21}/out/fits_R.csv"), o("curves_R.csv", f"{R21}/out/curves_R.csv")],
         f"{R21}/logs/a02_fits_R_v2_log.txt"),
        ("a03", "py", "a03_python_fits.py", [wl, f"{out}/fits_R.csv", f"{out}/candidates.csv"], W, [o("candidates.csv", f"{R21}/out/candidates.csv")],
         f"{R21}/logs/a03_python_fits_log.txt"),
        ("a02_R_with_python", "R", "a02_fits.R", [wl, out, f"{out}/candidates.csv"], W,
         [o("fits_R_with_python.csv", f"{R21}/out/fits_R_with_python.csv"), o("curves_R_with_python.csv", f"{R21}/out/curves_R_with_python.csv")],
         f"{R21}/logs/a02_fits_R_with_python_log.txt"),
        ("a04", "py", "a04_median_probe.py", [s2], W, [], f"{R21}/logs/a04_median_probe_log.txt"),
        ("a05", "py", "a05_median_cells.py", [s2, wl, f"{out}/median_cells.csv"], W, [o("median_cells.csv", f"{R21}/out/median_cells.csv")],
         f"{R21}/logs/a05_median_cells_log.txt"),
        ("a06", "py", "a06_score.py", std + [out], W,
         [o("evidence_table.csv", f"{R21}/out/evidence_table.csv"), o("descriptor_detail.csv", f"{R21}/out/descriptor_detail.csv"),
          o("all_candidates_scored.csv", f"{R21}/out/all_candidates_scored.csv")], f"{R21}/logs/a06_score_log.txt"),
        ("a07", "py", "a07_posthoc_stationarity.py", [wl, fits, f"{out}/all_candidates_scored.csv", f"{out}/posthoc_stationarity.csv"], W,
         [o("posthoc_stationarity.csv", f"{R21}/out/posthoc_stationarity.csv")], f"{R21}/logs/a07_posthoc_log.txt"),
        ("a08", "py", "a08_posthoc_gradient_components.py", [wl, fits], W, [], f"{R21}/logs/a08_posthoc_gradient_log.txt"),
        ("a09", "py", "a09_posthoc_expanded.py", std + [f"{out}/posthoc_expanded.csv"], W,
         [o("posthoc_expanded.csv", f"{R21}/out/posthoc_expanded.csv"), o("posthoc_expanded.csv", f"{MT}/posthoc_expanded.csv")],
         f"{R21}/logs/a09_posthoc_expanded_log.txt"),
        ("a10", "py", "a10_posthoc_expanded_variants.py", std, W, [], f"{R21}/logs/a10_posthoc_expanded_variants_log.txt"),
        ("a11", "py", "a11_posthoc_expanded_rawcompare.py", std, W, [], f"{R21}/logs/a11_posthoc_expanded_rawcompare_log.txt"),
        ("a13", "py", "a13_figure.py", [wl, fits, f"{out}/evidence_table.csv", f"{out}/per_well_audit_figure.png"], W,
         [o("per_well_audit_figure.png", f"{R21}/out/per_well_audit_figure.png")], None),
        ("a14", "py", "a14_posthoc_tie_conventions.py", std + [f"{out}/posthoc_tie_conventions.csv"], W,
         [o("posthoc_tie_conventions.csv", f"{MT}/posthoc_tie_conventions.csv")], f"{MT}/a14_posthoc_tie_conventions_log.txt"),
        ("a15", "py", "a15_compare_with_owner_audit.py", [f"{out}/posthoc_tie_conventions.csv"], W, [], f"{MT}/a15_compare_log.txt"),
        ("a16", "py", "a16_tie_gap.py", [s2, wl], W, [], f"{MT}/a16_tie_gap_log.txt"),
        ("a17", "py", "a17_domain_evidence.py", [s2, f"{out}/domain_evidence.csv"], W,
         [o("domain_evidence.csv", f"{FQ}/out/domain_evidence.csv"), o("domain_evidence_three_means.csv", f"{FQ}/out/domain_evidence_three_means.csv")],
         f"{FQ}/logs/a17_domain_evidence_log.txt"),
        ("a18_all", "py", "a18_domains.py", std + [out, "all"], W, [o("domains_all.csv", f"{FQ}/out/domains_all.csv")], f"{FQ}/logs/a18_domains_all_log.txt"),
        ("a18_VPS21", "py", "a18_domains.py", std + [out, "w02"], W, [o("domains_w02.csv", f"{FQ}/out/domains_w02.csv")], f"{FQ}/logs/a18_domains_VPS21_log.txt"),
        ("a19", "py", "a19_domain_summary.py", std + [out], W, [o("domains_summary.csv", f"{FQ}/out/domains_summary.csv")], f"{FQ}/logs/a19_domain_summary_log.txt"),
        ("b00", "py", "b00_fastmodel_check.py", [wl], W, [], f"{FQ}/logs/b00_fastmodel_check_log.txt"),
        ("b01", "py", "b01_cohort_threshold_lr.py", [s2, outB], W, [ob("lr_asymptotic.csv")], f"{FQ}/logs/b01_log.txt"),
        ("b02", "bootstrap", None, None, W, [ob(f"bootstrap_{b}_shard{k}.csv") for b in ("70.77", "82.1") for k in (0, 1)], None),
        ("b03", "py", "b03_export_cohort.py", [s2, outB, wB], W, [(f"{wB}/index.csv", f"{FQ}/wellsB/index.csv")], None),
        ("b04_R", "R", "b04_describe_constrained.R", [wB, outB], W, [ob("constrained_desc.csv"), ob("constrained_curves.csv")], None),
        ("b05", "py", "b05_score_constrained.py", std + [wB, outB], W, [ob("constrained_scores.csv")], f"{FQ}/logs/b05_log.txt"),
        ("b06_70.77", "py", "b06_compare_bootstrap.py", [outB, "70.77"], W, [ob("bootstrap_70.77_all.csv")], f"{FQ}/logs/b06_70.77_log.txt"),
        ("b06_82.1", "py", "b06_compare_bootstrap.py", [outB, "82.1"], W, [ob("bootstrap_82.1_all.csv")], f"{FQ}/logs/b06_82.1_log.txt"),
        ("c01", "py", "c01_report.py", [out, outB, f"{out}/PAPER_III_FINAL_QUALIFICATION_2026-12-07.md"], W,
         [o("PAPER_III_FINAL_QUALIFICATION_2026-12-07.md", f"{FQ}/out/PAPER_III_FINAL_QUALIFICATION_2026-12-07.md")], None),
        ("evidence_table_full", "archived_input", None, None, W, [o("evidence_table_full.csv", f"{R21}/out/evidence_table_full.csv")], None),
        ("make_si", "py", "make_si.py", [], f"{W}/si_build",
         [(f"{W}/si_build/si/{f}", f"supporting_information/{f}") for f in ("S1_Table.csv", "S2_Table.csv", "S3_Table.csv", "S4_Table.csv", "S1_File.txt")], None),
        ("figs_1_3", "pkgpy", "figures/make_figs.py", [f"{W}/figures"], W, [(f"{W}/figures/Fig{i}.tif", f"figures/Fig{i}.tif") for i in (1, 2, 3)], None),
        ("fig_4", "pkgpy", "figures/make_fig4_r2.py", [f"{PKG}/figures/source/ta_outcomes.csv", f"{PKG}/figures/source/torc1_threshold.csv",
                                                     f"{PKG}/figures/source/torc1_17case_R_results.csv", f"{W}/figures_r2"], W,
         [(f"{W}/figures_r2/Fig4.tif", "figures/Fig4.tif")], None),
    ]


def stage(W):
    """Copy the as-run scripts into W/p3/code and W/si_build, replacing the two path prefixes in the copies only."""
    code = f"{W}/p3/code"; os.makedirs(code); os.makedirs(f"{W}/si_build/si"); os.makedirs(f"{W}/tmp/_a09_scratch")
    for d in ("wells", "out", "outB", "wellsB"):
        os.makedirs(f"{W}/p3/{d}")
    sources = {}
    for d in CODE_DIRS:
        for fn in sorted(os.listdir(os.path.join(PKG, d))):
            if fn.endswith((".py", ".R")):
                src = os.path.join(PKG, d, fn)
                if fn in sources and sha256(sources[fn]) != sha256(src):
                    sys.exit(f"two different files named {fn}: {sources[fn]} and {src}")
                sources.setdefault(fn, src)
    targets = [(fn, src, f"{code}/{fn}") for fn, src in sources.items()]
    targets.append(("make_si.py", os.path.join(PKG, "supporting_information", "make_si.py"), f"{W}/si_build/make_si.py"))
    rows = []
    for fn, src, dst in targets:
        text = open(src, "rb").read().decode("utf-8")
        n1, n2 = text.count("/home/claude/p3"), text.count("/tmp/_a09_scratch")
        new = text.replace("/home/claude/p3", f"{W}/p3").replace("/tmp/_a09_scratch", f"{W}/tmp/_a09_scratch")
        if "/home/claude" in new.replace(W, "") or "/mnt/" in new:
            sys.exit(f"{fn}: an absolute path remains after the replacement")
        open(dst, "wb").write(new.encode("utf-8"))
        rows.append(dict(file=os.path.relpath(src, PKG).replace(os.sep, "/"), sha256_archived=sha256(src), staged_as=os.path.relpath(dst, W).replace(os.sep, "/"),
                         sha256_staged=sha256(dst), replaced_home_claude_p3=n1, replaced_tmp_a09_scratch=n2))
    with open(f"{W}/staging.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return len(rows)


def run(cmd, cwd, log, timeout):
    t0 = time.time()
    with open(log, "wb") as f:
        p = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
    return p.returncode, time.time() - t0


TIMING = [(re.compile(r"^(real|user|sys)\t.*$"), ""), (re.compile(r"\((\d+)s\)"), "(Ns)"), (re.compile(r"time per fit [0-9.]+ ms"), "time per fit N ms"),
          (re.compile(r"\| \d+s$"), "| Ns")]


def log_status(new, old):
    """identical; same apart from timing (lines of the shell's time command, elapsed seconds); or differs."""
    if sha256(new) == sha256(old):
        return "identical"
    def norm(path):
        lines = []
        for line in open(path, encoding="utf-8", errors="replace").read().splitlines():
            for pat, rep in TIMING:
                line = pat.sub(rep, line)
            if line.strip():
                lines.append(line.rstrip())
        return lines
    return "same apart from timing" if norm(new) == norm(old) else "differs"


def csv_delta(a, b):
    """Largest absolute and relative difference between numeric cells of two CSV files of the same shape, and the count of other differing cells."""
    ra = list(csv.reader(open(a, newline=""))); rb = list(csv.reader(open(b, newline="")))
    if len(ra) != len(rb) or any(len(x) != len(y) for x, y in zip(ra, rb)):
        return "shape differs"
    mabs = mrel = 0.0; text = cells = 0
    for x, y in zip(ra, rb):
        for u, v in zip(x, y):
            if u == v:
                continue
            cells += 1
            try:
                fu, fv = float(u), float(v)
            except ValueError:
                text += 1; continue
            d = abs(fu - fv); mabs = max(mabs, d); mrel = max(mrel, d / max(abs(fu), abs(fv), 1e-300))
    return f"{cells} cells differ; non-numeric {text}; max abs diff {mabs:.3g}; max rel diff {mrel:.3g}"


def image_delta(a, b):
    """Pixel comparison of two raster images (needs Pillow and NumPy in the interpreter running this script)."""
    if not a.lower().endswith((".tif", ".png")):
        return ""
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return "pixels not compared (Pillow or NumPy not available)"
    x, y = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if x.size != y.size:
        return f"size {x.size} against {y.size}"
    d = np.abs(np.asarray(x, int) - np.asarray(y, int)).max(axis=2)
    return f"{int((d > 0).sum())} of {d.size} pixels differ" if d.max() else "pixels identical; file bytes differ"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--xlsx", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--rscript", default="Rscript"); ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--with-bootstrap", action="store_true"); ap.add_argument("--only", default="")
    a = ap.parse_args()
    W = os.path.abspath(a.work).replace(os.sep, "/")
    if any(c in W for c in "\"'\\"):
        sys.exit("the work directory path must not contain quotes or backslashes")
    if os.path.commonpath([os.path.abspath(a.work), PKG]) == PKG:
        sys.exit("the work directory must be outside the package")
    only = [x for x in a.only.split(",") if x]
    if not only:
        if os.path.exists(W) and os.listdir(W):
            sys.exit("the work directory must be empty or new")
        if sha256(a.xlsx) != S2_SHA256:
            sys.exit(f"{a.xlsx}: SHA-256 differs from {S2_SHA256}")
        os.makedirs(W, exist_ok=True); os.makedirs(f"{W}/s2csv"); os.makedirs(f"{W}/logs")
        print(f"staged {stage(W)} scripts in {W}/p3/code and {W}/si_build", flush=True)
    table, summary = [], []
    for name, kind, script, args, cwd, outputs, arch_log in steps(W):
        if only and name not in only:
            continue
        log = f"{W}/logs/{name}_log.txt"
        if kind == "archived_input":                       # no script in the package writes this file; it is copied in, not compared
            for wpath, arch in outputs:
                shutil.copyfile(os.path.join(PKG, arch), wpath)
            summary.append(f"{name:18s} not regenerated: archived file copied in as an input of the next step (no script in the package writes it)")
            print(summary[-1], flush=True); continue
        if kind == "bootstrap":
            if a.with_bootstrap:
                procs = []
                for b0 in ("70.77", "82.1"):
                    for k in ("0", "1"):
                        lf = open(f"{W}/logs/b02_{b0}_shard{k}.log", "wb")
                        procs.append(subprocess.Popen([a.python, "-I", f"{W}/p3/code/b02_bootstrap.py", f"{W}/s2csv", f"{W}/p3/outB", b0, k, "2"],
                                                      cwd=W, stdout=lf, stderr=subprocess.STDOUT))
                    for p in procs[-2:]:
                        p.wait()
                rc = max(p.returncode for p in procs); status = f"ran, exit {rc}"
            else:
                for _, arch in outputs:
                    shutil.copyfile(os.path.join(PKG, arch), f"{W}/p3/outB/{os.path.basename(arch)}")
                status = "not run: archived bootstrap results copied in as inputs of b06, c01 and make_si"
            summary.append(f"{name:18s} {status}"); print(summary[-1], flush=True)
            if not a.with_bootstrap:
                continue
        else:
            if script == "s2_map.py":
                args = [os.path.abspath(a.xlsx)] + args[1:]
            exe = [a.rscript] if kind == "R" else [a.python, "-I"]
            if kind == "pkgpy":                            # the figure scripts need no path edits; they run from the package and write only to W
                path = os.path.join(PKG, *script.split("/")); os.makedirs(args[-1], exist_ok=True)
            else:
                path = f"{W}/si_build/{script}" if script == "make_si.py" else f"{W}/p3/code/{script}"
            rc, secs = run(exe + [path] + args, cwd, log, timeout=6 * 3600)
            same_log = "" if arch_log is None else "log " + log_status(log, os.path.join(PKG, arch_log))
            if arch_log:
                table.append(dict(step=name, output=os.path.relpath(log, W), archived=arch_log, status=same_log[4:], detail=""))
            summary.append(f"{name:18s} exit {rc}, {secs:7.1f} s  {same_log}"); print(summary[-1], flush=True)
            if rc != 0:
                break
        for wpath, arch in outputs:
            ap_ = os.path.join(PKG, arch)
            if not os.path.exists(wpath):
                table.append(dict(step=name, output=os.path.relpath(wpath, W), archived=arch, status="missing", detail=""))
            elif sha256(wpath) == sha256(ap_):
                table.append(dict(step=name, output=os.path.relpath(wpath, W), archived=arch, status="identical", detail=""))
            else:
                table.append(dict(step=name, output=os.path.relpath(wpath, W), archived=arch, status="differs",
                                  detail=csv_delta(wpath, ap_) if arch.endswith(".csv") else image_delta(wpath, ap_)))
    with open(f"{W}/comparison{'_' + '_'.join(only) if only else ''}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["step", "output", "archived", "status", "detail"]); w.writeheader(); w.writerows(table)
    outs = [r for r in table if not r["output"].startswith("logs/")]
    counts = {s: sum(r["status"] == s for r in outs) for s in ("identical", "differs", "missing")}
    lines = summary + ["", f"outputs compared with the archived files: {counts}"] + [f"  {r['status']:9s} {r['archived']}  {r['detail']}" for r in outs if r["status"] != "identical"]
    open(f"{W}/SUMMARY{'_' + '_'.join(only) if only else ''}.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[len(summary):]))
    return 0 if counts["differs"] == counts["missing"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
