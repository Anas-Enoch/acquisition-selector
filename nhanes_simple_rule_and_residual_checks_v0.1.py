#!/usr/bin/env python3
"""Checks made on 10 December 2026 in response to an adversarial review of manuscript v1.16
("From prediction gain to measurement choice in budget-one metabolite reconstruction").

Reads three saved aggregate files. No participant data, no model fit, no random numbers. Post hoc and descriptive.
  nhanes_fa_stab_out/dev_fit.json          saved 2011-12 development covariance (29 analytes, n = 1,725) and G1 picks
  nhanes_fa_blocks_v0.4.json               the five frozen blocks (observed O, targets T, candidates P)
  NHANES_FA_ADJACENT_CYCLE_H_RESULT.json   saved 2013-14 candidate gains and fixed-choice-versus-alternative contrasts

Check 1. Residual dependence among candidates. For each block, the correlation matrix of the nine candidates after
  unregularised linear adjustment for the ten observed analytes, on the standardised scale. The G1-R simulation
  gives candidates independent residuals given the observed panel (g1r_run.py: Spp = a Sig a' + diag(s2)).

Check 2. Simple selection rules. Each rule picks one candidate per block from the 2011-12 covariance alone. Its pick
  is scored with the saved 2013-14 gain. The fixed choice had the largest saved gain in every block, so no rule can
  score above frozen G1 here. For the closest target-blind rule, the difference from G1 in a block is one saved
  contrast (or zero when the picks coincide); the equal-block mean uses the conservative standard-error bound
  SE(sum) <= sum of SEs, which holds exactly for the linearised estimator.

Check 3. How often each analyte serves as a target across the five blocks.

Usage: python3 -I -B nhanes_simple_rule_and_residual_checks_v0.1.py PACKAGE_DIR [OUT.json]
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t

PINNED = {"nhanes_fa_stab_out/dev_fit.json": "e9d894aa2e0b549ce4c02712cbbbcb2fd679ffddbac85ce9539420125dc46669",
          "nhanes_fa_blocks_v0.4.json": "e3e1d8ac636afd9690e4b5b00b884e21ccf79dad77993e4a75d8776ef3a14338",
          "NHANES_FA_ADJACENT_CYCLE_H_RESULT.json": "e850cfbf0b52e1fd0d2cb48295f73b09ad0696bd3733a2f1bc4cfe933b67d4b3"}
RULES = [("sum_sq_marginal_target_corr", "largest sum of squared marginal correlations with the targets"),
         ("max_abs_marginal_target_corr", "largest absolute marginal correlation with any target"),
         ("max_raw_marginal_variance", "largest marginal variance on the released concentration scale"),
         ("max_std_conditional_variance", "largest conditional variance given the observed panel, standardised scale (target-blind)"),
         ("max_residual_cross_cov_norm", "largest squared norm of residual covariance with the targets (G1 numerator)"),
         ("unregularised_gaussian", "G1 score with no shrinkage and no ridge"),
         ("frozen_G1", "frozen G1 (saved full-fit picks)")]


def main():
    root = Path(sys.argv[1])
    raw = {k: (root / k).read_bytes() for k in PINNED}
    hashes = {k: hashlib.sha256(v).hexdigest() for k, v in raw.items()}
    fit, blocks, H = (json.loads(raw[k]) for k in PINNED)
    blocks = blocks["blocks"]
    names = fit["allvars"]
    ix = {n: i for i, n in enumerate(names)}
    cov = np.array(fit["cov_ddof1"])
    sd = np.sqrt(np.diag(cov))
    S = cov / np.outer(sd, sd)
    tc = float(t.ppf(0.975, H["design"]["df"]))

    resid, picks, gains = [], {r: [] for r, _ in RULES}, {r: [] for r, _ in RULES}
    for b, (blk, e2, pb) in enumerate(zip(blocks, H["E2"]["blocks"], H["per_block_squared_gain"])):
        o, p, tt = ([ix[n] for n in blk[k]] for k in ("O", "P", "T"))
        assert [c["candidate"] for c in e2["candidate_gains"]] == blk["P"]
        g = np.array([c["gain"] for c in e2["candidate_gains"]])
        B = np.linalg.solve(S[np.ix_(o, o)], S[np.ix_(o, p)])
        R = S[np.ix_(p, p)] - S[np.ix_(p, o)] @ B          # candidate residual covariance given O
        C = S[np.ix_(tt, p)] - S[np.ix_(tt, o)] @ B        # residual covariance of targets with candidates
        v = np.diag(R)
        off = np.abs((R / np.sqrt(np.outer(v, v)))[np.triu_indices(len(p), 1)])
        resid.append({"block": b + 1, "pairs": int(off.size), "median_abs_residual_correlation": float(np.median(off)),
                      "max_abs_residual_correlation": float(off.max())})
        Stp = S[np.ix_(tt, p)]
        sel = {"sum_sq_marginal_target_corr": int(np.argmax((Stp ** 2).sum(0))),
               "max_abs_marginal_target_corr": int(np.argmax(np.abs(Stp).max(0))),
               "max_raw_marginal_variance": int(np.argmax(np.diag(cov)[p])),
               "max_std_conditional_variance": int(np.argmax(v)),
               "max_residual_cross_cov_norm": int(np.argmax((C ** 2).sum(0))),
               "unregularised_gaussian": int(np.argmax((C ** 2).sum(0) / v)),
               "frozen_G1": fit["full_fit_picks"][b]}
        assert blk["P"][sel["frozen_G1"]] == pb["choice"] and int(np.argmax(g)) == sel["frozen_G1"]
        for r, _ in RULES:
            picks[r].append(blk["P"][sel[r]])
            gains[r].append(float(g[sel[r]]))

    rules = [{"rule": r, "definition": d, "picks": picks[r], "equal_block_mean_gain": float(np.mean(gains[r])),
              "same_pick_as_G1_blocks": sum(a == c for a, c in zip(picks[r], picks["frozen_G1"]))} for r, d in RULES]
    random_gain = float(np.mean([np.mean([c["gain"] for c in e2["candidate_gains"]]) for e2 in H["E2"]["blocks"]]))

    diff, se, detail = [], [], []
    for b, e3 in enumerate(H["E3"]["blocks"]):
        alt, ch = picks["max_std_conditional_variance"][b], picks["frozen_G1"][b]
        if alt == ch:
            diff.append(0.0); se.append(0.0)
            detail.append({"block": b + 1, "G1": ch, "rule": alt, "difference": 0.0})
            continue
        w = next(x for x in e3["winner_vs_others"] if x["lower_rank"] == alt)
        diff.append(w["estimate"]); se.append(w["se"])
        detail.append({"block": b + 1, "G1": ch, "rule": alt, "difference": w["estimate"], "se": w["se"], "ci95": w["ci95"]})
    m, cs = float(np.mean(diff)), float(np.mean(se))
    g1_gain = float(np.mean(gains["frozen_G1"]))
    target_blind = {"blocks": detail, "equal_block_mean_difference": m, "conservative_se": cs,
                    "conservative_ci95": [m - tc * cs, m + tc * cs],
                    "share_of_G1_gain": float(np.mean(gains["max_std_conditional_variance"])) / g1_gain,
                    "note": "pointwise; unadjusted for the comparison of several rules; fitted predictions treated as fixed"}

    ct = Counter(n for blk in blocks for n in blk["T"])
    roles = {"target_positions": sum(ct.values()), "distinct_target_analytes": len(ct),
             "times_as_target_distribution": dict(sorted(Counter(ct.values()).items())),
             "most_frequent_target": max(ct, key=ct.get), "never_a_target": [n for n in names if n not in ct]}

    out = {"script": Path(__file__).name, "date": "2026-12-10", "input_sha256": hashes,
           "inputs_match_pinned": hashes == PINNED, "candidate_residual_dependence": resid,
           "g1r_simulation_candidate_residual_correlation": 0.0, "simple_rules": rules,
           "uniform_random_equal_block_mean_gain": random_gain, "G1_minus_target_blind_rule": target_blind,
           "target_roles": roles}
    print("inputs match pinned hashes:", out["inputs_match_pinned"])
    print("block  median|r|  max|r|   (candidates given the observed panel)")
    for r in resid:
        print(f"  {r['block']}     {r['median_abs_residual_correlation']:.3f}     {r['max_abs_residual_correlation']:.3f}")
    print(f"uniform random choice: {100 * random_gain:.2f}%")
    for r in rules:
        print(f"  {r['rule']:30s} {100 * r['equal_block_mean_gain']:6.2f}%  same pick as G1 in {r['same_pick_as_G1_blocks']}/5  {r['picks']}")
    lo, hi = target_blind["conservative_ci95"]
    print(f"G1 minus target-blind rule: {100 * m:.2f} pp, conservative 95% CI [{100 * lo:.2f}, {100 * hi:.2f}]; "
          f"rule reaches {100 * target_blind['share_of_G1_gain']:.1f}% of G1's gain")
    print(f"targets: {roles['target_positions']} positions, {roles['distinct_target_analytes']} distinct; "
          f"most frequent {roles['most_frequent_target']}; never a target {roles['never_a_target']}")
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
    return 0 if out["inputs_match_pinned"] else 1


if __name__ == "__main__":
    sys.exit(main())
