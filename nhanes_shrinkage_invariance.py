"""Post hoc, saved 2011-12 aggregate only (public dev_fit.json covariance; no participant rows, no 2013-14 data).
Question: the floor was active when the five NHANES choices were made. Do the choices change if the joint
shrinkage is removed?   usage: python3 -I nhanes_shrinkage_invariance.py REPO_ROOT"""
import json, sys, os, numpy as np
R = sys.argv[1]; fit = json.load(open(os.path.join(R, "nhanes_fa_stab_out/dev_fit.json"))); blocks = json.load(open(os.path.join(R, "nhanes_fa_blocks_v0.4.json")))["blocks"]
names = fit["allvars"]; cov = np.array(fit["cov_ddof1"]); n = fit["n_eligible"]; ix = {v: i for i, v in enumerate(names)}
def scores(O, T, P, a, eps=1e-6):
    idx = [ix[v] for v in O + T + P]; S = cov[np.ix_(idx, idx)]; sd = np.sqrt(np.diag(S)); S = S / np.outer(sd, sd); d = len(idx)
    S = (1 - a) * S + a * (np.trace(S) / d) * np.eye(d); o, t = len(O), len(T)
    Soo = S[:o, :o] + eps * np.eye(o); sol = np.linalg.solve(Soo, S[:o, o + t:])
    C = S[o:o + t, o + t:] - S[o:o + t, :o] @ sol; v = np.diag(S[o + t:, o + t:] - S[o + t:, :o] @ sol)
    return (C * C).sum(0) / np.maximum(v, 1e-12)
d = len(blocks[0]["O"]) + len(blocks[0]["T"]) + len(blocks[0]["P"]); a_frozen = min(1.0, max(0.05, d / (d + n))); a_nofloor = d / (d + n)
print(f"d = {d}, n = {n}: d/(d+n) = {a_nofloor:.4f}, frozen alpha = {a_frozen:.4f} (floor active: {a_frozen > a_nofloor})")
worst = 0.0
for k, b in enumerate(blocks):
    s = {lab: scores(b["O"], b["T"], b["P"], a) for lab, a in (("frozen", a_frozen), ("no floor", a_nofloor), ("alpha 0", 0.0))}
    saved = np.array(fit["full_fit_scores"][k]); worst = max(worst, float(np.max(np.abs(s["frozen"] - saved) / saved)))
    row = []
    for lab, v in s.items():
        o = np.argsort(-v); row.append(f"{lab}: {b['P'][o[0]]} (top-two gap {100*(v[o[0]]-v[o[1]])/v[o[0]]:.1f}%, runner-up {b['P'][o[1]]})")
    same_order = all(list(np.argsort(-s["frozen"])) == list(np.argsort(-v)) for v in s.values())
    print(f"block {k+1}: " + " | ".join(row) + f" | full ranking identical across the three: {same_order}")
print(f"my frozen scores vs the saved full-fit scores: max relative difference {worst:.2e}")
