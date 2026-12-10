#!/usr/bin/env python3
"""Checks made on 10 December 2026 in response to an external validity review of the manuscript
"From prediction gain to measurement choice in budget-one metabolite reconstruction" (v1.14; unchanged in v1.15).

Reads one saved aggregate file, NHANES_FA_ADJACENT_CYCLE_H_RESULT.json. No participant data, no model fit, no random
numbers. Post hoc and descriptive.

Check 1. Fixed choice versus the average candidate in NHANES 2013-14.
  The expected gain of a uniformly random choice among the nine candidates of a block is the mean of the nine saved
  candidate gains. The difference "fixed choice minus random choice" equals one ninth of the sum of the eight saved
  winner-versus-others contrasts, because every contrast in a block shares the block base loss as denominator.
  The saved standard errors come from a Taylor-linearised stratified PSU estimator, which is the square root of a
  positive semidefinite quadratic form in linearised values, and the linearised values of a sum of ratio contrasts
  are the sum of the individual ones. So SE(sum) <= sum of SEs holds exactly for this estimator. The script reports
  that upper bound as a conservative standard error (equality only if the eight contrasts are perfectly correlated)
  and a conservative 95% interval with the design's 15 degrees of freedom. Like the manuscript's own intervals, it
  treats fitted predictions as fixed and is pointwise.

Check 2. Fixed-pair power bound of S1 Appendix S1.3 (manuscript Section 2.3: about 7.42% at nu = 389).
  Verifies the algebra of the boundary population and recomputes the Neyman-Pearson power by deterministic quadrature
  in two ways.

Usage: python3 -I -B reviewer_validity_checks_v0.1.py NHANES_FA_ADJACENT_CYCLE_H_RESULT.json [OUT.json]
"""
import hashlib
import json
import math
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import chi2, norm, t

EXPECTED_INPUT_SHA256 = "e850cfbf0b52e1fd0d2cb48295f73b09ad0696bd3733a2f1bc4cfe933b67d4b3"  # S1 Table entry


def check_random_choice(d):
    tc = float(t.ppf(0.975, d["design"]["df"]))
    blocks, fixed, rand, con, cse = [], [], [], [], []
    for pb, e2, e3 in zip(d["per_block_squared_gain"], d["E2"]["blocks"], d["E3"]["blocks"]):
        gains = {c["candidate"]: c["gain"] for c in e2["candidate_gains"]}
        choice, others = pb["choice"], e3["winner_vs_others"]
        assert all(x["higher_rank"] == choice for x in others) and len(others) == len(gains) - 1
        k = len(gains)
        f, r = gains[choice], sum(gains.values()) / k
        c = sum(x["estimate"] for x in others) / k
        s = sum(x["se"] for x in others) / k
        assert abs(c - (f - r)) < 1e-9, "contrast identity failed"
        fixed.append(f); rand.append(r); con.append(c); cse.append(s)
        blocks.append({"block": pb["block"], "choice": choice, "candidates": k,
                       "fixed_gain": f, "random_choice_expected_gain": r, "ratio": f / r,
                       "fixed_minus_random": c, "conservative_se": s,
                       "conservative_ci95": [c - tc * s, c + tc * s],
                       "fixed_choice_has_largest_gain": max(gains, key=gains.get) == choice,
                       "candidates_with_positive_gain": sum(v > 0 for v in gains.values())})
    m = lambda v: sum(v) / len(v)
    return {"t_critical_df15": tc, "blocks": blocks,
            "equal_block_mean": {"fixed_gain": m(fixed), "random_choice_expected_gain": m(rand),
                                 "ratio": m(fixed) / m(rand), "fixed_minus_random": m(con),
                                 "conservative_se": m(cse),
                                 "conservative_ci95": [m(con) - tc * m(cse), m(con) + tc * m(cse)]},
            "pooled_E1_for_reference": d["E1"]["estimate"]}


