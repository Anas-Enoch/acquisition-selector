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

Section labels follow manuscript version 1.19, which numbers its sections as version 1.18 did. Checks marked "legacy" cover figures that were printed in manuscript
versions 1.12 to 1.14 only (results recorded on an earlier study-record archive, removed in version 1.15); their saved
records are still in the package and are still checked.

Layout. study_files/ holds the study files at the relative paths the frozen scripts expect; this script runs them
with study_files/ as the working directory. checks/ holds the four scripts that check saved results and the saved
outputs of the two review checks. SHA256SUMS.txt and MANIFEST.csv at the repository root list every file by its path
from the root.

No step reads participant-level data, downloads anything or modifies this package. Replay copies only the files of
study_files/ that SHA256SUMS.txt and MANIFEST.csv list into a temporary directory, at their paths relative to
study_files/, and runs there. The exit status is 0 only if every check passes. This script is not part of the frozen
analyses; it calls them unchanged.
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

ROOT = Path(__file__).resolve().parent
PKG = ROOT / "study_files"        # the study files; the frozen scripts run with this as working directory
CHECKS = ROOT / "checks"          # scripts that check saved results, and the saved review-check outputs
STUDY_PREFIX = "study_files/"
VERSION = "1.3.0"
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
    """Files that make up the package, by path from the repository root: every path in SHA256SUMS.txt and
    MANIFEST.csv, plus those two files."""
    paths = {"SHA256SUMS.txt", "MANIFEST.csv"}
    for line in (ROOT / "SHA256SUMS.txt").read_text().splitlines():
        if line.strip():
            paths.add(line.split(None, 1)[1].lstrip("*").strip())
    with open(ROOT / "MANIFEST.csv", newline="") as fh:
        paths.update(row["path"] for row in csv.DictReader(fh))
    return sorted(paths)


