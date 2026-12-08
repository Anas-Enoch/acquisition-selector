"""Model and likelihood, copied verbatim from a03_python_fits.py."""
import numpy as np
from scipy.optimize import minimize_scalar
PN = ["finalAsymptoteIntensityRatio", "maximum", "slope1Param", "midPoint1Param", "slope2Param", "midPointDistanceParam"]
LB = np.array([0, .3, .01, -.52, .01, .04]); UB = np.array([1, 1.5, 180, 1.15, 180, .63])
def sig(z):                                   # 1/(1+exp(-z)), overflow-safe
    return np.where(z >= 0, 1 / (1 + np.exp(-np.abs(z))), np.exp(-np.abs(z)) / (1 + np.exp(-np.abs(z))))
def f0(x, B1, M1, B2, L): return sig(B1 * (x - M1)) * sig(-B2 * (x - (M1 + L)))
def logf0(x, B1, M1, B2, L): return -np.logaddexp(0, -B1 * (x - M1)) - np.logaddexp(0, B2 * (x - (M1 + L)))
def model(x, v):
    A2, Ka, B1, M1, B2, L = v
    r = minimize_scalar(lambda t: -logf0(t, B1, M1, B2, L), bounds=(M1 - 2 * L, M1 + 3 * L), method="bounded", options={"xatol": 1e-10})
    arg = r.x; const = f0(arg, B1, M1, B2, L)
    H = np.where(x > arg, 1.0, np.where(x == arg, 0.5, 0.0))
    g = f0(x, B1, M1, B2, L) * Ka / const
    return H * (g * (1 - A2) + A2 * Ka) + (1 - H) * g
def ll(v, t, y):
    r = y - model(t, v); n = len(r); return -(n / 2) * (np.log(2 * np.pi) + 1 + np.log(np.sum(r ** 2) / n))