def check_power_bound(gap=0.02, nu=389, level=0.05):
    dj = (2 - gap) / 2
    dg = (2 - gap) / (2 * (1 - gap))
    lo, hi = float(chi2.ppf(1e-14, nu)), float(chi2.ppf(1 - 1e-14, nu))

    def tail(c, sj, sg):  # P(sj*U - sg*V > c) for independent chi-squared(nu) U, V
        f = lambda v: chi2.sf((c + sg * v) / sj, nu) * chi2.pdf(v, nu)
        return quad(f, lo, hi, epsabs=1e-13, epsrel=1e-12, limit=400, points=[nu])[0]

    cutoff = brentq(lambda c: tail(c, dj, dg) - level, -50, 200, xtol=1e-12)
    grid = np.linspace(lo, hi, 2_000_001)
    trap = lambda c, sj, sg: float(np.trapezoid(chi2.sf((c + sg * grid) / sj, nu) * chi2.pdf(grid, nu), grid))
    mu0, sd0, sd1 = nu * (dj - dg), math.sqrt(2 * nu * (dj ** 2 + dg ** 2)), math.sqrt(4 * nu)
    return {"gap": gap, "nu": nu, "level": level, "boundary_variances": [dj, dg],
            "boundary_gains": [dj * 1.0, dg * (1 - gap)],
            "risk_sum_boundary_and_alternative": [dj + dg * (1 - gap), 2 - gap],
            # Log likelihood ratio (alternative over boundary) = a*U_raw/2 - b*V_raw/2 + constant.
            "likelihood_ratio_weights_a_b": [1 / dj - 1, 1 - 1 / dg],
            "weights_equal_so_ratio_is_monotone_in_U_minus_V": abs((1 / dj - 1) - (1 - 1 / dg)) < 1e-14,
            "cutoff": cutoff, "size_at_boundary_quad": tail(cutoff, dj, dg), "power_quad": tail(cutoff, 1.0, 1.0),
            "size_at_boundary_grid": trap(cutoff, dj, dg), "power_grid": trap(cutoff, 1.0, 1.0),
            "power_normal_approximation": float(norm.sf((mu0 + norm.ppf(1 - level) * sd0) / sd1)),
            "printed_in_S1_Appendix": 0.0741555}


def main():
    raw = open(sys.argv[1], "rb").read()
    digest = hashlib.sha256(raw).hexdigest()
    out = {"script": "reviewer_validity_checks_v0.1.py", "date": "2026-12-10",
           "input": sys.argv[1], "input_sha256": digest, "input_matches_S1_Table": digest == EXPECTED_INPUT_SHA256,
           "random_choice": check_random_choice(json.loads(raw)), "power_bound": check_power_bound()}
    rc, pb = out["random_choice"], out["power_bound"]
    print(f"input matches S1 Table hash: {out['input_matches_S1_Table']}")
    print("block choice   fixed  random ratio | fixed-random  cons.SE  cons.95% CI (pp)")
    for b in rc["blocks"]:
        lo, hi = b["conservative_ci95"]
        print(f"  {b['block']}   {b['choice']} {100*b['fixed_gain']:6.2f}% {100*b['random_choice_expected_gain']:5.2f}% "
              f"{b['ratio']:5.2f} | {100*b['fixed_minus_random']:6.2f}      {100*b['conservative_se']:5.2f}   "
              f"[{100*lo:.2f}, {100*hi:.2f}]")
    e = rc["equal_block_mean"]
    print(f"  equal-block mean {100*e['fixed_gain']:.2f}% {100*e['random_choice_expected_gain']:.2f}% {e['ratio']:.2f} | "
          f"{100*e['fixed_minus_random']:.2f}  {100*e['conservative_se']:.2f}  "
          f"[{100*e['conservative_ci95'][0]:.2f}, {100*e['conservative_ci95'][1]:.2f}]")
    print(f"power bound: boundary gains {pb['boundary_gains'][0]:.6f}, {pb['boundary_gains'][1]:.6f}; "
          f"LR monotone in U-V: {pb['weights_equal_so_ratio_is_monotone_in_U_minus_V']}; "
          f"power {pb['power_quad']:.7f} (quadrature), {pb['power_grid']:.7f} (grid); printed {pb['printed_in_S1_Appendix']}")
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as fh:
            json.dump(out, fh, indent=1)
    ok = (out["input_matches_S1_Table"] and abs(pb["power_quad"] - 0.0741555) < 5e-8
          and abs(pb["power_grid"] - 0.0741555) < 5e-8 and pb["weights_equal_so_ratio_is_monotone_in_U_minus_V"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