def check_hashes() -> bool:
    bad, n = [], 0
    for line in (ROOT / "SHA256SUMS.txt").read_text().splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        name = name.lstrip("*").strip()
        n += 1
        p = ROOT / name
        if not p.is_file() or sha(p) != digest:
            bad.append(name)
    ok1 = record("A", "SHA256SUMS.txt", not bad, f"{n - len(bad)} of {n} files match" + (f"; differ or missing: {bad[:5]}" if bad else ""))
    mbad, m = [], 0
    with open(ROOT / "MANIFEST.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            m += 1
            p = ROOT / row["path"]
            if not p.is_file() or sha(p) != row["sha256"]:
                mbad.append(row["path"])
    ok2 = record("A", "MANIFEST.csv", not mbad, f"{m - len(mbad)} of {m} listed hashes match" + (f"; differ or missing: {mbad[:5]}" if mbad else ""))
    return ok1 and ok2


# Lines of paper_number_check_v0.1.py that concern the earlier archive. Manuscript v1.15 removed those results.
LEGACY_NUMBER_CHECKS = ("G1 minus RIG mean", "Gate 3A refit agreement")


def check_paper_numbers() -> bool:
    code, out = run([str(CHECKS / "paper_number_check_v0.1.py"), "."], PKG)
    last = [l for l in out.splitlines() if l.strip()][-1:] or [""]
    mism = sum(1 for l in out.splitlines() if l.startswith("MISMATCH"))
    legacy = sum(1 for l in out.splitlines() if any(tag in l for tag in LEGACY_NUMBER_CHECKS))
    return record("A", "paper_number_check_v0.1.py (Sections 3.1-4.5, Tables 1, 2, 4)",
                  code == 0 and mism == 0 and "0 mismatches" in last[0] and legacy == len(LEGACY_NUMBER_CHECKS),
                  f"{last[0].strip()}; {legacy} of them legacy (archive figures printed in manuscript v1.12-v1.14 only)")


def check_h_result() -> bool:
    code, out = run([str(CHECKS / "h_result_check.py"), "NHANES_FA_ADJACENT_CYCLE_H_RESULT.json",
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


def print_rows(rows: list[tuple[str, str, str]]) -> int:
    bad = 0
    for label, printed, got in rows:
        same = printed == got
        bad += not same
        print(f"      {'OK      ' if same else 'MISMATCH'} {label}: printed {printed} | found {got}")
    return bad


def check_development_agreement() -> bool:
    """Section 4.2 agreement counts, recomputed from the saved redacted development result.

    The second figure is the 2011-12 half of the statement that G1's pick did not vary across refits within either
    cycle (abstract, Sections 4.2 and 5). The 2013-14 half, 0 disagreements among 50 within-block refit pairs, is in
    paper_number_check_v0.1.py. The saved 2013-14 record holds disagreement counts only, so no check here can show
    which candidates the 2013-14 refits selected."""
    inf = json.loads((PKG / "NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json").read_text())["inference"]
    dev = inf["picks"]
    agree = [sum(p[a] == p["G1"] for p in dev) for a in ("NOVA-S", "NOVA-V", "NOVA-U")]
    fold_picks = [[p["G1"] for p in b["inference"]["picks"]] for b in inf["per_block"]]
    rows = [("4.2 development block-folds matching G1: NOVA-S, NOVA-V, NOVA-U", "25, 24, 24 of 25",
             f"{agree[0]}, {agree[1]}, {agree[2]} of {len(dev)}"),
            ("4.2 blocks in which G1's fold picks are identical in 2011-12; fold decisions; folds per block",
             "5 of 5; 25; 5",
             f"{sum(len(set(g)) == 1 for g in fold_picks)} of {len(fold_picks)}; {sum(len(g) for g in fold_picks)}; "
             + ", ".join(sorted({str(len(g)) for g in fold_picks})))]
    bad = print_rows(rows)
    return record("A", "Section 4.2 development agreement counts", bad == 0, f"{len(rows) - bad} of {len(rows)} agree")


def check_legacy_archive_numbers() -> bool:
    """Figures printed in manuscript versions 1.12 to 1.14 only.

    They come from an earlier archive of study records that is not in this package and that manuscript version 1.15
    stopped reporting. The Paper IV sensitivity is recomputed from saved JSON. For the REML and N2 figures the check
    confirms only that the values once printed are the ones in the saved records (transcription)."""
    rows: list[tuple[str, str, str]] = []
    p4 = json.loads((PKG / "p4e_scale_sensitivity.json").read_text())
    prim = p4["reproduced_primary"]
    total = prim["mean"] * prim["n_records"]
    dropped = p4["rules"]["B_plausibility_gt_10"]["excluded_nonzero_contrasts"]["ST002027_AN003297"]
    rows.append(("full contrast sum; one record's contribution; mean without it", "+3.59; +5.82; -0.012",
                 f"{total:+.2f}; {dropped:+.2f}; {(total - dropped) / (prim['n_records'] - 1):.3f}"))
    reml = (PKG / "PAPER3_REML_CORRECTION.md").read_text()
    n2 = (PKG / "N2_RESULT_RECORD.md").read_text()
    reml_ok = "**0.00867**" in reml and "**[0.00659, 0.01075]**" in reml
    n2_ok = "+0.112%" in n2 and "[+0.029%, +0.221%]" in n2 and "0.29%" in n2
    rows.append(("REML estimate and interval (transcribed from PAPER3_REML_CORRECTION.md)", "+0.00867 [0.00659, 0.01075]",
                 "+0.00867 [0.00659, 0.01075]" if reml_ok else "not found in record"))
    rows.append(("N2 NOVA-S contrast and threshold (transcribed from N2_RESULT_RECORD.md)", "+0.112% [0.029%, 0.221%]; 0.29%",
                 "+0.112% [0.029%, 0.221%]; 0.29%" if n2_ok else "not found in record"))
    bad = print_rows(rows)
    return record("A", "Legacy archive figures (manuscript v1.12-v1.14 only)", bad == 0,
                  f"{len(rows) - bad} of {len(rows)} agree with the saved records")


def pct(x: float, nd: int = 2) -> str:
    return f"{100 * x:.{nd}f}"


def check_review_response_numbers() -> bool:
    """Section 2.3, Section 4.5 and S1 Appendix figures added in manuscript versions 1.16 and 1.17.

    Runs the two check scripts written in response to external review. Each reads saved aggregate files only (the
    2013-14 result record, the 2011-12 development covariance and the block definitions), uses no random numbers and
    writes one JSON file, here to a temporary directory. The new output is compared with the saved one, and the
    figures printed in the manuscript are compared with the new output."""
    tmp = Path(tempfile.mkdtemp(prefix="reproduce_review_"))
    try:
        jobs = [("reviewer_validity_checks_v0.1.py", ["NHANES_FA_ADJACENT_CYCLE_H_RESULT.json"],
                 "REVIEWER_VALIDITY_CHECKS_v0.1.json"),
                ("nhanes_simple_rule_and_residual_checks_v0.1.py", ["."], "NHANES_SIMPLE_RULE_AND_RESIDUAL_CHECKS_v0.1.json")]
        ok, new = True, {}
        for script, args, saved in jobs:
            out = tmp / saved
            code, log = run([str(CHECKS / script), *args, str(out)], PKG)
            if code != 0 or not out.is_file():
                print(log[-600:])
                ok &= record("A", script, False, "did not run")
                continue
            # "input" holds the absolute path the script was given, which differs between machines.
            same, msg = compare_json(CHECKS / saved, out, extra_ignored=frozenset({"input"}))
            ok &= record("A", f"{script} -> {saved}", same, msg)
            new[saved] = json.loads(out.read_text())
        if len(new) < len(jobs):
            return False
        v, s = new["REVIEWER_VALIDITY_CHECKS_v0.1.json"], new["NHANES_SIMPLE_RULE_AND_RESIDUAL_CHECKS_v0.1.json"]
        rc, pb = v["random_choice"], v["power_bound"]
        eb, blocks = rc["equal_block_mean"], rc["blocks"]
        diffs = [b["fixed_minus_random"] for b in blocks]
        rules = {r["rule"]: r for r in s["simple_rules"]}
        tb = s["G1_minus_target_blind_rule"]
        differing = [b for b in tb["blocks"] if b["difference"] != 0.0]
        dep, roles = s["candidate_residual_dependence"], s["target_roles"]
        med = [d["median_abs_residual_correlation"] for d in dep]
        mx = [d["max_abs_residual_correlation"] for d in dep]
        rule_order = ["sum_sq_marginal_target_corr", "max_abs_marginal_target_corr", "max_raw_marginal_variance",
                      "max_std_conditional_variance", "max_residual_cross_cov_norm", "unregularised_gaussian", "frozen_G1"]
        rows = [
            ("2.3 / S1.3 power bound at gap 0.02, nu 389 (two quadrature routes)", "0.0741555; 7.42%",
             f"{pb['power_quad']:.7f}; {pct(pb['power_quad'])}%" if f"{pb['power_quad']:.7f}" == f"{pb['power_grid']:.7f}"
             else "the two routes disagree"),
            ("4.5 fixed choice vs average candidate: mean gains; difference [conservative 95% interval]",
             "18.37%; 7.04%; 11.33 [7.51, 15.15]",
             f"{pct(eb['fixed_gain'])}%; {pct(eb['random_choice_expected_gain'])}%; {pct(eb['fixed_minus_random'])} "
             f"[{pct(eb['conservative_ci95'][0])}, {pct(eb['conservative_ci95'][1])}]"),
            ("4.5 range of the five block differences; blocks whose interval lies above zero", "9.72 to 14.73; 5 of 5",
             f"{pct(min(diffs))} to {pct(max(diffs))}; {sum(b['conservative_ci95'][0] > 0 for b in blocks)} of {len(blocks)}"),
            ("4.5 candidate additions with positive 2013-14 gain; blocks where the fixed choice had the largest gain",
             "45 of 45; 5 of 5",
             f"{sum(b['candidates_with_positive_gain'] for b in blocks)} of {sum(b['candidates'] for b in blocks)}; "
             f"{sum(b['fixed_choice_has_largest_gain'] for b in blocks)} of {len(blocks)}"),
            ("S1.4 block differences (pp)", "14.73, 10.03, 10.11, 12.07, 9.72", ", ".join(pct(d) for d in diffs)),
            ("S1.4 conservative block standard errors; equal-block SE; t quantile", "1.69, 2.51, 1.55, 2.30, 0.93; 1.79; 2.131",
             ", ".join(pct(b["conservative_se"]) for b in blocks) + f"; {pct(eb['conservative_se'])}; {rc['t_critical_df15']:.3f}"),
            ("4.5 closest target-blind rule: mean gain; share of G1; blocks with the G1 pick", "14.51%; 79%; 3",
             f"{pct(rules['max_std_conditional_variance']['equal_block_mean_gain'])}%; {100 * tb['share_of_G1_gain']:.0f}%; "
             f"{rules['max_std_conditional_variance']['same_pick_as_G1_blocks']}"),
            ("4.5 G1 minus target-blind rule [conservative 95% interval]; blocks where they differ", "3.86 [2.70, 5.02]; 3, 5",
             f"{pct(tb['equal_block_mean_difference'])} [{pct(tb['conservative_ci95'][0])}, {pct(tb['conservative_ci95'][1])}]; "
             + ", ".join(str(b["block"]) for b in differing)),
            ("S1.4 rule table: equal-block mean gains (%)", "6.50, 7.90, 8.71, 14.51, 15.64, 18.37, 18.37; average 7.04",
             ", ".join(pct(rules[r]["equal_block_mean_gain"]) for r in rule_order)
             + f"; average {pct(s['uniform_random_equal_block_mean_gain'])}"),
            ("S1.4 rule table: blocks with the G1 pick", "0, 0, 0, 3, 3, 5, 5",
             ", ".join(str(rules[r]["same_pick_as_G1_blocks"]) for r in rule_order)),
            ("S1.4 differing-block contrasts (standard errors); equal-block conservative SE", "11.87 (1.94), 7.43 (0.79); 0.545",
             ", ".join(f"{pct(b['difference'])} ({pct(b['se'])})" for b in differing) + f"; {100 * tb['conservative_se']:.3f}"),
            ("S1.4 median absolute candidate residual correlation by block", "0.171, 0.142, 0.189, 0.115, 0.169",
             ", ".join(f"{m:.3f}" for m in med)),
            ("S1.4 largest absolute candidate residual correlation by block", "0.638, 0.575, 0.624, 0.613, 0.640",
             ", ".join(f"{m:.3f}" for m in mx)),
            ("5 ranges of those medians and maxima; value set in the G1-R populations", "0.115 to 0.189; 0.575 to 0.640; 0",
             f"{min(med):.3f} to {max(med):.3f}; {min(mx):.3f} to {max(mx):.3f}; "
             f"{s['g1r_simulation_candidate_residual_correlation']:g}"),
            ("4.2 target positions; analytes that are a target at least once; most frequent; never a target",
             "50; 28; LBXET1 x4; LBXDP3",
             f"{roles['target_positions']}; {roles['distinct_target_analytes']}; {roles['most_frequent_target']} "
             f"x{max(int(k) for k in roles['times_as_target_distribution'])}; {', '.join(roles['never_a_target'])}"),
        ]
        bad = print_rows(rows)
        ok &= record("A", "Sections 2.3, 4.2, 4.5, 5 and S1 Appendix figures from the review checks", bad == 0,
                     f"{len(rows) - bad} of {len(rows)} agree")
        return ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def verify() -> bool:
    print("Level A: saved outputs only")
    results = [check_hashes(), check_paper_numbers(), check_h_result(), check_stability_numbers(),
               check_development_agreement(), check_review_response_numbers(), check_legacy_archive_numbers()]
    return all(results)


# ----------------------------------------------------------------------------------------------------------------------
# Level B: reruns in a temporary copy
# ----------------------------------------------------------------------------------------------------------------------
IGNORED_KEYS = {"sec", "elapsed_s", "runtime", "software", "population_covariance_sha256"}
# Fields that measure floating-point residuals; they pass when both values are below 1e-6.
RESIDUAL = re.compile(r"(relative_error|relative_difference|max_score_difference|marginal_var_check)")


def compare_json(saved: Path, new: Path, extra_ignored: frozenset = frozenset()) -> tuple[bool, str]:
    if sha(saved) == sha(new):
        return True, "identical bytes"
    ignored = IGNORED_KEYS | extra_ignored
    a, b = json.loads(saved.read_text()), json.loads(new.read_text())
    problems: list[str] = []
    stats = {"floats_differing": 0, "max_rel": 0.0, "residual_fields": 0}

    def walk(x, y, path):
        if len(problems) > 5:
            return
        if isinstance(x, dict) and isinstance(y, dict):
            if set(x) - ignored != set(y) - ignored:
                problems.append(f"{path}: keys differ")
                return
            for k in x:
                if k not in ignored:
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
        return True, "every compared value identical; bytes differ only in recorded metadata (software versions, timings, paths)"
    return True, (f"equal apart from {stats['floats_differing']} floats within rounding "
                  f"(largest relative difference {stats['max_rel']:.1e}; {stats['residual_fields']} residual-diagnostic fields)")


def make_copy(base: Path, name: str) -> Path:
    """Copy the listed study files into base/name at their paths relative to study_files/, so that the frozen
    scripts find every input where they expect it."""
    dest = base / name
    for rel in package_files():
        if not rel.startswith(STUDY_PREFIX):
            continue
        src = ROOT / rel
        if src.is_file():
            target = dest / rel[len(STUDY_PREFIX):]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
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
    code, out = run([str(CHECKS / "paper_number_check_v0.1.py"), "."], w)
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
                          ("Post hoc and stability checks (Sections 4.3 and 4.5, S1 Appendix S1.5)", step_posthoc)):
            print(f" {title}")
            results.append(fn(base))
        if research is not None:
            print(" G1-R timing check (Section 3.2, pre-run Objective A tables)")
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
