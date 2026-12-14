"""Steady-state part, refined: exact steady state; which turnover functionals one traced pool imposes (exploratory)."""
import numpy as np, sympy as sp
from scipy.optimize import root
from scipy.integrate import solve_ivp
exec(open('iso_check.py').read().split("rng = np.random")[0])   # reuse model definitions only
rng = np.random.default_rng(7); lam = np.exp(0.3); tt = np.linspace(0, 10, 41)
p0 = np.exp(rng.uniform(-1, 1, 7)); x0 = np.exp(rng.uniform(-1, 1, 4))
vf = sp.lambdify([X, P], v, 'numpy'); Nn = np.array(N.tolist(), float)
def xss(p):
    sol = solve_ivp(rhs_factory(p), (0, 4000), np.concatenate([x0, np.zeros(4)]), method='Radau', rtol=1e-12, atol=1e-14)
    r = root(lambda x: Nn @ np.array(vf(x, p), float), sol.y[:4, -1], tol=1e-15)
    return r.x
def label(p, x):
    sol = solve_ivp(rhs_factory(p), (0, 10), np.concatenate([x, np.zeros(4)]), t_eval=tt, method='Radau', rtol=1e-11, atol=1e-14)
    return sol.y[:4], sol.y[4:] / sol.y[:4]
U2 = U + [s[x] for x in X]; names = [str(u) for u in U2]
Gs = np.array([[float(t) for t in b] for b in gs]).T
TF = np.array([[b[names.index('s_'+str(x))] - b[names.index('w_'+str(x))] for x in X] for b in Gs.T]).T   # 4 x dim
xs = xss(p0); xa, ea = label(p0, xs)
print('base drift over labelling run:', f'{np.max(np.abs(xa/xs[:,None]-1)):.1e}')
def direction(zero_on):
    rows = TF[[X.index(z) for z in zero_on]] if zero_on else np.zeros((0, TF.shape[1]))
    ns = sp.Matrix(np.round(rows, 12)).applyfunc(sp.nsimplify).nullspace() if len(zero_on) else [sp.eye(TF.shape[1])[:, k] for k in range(TF.shape[1])]
    coef = sum((rng.normal() * np.array([float(t) for t in n]) for n in ns), np.zeros(TF.shape[1]))
    wf = Gs @ coef; return wf / np.abs(wf).max()
for zero_on in ([A, C, D], [A, B, C], [C, D], []):
    wf = direction(zero_on)
    wx = np.array([wf[names.index('w_'+str(x))] for x in X]); wp = np.array([wf[names.index('w_'+str(q))] for q in P])
    xT = xss(p0 * lam**wp)
    _, eb = label(p0 * lam**wp, xT)
    tf = {str(x): round(float(TF[X.index(x)] @ np.linalg.lstsq(Gs, wf, rcond=None)[0]), 3) for x in X}
    print(f'turnover functional zero on {[str(z) for z in zero_on]}: values {tf} | steady state maps to lam^w x*:',
          f'{np.max(np.abs(xT/(xs*lam**wx)-1)):.1e}', '| max |de| per pool:', {str(x): f'{np.max(np.abs(eb[i]-ea[i])):.1e}' for i, x in enumerate(X)})
