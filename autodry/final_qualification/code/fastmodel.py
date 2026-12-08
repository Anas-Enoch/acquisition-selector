"""My double-sigmoid model, compiled. Same function as model_py.py (checked in b00), with the argmax found by bisection on the
derivative inside sicegar's interval [M1 - 2L, M1 + 3L]."""
import numpy as np, numba as nb
from scipy.optimize import least_squares
@nb.njit(cache=True, fastmath=False)
def _sig(z):
    if z >= 0: return 1.0 / (1.0 + np.exp(-z))
    e = np.exp(z); return e / (1.0 + e)
@nb.njit(cache=True)
def _f0(x, B1, M1, B2, L): return _sig(B1 * (x - M1)) * _sig(-B2 * (x - (M1 + L)))
@nb.njit(cache=True)
def model(t, v):
    A2, Ka, B1, M1, B2, L = v[0], v[1], v[2], v[3], v[4], v[5]
    lo = M1 - 2 * L; hi = M1 + 3 * L
    glo = B1 * (1.0 - _sig(B1 * (lo - M1))) - B2 * _sig(B2 * (lo - (M1 + L))); ghi = B1 * (1.0 - _sig(B1 * (hi - M1))) - B2 * _sig(B2 * (hi - (M1 + L)))
    if glo <= 0: arg = lo
    elif ghi >= 0: arg = hi
    else:
        a = lo; b = hi
        for _ in range(80):
            m = 0.5 * (a + b); gm = B1 * (1.0 - _sig(B1 * (m - M1))) - B2 * _sig(B2 * (m - (M1 + L)))
            if gm > 0: a = m
            else: b = m
        arg = 0.5 * (a + b)
    const = _f0(arg, B1, M1, B2, L); out = np.empty(t.shape[0])
    for i in range(t.shape[0]):
        gg = _f0(t[i], B1, M1, B2, L) * Ka / const
        if t[i] > arg: out[i] = gg * (1 - A2) + A2 * Ka
        elif t[i] == arg: out[i] = 0.5 * (gg * (1 - A2) + A2 * Ka) + 0.5 * gg
        else: out[i] = gg
    return out
@nb.njit(cache=True)
def resid(v, t, y): return y - model(t, v)
@nb.njit(cache=True)
def jac(v, t, y, lb, ub):
    n = t.shape[0]; J = np.empty((n, 6)); r0 = y - model(t, v)
    for j in range(6):
        h = 1e-7 * max(1.0, abs(v[j])); u = v.copy()
        if v[j] + h > ub[j]: h = -h
        u[j] = v[j] + h; J[:, j] = ((y - model(t, u)) - r0) / h
    return J
def fit(t, y, start, lb, ub, max_nfev=300):
    s = np.minimum(np.maximum(start, lb), ub)
    try:
        r = least_squares(resid, s, jac=lambda v, t, y: jac(v, t, y, lb, ub), bounds=(lb, ub), args=(t, y), x_scale=np.maximum(np.abs(s), 1e-2), xtol=1e-10, ftol=1e-12, gtol=1e-12, max_nfev=max_nfev)
        return r.x, float(2 * r.cost)
    except Exception:
        return s, float(np.sum(resid(s, t, y) ** 2))
LB = np.array([0, .3, .01, -.52, .01, .04]); UB180 = np.array([1, 1.5, 180, 1.15, 180, .63]); UB5000 = np.array([1, 1.5, 180, 1.15, 5000, .63])
FIXED = [np.array([0.0, 1.0, 1.0, 0.33, 1.0, 0.29]), np.array([0.05, 1.0, 8.0, 0.2, 40.0, 0.45])]
def rstart(rng, ub):
    u = LB + (ub - LB) * rng.random(6); u[2] = np.exp(rng.uniform(np.log(0.5), np.log(ub[2]))); u[4] = np.exp(rng.uniform(np.log(0.5), np.log(ub[4]))); return u
