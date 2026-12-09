#!/usr/bin/env python3
"""Single entry point for reproducing the numbers in
"From prediction gain to measurement choice in budget-one metabolite reconstruction" (Anas Enoch).

    python3 -I -B reproduce.py verify     Level A, seconds. Reads saved outputs only.
    python3 -I -B reproduce.py replay     Level B, about 5 minutes. Reruns the analyses that need no external
                                          data in a temporary copy and compares every output with the saved one.
    python3 -I -B reproduce.py all        Both.

Options for replay:
    --research-repo PATH   Also run the G1-R timing check. PATH is a clone of
                           https://github.com/Anas-Enoch/Pathway_Identifiability that contains commit 833c072.
    --keep                 Keep the temporary working copy and print its location.
    --report FILE          Write a JSON summary of every check.

No step reads participant-level data, downloads anything or modifies this package. Replay copies only the files
listed in SHA256SUMS.txt and MANIFEST.csv into a temporary directory and runs there. The exit status is 0 only if every
check passes. This script is not part of the frozen analyses; it calls them unchanged.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PKG = Path(__file__).resolve().parent
VERSION = "1.0.0"
RESULTS: list[dict] = []


# ----------------------------------------------------------------------------------------------------------------------
# Output helpers
# ----------------------------------------------------------------------------------------------------------------------
def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(level: str, name: str, ok: bool, detail: str) -> bool:
    RESULTS.append({"level": level, "check": name, "ok": bool(ok), "detail": detail})
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
    return ok


def run(cmd: list[str], cwd: Path, log: Path | None = None) -> tuple[int, str]:
    """Run a command with the current interpreter in isolated mode; return (exit code, combined output)."""
    proc = subprocess.run([sys.executable, "-I", "-B", *cmd], cwd=cwd, capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    if log is not None:
        log.write_text(out)
    return proc.returncode, out


def environment() -> dict:
    env = {"python": platform.python_version(), "platform": f"{platform.system()} {platform.machine()}"}
    for mod in ("numpy", "scipy", "pandas"):
        try:
            env[mod] = __import__(mod).__version__
        except Exception:  # pragma: no cover - reported, not fatal here
            env[mod] = "not installed"
    return env


# ----------------------------------------------------------------------------------------------------------------------
# Level A: saved outputs only
# ----------------------------------------------------------------------------------------------------------------------
def package_files() -> list[str]:
    """Files that make up the package: every path in SHA256SUMS.txt and MANIFEST.csv, plus those two files."""
    paths = {"SHA256SUMS.txt", "MANIFEST.csv"}
    for line in (PKG / "SHA256SUMS.txt").read_text().splitlines():
        if line.strip():
            paths.add(line.split(None, 1)[1].lstrip("*").strip())
    with open(PKG / "MANIFEST.csv", newline="") as fh:
        paths.update(row["path"] for row in csv.DictReader(fh))
    return sorted(paths)


def check_hashes() -> bool:
    bad, n = [], 0
    for line in (PKG / "SHA256SUMS.txt").read_text().splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        name = name.lstrip("*").strip()
        n += 1
        p = PKG / name
        if not p.is_file() or sha(p) != digest:
            bad.append(name)
    ok1 = record("A", "SHA256SUMS.txt", not bad, f"{n - len(bad)} of {n} files match" + (f"; differ or missing: {bad[:5]}" if bad else ""))
    mbad, m = [], 0
    with open(PKG / "MANIFEST.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            m += 1
            p = PKG / row["path"]
            if not p.is_file() or sha(p) != row["sha256"]:
                mbad.append(row["path"])
    ok2 = record("A", "MANIFEST.csv", not mbad, f"{m - len(mbad)} of {m} listed hashes match" + (f"; differ or missing: {mbad[:5]}" if mbad else ""))
    return ok1 and ok2


def check_paper_numbers() -> bool:
    code, out = run(["paper_number_check_v0.1.py", "."], PKG)
    last = [l for l in out.splitlines() if l.strip()][-1:] or [""]
    mism = sum(1 for l in out.splitlines() if l.startswith("MISMATCH"))
    return record("A", "paper_number_check_v0.1.py (Sections 3.1-4.5, Tables 1, 2, 4)",
                  code == 0 and mism == 0 and "0 mismatches" in last[0], last[0].strip())


def check_h_result() -> bool:
    code, out = run(["h_result_check.py", "NHANES_FA_ADJACENT_CYCLE_H_RESULT.json",
                     "NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json", "NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json", "."], PKG)
    ok_n = sum(1 for l in out.splitlines() if re.search(r"\bOK\b", l))
    mm_n = sum(1 for l in out.splitlines() if "MISMATCH" in l)
    # The checker can print MISMATCH and still exit 0, so the labels are counted here.
    return record("A", "h_result_check.py (2013-14 evaluation record chain and figures)",
                  code == 0 and ok_n > 0 and mm_n == 0, f"{ok_n} OK, {mm_n} MISMATCH")


def check_stability_numbers() -> bool:
    """Section 4.3 and Table 3, recomputed from the saved stability outputs. These are not in paper_number_check."""
    import numpy as np
    from scipy.stats import binom

    pred = json.loads((PKG / "nhanes_fa_prediction_v0.4.json").read_text())["table"]
    fit = json.loads((PKG / "nhanes_fa_stab_out/dev_fit.json").read_text())
    screen = json.loads((PKG / "nhanes_fa_stab_out/screen_v0.4.json").read_text())
    attr = json.loads((PKG / "nhanes_fa_stability_margin_check_result_local.json").read_text())["b_reproduction_and_attribution_at_n_dev"]
    B, NEED, sizes = 2000, 1950, range(1200, 2401)
    rows: list[tuple[str, str, str]] = []
    pc = lambda x, d=1: f"{100 * x:.{d}f}%"

    # Table 3: full-fit relative gap and reversal frequencies at n = 1,725.
    printed_gap = ["23.54%", "11.28%", "20.80%", "50.54%", "25.46%"]
    printed_mg = ["0%", "6.30%", "0.04%", "0%", "0%"]
    printed_me = ["0%", "20.37%", "3.57%", "0%", "0.05%"]
    fmt_rev = lambda v: "0%" if v == 0 else pc(v, 2)
    for b, (lead, runner) in enumerate(fit["fixed_pairs"]):
        s = fit["full_fit_scores"][b]
        got = (pc((s[lead] - s[runner]) / s[lead], 2), fmt_rev(pred["MG"]["1725"]["ds_reversal_prob"][b]),
               fmt_rev(pred["ME"]["1725"]["ds_reversal_prob"][b]))
        rows.append((f"Table 3 block {b + 1}: gap, Gaussian and empirical reversal",
                     f"{printed_gap[b]} {printed_mg[b]} {printed_me[b]}", " ".join(got)))

    # Section 4.3: disagreement and attribution at the development size.
    mg, me = attr["MG"], attr["ME"]
    rows.append(("4.3 cycles with any disagreement (Gaussian, empirical)", "272 (13.6%), 746 (37.3%)",
                 f"{mg['cycles_with_disagreement']} ({pc(mg['cycles_with_disagreement'] / B)}), "
                 f"{me['cycles_with_disagreement']} ({pc(me['cycles_with_disagreement'] / B)})"))
    rows.append(("4.3 all 25 picks equal to development", "85.0%, 58.1%",
                 f"{pc(mg['cycles_with_all_25_picks_equal_to_development'] / B)}, {pc(me['cycles_with_all_25_picks_equal_to_development'] / B)}"))
    rows.append(("4.3 unanimous within blocks but different from development", "28, 92",
                 f"{mg['cycles_with_C_eq_0'] - mg['cycles_with_all_25_picks_equal_to_development']}, "
                 f"{me['cycles_with_C_eq_0'] - me['cycles_with_all_25_picks_equal_to_development']}"))
    g1 = mg["cycles_with_disagreement_in_exactly_one_block_by_block"]
    e1 = me["cycles_with_disagreement_in_exactly_one_block_by_block"]
    rows.append(("4.3 Gaussian: only block 2, only block 3", "269, 3", f"{g1[1]}, {g1[2]}"))
    rows.append(("4.3 empirical: only block 2, 3, 5; more than one", "545, 137, 1, 63",
                 f"{e1[1]}, {e1[2]}, {e1[4]}, {me['cycles_with_disagreement_in_two_or_more_blocks']}"))

    # Section 4.3: sharpness screen.
    U = {pred["MG"][str(n)]["U"] for n in sizes}
    rows.append(("4.3 Gaussian upper limit at all 1,201 sizes; sizes passing the cap of 5", "6; 0",
                 f"{','.join(map(str, sorted(U)))}; {screen['b_sharpness']['n_assessable']}"))
    c4 = np.array([sum(pred["MG"][str(n)]["hist_C"][:5]) for n in sizes], float)
    imax = int(np.argmax(c4))
    rows.append(("4.3 Gaussian counts C <= 4 at n = 1,725; largest count and its size", "1,904; 1,946 at 2,273",
                 f"{int(c4[1725 - 1200]):,}; {int(c4[imax]):,} at {1200 + imax:,}"))

    # Quadratic-logit trend: the same IRLS fit as nhanes_fa_stability_margin_check.py part (a).
    ns = np.arange(1200, 2401)
    x = (ns - 1800) / 600.0
    X = np.column_stack([np.ones_like(x), x, x * x])
    beta = np.array([math.log(c4.mean() / (B - c4.mean())), 0.0, 0.0])
    for _ in range(100):
        eta = X @ beta
        p = 1 / (1 + np.exp(-eta))
        w = B * p * (1 - p)
        new = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * (eta + (c4 - B * p) / w)))
        done = np.max(np.abs(new - beta)) < 1e-12
        beta = new
        if done:
            break
    p = 1 / (1 + np.exp(-(X @ beta)))
    se = np.sqrt(B * p * (1 - p))
    short = [round(float(NEED - B * p[n - 1200])) for n in (1725, 2273, 2400)]
    rows.append(("4.3 trend shortfall at n = 1,725, 2,273, 2,400", "67, 27, 20", ", ".join(map(str, short))))
    normal = np.array([0.5 * math.erfc(((NEED - 0.5 - B * a) / s) / math.sqrt(2)) for a, s in zip(p, se)])
    exact = binom.sf(NEED - 1, B, p)
    rows.append(("4.3 chance of at least one crossing: exact binomial; normal approximation", "29.5%; 41.0%",
                 f"{pc(1 - np.prod(1 - exact))}; {pc(1 - np.prod(1 - normal))}"))

    # Section 4.3: separation between the two fitted models.
    above6 = [sum(pred["ME"][str(n)]["hist_C"][7:]) / B for n in sizes]
    rows.append(("4.3 empirical cycles above the Gaussian set [0, 6] at 1,725; range over sizes", "3.15%; 0.80-6.70%",
                 f"{pc(above6[1725 - 1200], 2)}; {100 * min(above6):.2f}-{pc(max(above6), 2)}"))
    rows.append(("4.3 empirical cycles above a set ending at 4, n = 1,725", "17.55%",
                 pc(sum(pred["ME"]["1725"]["hist_C"][5:]) / B, 2)))

    bad = 0
    for label, printed, got in rows:
        same = printed.replace(",", "") == got.replace(",", "")
        bad += not same
        print(f"      {'OK      ' if same else 'MISMATCH'} {label}: printed {printed} | recomputed {got}")
    return record("A", "Table 3 and Section 4.3 stability figures (recomputed here)", bad == 0,
                  f"{len(rows) - bad} of {len(rows)} agree")


def check_archive_and_development_numbers() -> bool:
    """Sections 4.1 and 4.2 figures not covered by paper_number_check.

    The Paper IV sensitivity and the development agreement counts are recomputed from saved JSON. The REML and N2
    figures come from the 186-record archive, which is not in this package; for those the check confirms only that
    the printed values are the ones in the saved records (transcription)."""
    rows: list[tuple[str, str, str]] = []
    p4 = json.loads((PKG / "p4e_scale_sensitivity.json").read_text())
    prim = p4["reproduced_primary"]
    total = prim["mean"] * prim["n_records"]
    dropped = p4["rules"]["B_plausibility_gt_10"]["excluded_nonzero_contrasts"]["ST002027_AN003297"]
    rows.append(("4.1 full contrast sum; one record's contribution; mean without it", "+3.59; +5.82; -0.012",
                 f"{total:+.2f}; {dropped:+.2f}; {(total - dropped) / (prim['n_records'] - 1):.3f}"))
    dev = json.loads((PKG / "NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json").read_text())["inference"]["picks"]
    agree = [sum(p[a] == p["G1"] for p in dev) for a in ("NOVA-S", "NOVA-V", "NOVA-U")]
    rows.append(("4.2 development block-folds matching G1: NOVA-S, NOVA-V, NOVA-U", "25, 24, 24 of 25",
                 f"{agree[0]}, {agree[1]}, {agree[2]} of {len(dev)}"))
    reml = (PKG / "PAPER3_REML_CORRECTION.md").read_text()
    n2 = (PKG / "N2_RESULT_RECORD.md").read_text()
    reml_ok = "**0.00867**" in reml and "**[0.00659, 0.01075]**" in reml
    n2_ok = "+0.112%" in n2 and "[+0.029%, +0.221%]" in n2 and "0.29%" in n2
    rows.append(("4.2 REML estimate and interval (transcribed from PAPER3_REML_CORRECTION.md)", "+0.00867 [0.00659, 0.01075]",
                 "+0.00867 [0.00659, 0.01075]" if reml_ok else "not found in record"))
    rows.append(("4.2 N2 NOVA-S contrast and threshold (transcribed from N2_RESULT_RECORD.md)", "+0.112% [0.029%, 0.221%]; 0.29%",
                 "+0.112% [0.029%, 0.221%]; 0.29%" if n2_ok else "not found in record"))
    bad = 0
    for label, printed, got in rows:
        same = printed == got
        bad += not same
        print(f"      {'OK      ' if same else 'MISMATCH'} {label}: printed {printed} | found {got}")
    return record("A", "Sections 4.1 and 4.2 figures outside the number check", bad == 0, f"{len(rows) - bad} of {len(rows)} agree")


def verify() -> bool:
    print("Level A: saved outputs only")
    results = [check_hashes(), check_paper_numbers(), check_h_result(), check_stability_numbers(),
               check_archive_and_development_numbers()]
    return all(results)


# ----------------------------------------------------------------------------------------------------------------------
# Level B: reruns in a temporary copy
# ----------------------------------------------------------------------------------------------------------------------
IGNORED_KEYS = {"sec", "elapsed_s", "runtime", "software", "population_covariance_sha256"}
# Fields that measure floating-point residuals; they pass when both values are below 1e-6.
RESIDUAL = re.compile(r"(relative_error|relative_difference|max_score_difference|marginal_var_check)")


def compare_json(saved: Path, new: Path) -> tuple[bool, str]:
    if sha(saved) == sha(new):
        return True, "identical bytes"
    a, b = json.loads(saved.read_text()), json.loads(new.read_text())
    problems: list[str] = []
    stats = {"floats_differing": 0, "max_rel": 0.0, "residual_fields": 0}

    def walk(x, y, path):
        if len(problems) > 5:
            return
        if isinstance(x, dict) and isinstance(y, dict):
            if set(x) - IGNORED_KEYS != set(y) - IGNORED_KEYS:
                problems.append(f"{path}: keys differ")
                return
            for k in x:
                if k not in IGNORED_KEYS:
                    walk(x[k], y[k], f"{path}.{k}")
        elif isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                problems.append(f"{path}: lengths {len(x)} vs {len(y)}")
                return
            for i, (u, v) in enumerate(zip(x, y)):
                walk(u, v, f"{path}[{i}]")
        elif isinstance(x, float) and isinstance(y, float) and not (isinstance(x, bool) or isinstance(y, bool)):
            if x == y or (math.isnan(x) and math.isnan(y)):
                return
            stats["floats_differing"] += 1
            if RESIDUAL.search(path):
                stats["residual_fields"] += 1
                if not (abs(x) < 1e-6 and abs(y) < 1e-6):
                    problems.append(f"{path}: residual {x!r} vs {y!r}")
                return
            rel = abs(x - y) / max(abs(x), abs(y))
            stats["max_rel"] = max(stats["max_rel"], rel)
            if abs(x - y) > 1e-12 + 1e-9 * max(abs(x), abs(y)):
                problems.append(f"{path}: {x!r} vs {y!r}")
        elif x != y:
            problems.append(f"{path}: {str(x)[:60]} vs {str(y)[:60]}")

    walk(a, b, "")
    if problems:
        return False, "; ".join(problems[:5])
    if stats["floats_differing"] == 0:
        return True, "every compared value identical; bytes differ only in recorded metadata (software versions, timings)"
    return True, (f"equal apart from {stats['floats_differing']} floats within rounding "
                  f"(largest relative difference {stats['max_rel']:.1e}; {stats['residual_fields']} residual-diagnostic fields)")


def make_copy(base: Path, name: str) -> Path:
    dest = base / name
    for rel in package_files():
        src = PKG / rel
        if src.is_file():
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest / rel)
    return dest


def step_nova_d(base: Path) -> bool:
    w = make_copy(base, "nova_d")
    code, out = run(["nova_d_integrity.py"], w, w / "integrity.log")
    if not record("B", "NOVA-D integrity check", code == 0 and "INTEGRITY PASS" in out, "frozen checker on the saved 7,200-record log"):
        return False
    code, _ = run(["nova_d_run.py", "analyze"], w, w / "analyze.log")
    if not record("B", "NOVA-D analysis", code == 0, "nova_d_run.py analyze"):
        return False
    ok = True
    for f in ("nova_d_out/integrity.json", "nova_d_out/nova_d_result.json"):
        same, msg = compare_json(PKG / f, w / f)
        ok &= record("B", f"  {f}", same, msg)
    return ok


G1R_ULP_SHIM = """
import math, sys
sys.path.insert(0, sys.argv[1])
import g1r_run as R
R.LAMBDA_SET = frozenset(set(R.LAMBDA_SET) | {math.nextafter(v, math.inf) for v in R.LAMBDA_SET}
                         | {math.nextafter(v, -math.inf) for v in R.LAMBDA_SET})
