"""E-C  First-order shrinkage-sensitivity index for the frozen G1 score (algebra check on random matrices).
score_j(alpha) = (1-alpha)||c_j(lam)||^2 / (v_j(lam) + alpha/(1-alpha)),  lam = (alpha+eps)/(1-alpha)
D_j := d log score_j / d alpha at 0 (common -1 dropped) = 2<c_j, g_j>/||c_j||^2 - (1 + q_j)/v_j,
g_j = S_TO S_OO^-2 S_Oj,  q_j = S_jO S_OO^-2 S_Oj.   usage: python3 -I enhance_e3.py"""
import numpy as np
rng = np.random.default_rng(20261111); EPS = 1e-6
def frozen_scores(S, O, P, Tt, a):
    d = S.shape[0]; Ss = (1 - a) * S + a * (np.trace(S) / d) * np.eye(d)
    K = np.linalg.inv(Ss[np.ix_(O, O)] + EPS * np.eye(len(O)))
    C = Ss[np.ix_(Tt, P)] - Ss[np.ix_(Tt, O)] @ K @ Ss[np.ix_(O, P)]
    v = np.diag(Ss[np.ix_(P, P)] - Ss[np.ix_(P, O)] @ K @ Ss[np.ix_(O, P)])
    return (C ** 2).sum(0) / np.maximum(v, 1e-12)
def index(S, O, P, Tt):
    K = np.linalg.inv(S[np.ix_(O, O)]); K2 = K @ K
    c = S[np.ix_(Tt, P)] - S[np.ix_(Tt, O)] @ K @ S[np.ix_(O, P)]; g = S[np.ix_(Tt, O)] @ K2 @ S[np.ix_(O, P)]
    v = np.diag(S[np.ix_(P, P)] - S[np.ix_(P, O)] @ K @ S[np.ix_(O, P)]); q = np.diag(S[np.ix_(P, O)] @ K2 @ S[np.ix_(O, P)])
    return 2 * (c * g).sum(0) / (c ** 2).sum(0) - (1 + q) / v, v
err = []; hit = tot = flips = 0; corr_v = []
for rep in range(2000):
    d = 29; A = rng.standard_normal((d, 6)) * rng.uniform(0.5, 1.5, 6); S = A @ A.T + np.diag(rng.uniform(0.05, 1.0, d))
    s = np.sqrt(np.diag(S)); S = S / np.outer(s, s); perm = rng.permutation(d); O, P, Tt = perm[:10], perm[10:19], perm[19:]
    D, v = index(S, O, P, Tt); s0 = frozen_scores(S, O, P, Tt, 0.0)
    h = 1e-5; fd = (np.log(frozen_scores(S, O, P, Tt, h)) - np.log(frozen_scores(S, O, P, Tt, 0.0))) / h + 1
    err.append(np.max(np.abs(fd - D) / np.maximum(1, np.abs(D))))
    a = 0.05; sa = frozen_scores(S, O, P, Tt, a); order = np.argsort(-s0); j, k = order[0], order[1]
    gap = np.log(s0[j] / s0[k]); pred = gap < a * (D[k] - D[j]); actual = sa[k] > sa[j]
    if gap < 0.10: tot += 1; hit += (pred == actual); flips += actual
    corr_v.append(np.corrcoef(D, -1 / v)[0, 1])
print(f"derivative formula vs finite difference: max relative error {max(err):.2e} over 2000 random 29-analyte correlation matrices")
print(f"near-tie top pairs (log-gap < 0.10): {tot}; actual reorderings at alpha = 0.05: {flips}; first-order rule agrees with the exact rule in {hit}/{tot} = {hit/tot:.3f}")
print(f"median correlation between D_j and -1/v_j across candidates: {np.median(corr_v):.2f}")