import g1r_integrity as I
sys.exit(I.main())
"""


def g1r_only_ulp_differences(w: Path) -> tuple[bool, str]:
    """True when every rejected record fails only because its ridge penalty is within 1 ulp of a grid value."""
    rep = json.loads((w / "g1r_out/integrity.json").read_text())
    probs = {p for r in rep.get("invalid", []) for p in r.get("problems", [])}
    if probs != {"lambda_c not in the frozen search set"} or rep.get("unparsable_count") or rep.get("regret_mismatch_count"):
        return False, f"other problems: {sorted(probs)[:3]}"
    code = ("import json,math,sys;sys.path.insert(0,sys.argv[1]);import g1r_run as R;"
            "L=sorted(R.LAMBDA_SET);vals=set()\n"
            "for line in open(sys.argv[1]+'/g1r_out/replicates.jsonl'):\n"
            " vals.add(json.loads(line)['lambda_c'])\n"
            "bad=[v for v in vals if v not in R.LAMBDA_SET]\n"
            "far=[v for v in bad if not any(v in (math.nextafter(g,math.inf),math.nextafter(g,-math.inf)) for g in L)]\n"
            "print(len(bad),len(far))")
    proc = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(w)], capture_output=True, text=True)
    try:
        nbad, nfar = map(int, proc.stdout.split())
    except ValueError:
        return False, proc.stderr.strip()[-200:]
    return nfar == 0, f"{nbad} distinct penalty value(s) off the local grid, {nfar} by more than 1 ulp"


def step_g1r(base: Path) -> bool:
    w = make_copy(base, "g1r")
    log = w / "g1r_out/replicates.jsonl"
    with gzip.open(w / "g1r_out/replicates.jsonl.gz", "rb") as src, open(log, "wb") as dst:
        shutil.copyfileobj(src, dst)
    pinned = next(l.split()[0] for l in (w / "g1r_out/SHA256SUMS_G1R_v1.0.txt").read_text().splitlines()
                  if l.strip().endswith("replicates.jsonl"))
    if not record("B", "G1-R decompressed log", sha(log) == pinned, "matches the hash in g1r_out/SHA256SUMS_G1R_v1.0.txt"):
        return False
    code, out = run(["g1r_integrity.py"], w, w / "integrity.log")
    if code == 0 and "INTEGRITY PASS" in out:
        record("B", "G1-R integrity check", True, "frozen checker passed unmodified")
    else:
        only_ulp, why = g1r_only_ulp_differences(w)
        if not only_ulp:
            return record("B", "G1-R integrity check", False, f"frozen checker failed: {why}")
        print("      The frozen checker rejects records whose ridge penalty differs from this platform's np.logspace grid\n"
              "      by one unit in the last place. Rerunning it with the grid widened by one ulp in memory only.")
        proc = subprocess.run([sys.executable, "-I", "-B", "-c", G1R_ULP_SHIM, str(w)], cwd=w, capture_output=True, text=True)
        (w / "integrity_ulp.log").write_text(proc.stdout + proc.stderr)
        if not record("B", "G1-R integrity check", proc.returncode == 0 and "INTEGRITY PASS" in proc.stdout,
                      f"passed with a 1-ulp tolerance on the ridge grid ({why}); frozen files unchanged"):
            return False
    code, _ = run(["g1r_run.py", "analyze"], w, w / "analyze.log")
    if not record("B", "G1-R analysis", code == 0, "g1r_run.py analyze, unmodified"):
        return False
    ok = True
    for f in ("g1r_out/integrity.json", "g1r_out/g1r_result.json"):
        same, msg = compare_json(PKG / f, w / f)
        ok &= record("B", f"  {f}", same, msg)
    code, out = run(["paper_number_check_v0.1.py", "."], w)
    last = [l for l in out.splitlines() if l.strip()][-1:] or [""]
    ok &= record("B", "  paper_number_check on the re-analysed outputs", code == 0 and "0 mismatches" in last[0], last[0].strip())
    return ok


def step_population(base: Path) -> bool:
    w = make_copy(base, "population")
    ok = True
    for script, out in (("nova_d_exact_ordering.py", "nova_d_out/exact_ordering.json"),
                        ("nova_d_exact_ordering_alpha_n.py", "nova_d_out/exact_ordering_alpha_n.json")):
        code, _ = run([script], w, w / f"{script}.log")
        if not record("B", f"{script}", code == 0, "exact population covariance of all 72 NOVA-D conditions"):
            ok = False
            continue
        same, msg = compare_json(PKG / out, w / out)
        ok &= record("B", f"  {out}", same, msg)
    return ok


def step_posthoc(base: Path) -> bool:
    w = make_copy(base, "posthoc")
    (w / "replay").mkdir()
    jobs = [
        (["method_enhancement_population_audit_v0.1.py", "--project", ".", "--out", "replay/population_audit.json"],
         "replay/population_audit.json", "METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json"),
        (["method_enhancement_operative_summary_v0.2.py", "--project", ".", "--out", "replay/operative_summary.json"],
         "replay/operative_summary.json", "METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json"),
        (["nhanes_shrinkage_invariance_check_v0.1.py", "--project", ".", "--out", "replay/shrinkage_check.json"],
         "replay/shrinkage_check.json", "NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json"),
        # The saved E1 sensitivity record was produced from the labelled redacted development result.
        (["posthoc_e1_sensitivity_v0.1.py", "NHANES_FA_ADJACENT_CYCLE_H_RESULT.json",
          "NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json", "replay/e1_sensitivity.json"],
         "replay/e1_sensitivity.json", "POSTHOC_E1_SENSITIVITY_v0.1.json"),
        (["nhanes_fa_stability_independent_check.py", "nhanes_fa_prediction_v0.4.json", "nhanes_fa_stab_out/screen_v0.4.json",
          "nhanes_fa_stab_out/dev_fit.json", "--out", "replay/stability_independent.json"],
         "replay/stability_independent.json", "nhanes_fa_stability_independent_check_result.json"),
        (["nhanes_fa_stability_margin_check.py", "nhanes_fa_prediction_v0.4.json", "nhanes_fa_stab_out/dev_fit.json",
          "--runner-dir", ".", "--out", "replay/stability_margin_gaussian.json"],
         "replay/stability_margin_gaussian.json", "nhanes_fa_stability_margin_check_result.json"),
    ]
    ok = True
    for cmd, out, saved in jobs:
        code, _ = run(cmd, w, w / f"replay/{Path(cmd[0]).stem}.log")
        if not record("B", cmd[0], code == 0, f"compared with {saved}"):
            ok = False
            continue
        same, msg = compare_json(PKG / saved, w / out)
        ok &= record("B", f"  {saved}", same, msg)
    return ok


def step_timing(base: Path, research: Path) -> bool:
    out = base / "g1r_timing.json"
    code, log = run([str(PKG / "g1r_evidence_timing_check_v0.1.py"), "--project", str(research), "--out", str(out)], research)
    if not record("B", "g1r_evidence_timing_check_v0.1.py", code == 0, f"run against {research}"):
        print(log[-600:])
        return False
    same, msg = compare_json(PKG / "G1R_EVIDENCE_TIMING_CHECK_v0.1.json", out)
    return record("B", "  G1R_EVIDENCE_TIMING_CHECK_v0.1.json", same, msg)


def replay(research: Path | None, keep: bool) -> bool:
    print("Level B: reruns in a temporary copy (no external data)")
    base = Path(tempfile.mkdtemp(prefix="reproduce_"))
    t0 = time.time()
    try:
        results = []
        for title, fn in (("NOVA-D re-analysis (Section 3.1, Table 1)", step_nova_d),
                          ("G1-R re-analysis (Section 3.2, Tables 1 and 2)", step_g1r),
                          ("NOVA-D population diagnostics (Section 3.1)", step_population),
                          ("Post hoc and stability checks (Sections 4.3 and 4.5)", step_posthoc)):
            print(f" {title}")
            results.append(fn(base))
        if research is not None:
            print(" G1-R timing check (Section 4.5)")
            results.append(step_timing(base, research.resolve()))
        else:
            print(" G1-R timing check skipped: needs --research-repo (a clone of Pathway_Identifiability with commit 833c072)")
        print(f" Level B took {time.time() - t0:.0f} s")
        return all(results)
    finally:
        if keep:
            print(f" Working copy kept at {base}")
        else:
            shutil.rmtree(base, ignore_errors=True)


# ----------------------------------------------------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", choices=["verify", "replay", "all"])
    ap.add_argument("--research-repo", type=Path, default=None)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()
    env = environment()
    print(f"reproduce.py {VERSION}; " + ", ".join(f"{k} {v}" for k, v in env.items()))
    ok = True
    if args.level in ("verify", "all"):
        ok &= verify()
    if args.level in ("replay", "all"):
        ok &= replay(args.research_repo, args.keep)
    failed = [r for r in RESULTS if not r["ok"]]
    print(f"\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed." + ("" if ok else " FAILED."))
    if args.report:
        args.report.write_text(json.dumps({"reproduce_version": VERSION, "environment": env,
                                           "passed": ok, "checks": RESULTS}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
