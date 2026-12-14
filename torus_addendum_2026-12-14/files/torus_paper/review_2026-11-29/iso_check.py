"""Check of the isotope-labelling remark on a toy network (exploratory, not certified).
Network: in: 0 -> A (k0, tracer enrichment e_in = 1), r1: A -> B (Vm A/(K+A)), r2: A + C -> D (k2 A C; D gets half its
label from A, half from C), r3: B -> 0 (k3 B), r4: 0 -> C (k5, unlabelled), r5: D -> 0 (k4 D).
Label model: enrichment of an atom pool follows mass, no isotope effect."""
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp

A, B, C, D = sp.symbols('A B C D', positive=True)
k0, Vm, K, k2, k3, k4, k5 = sp.symbols('k0 Vm K k2 k3 k4 k5', positive=True)
X = [A, B, C, D]; P = [k0, Vm, K, k2, k3, k4, k5]
v = [k0, Vm*A/(K+A), k2*A*C, k3*B, k5, k4*D]
N = sp.Matrix([[1, -1, -1, 0, 0, 0],      # A
               [0, 1, 0, -1, 0, 0],       # B
               [0, 0, -1, 0, 1, 0],       # C
               [0, 0, 1, 0, 0, -1]])      # D
# weights: unknown symbols x, p; reaction weights c_r
w = {s: sp.Symbol('w_'+str(s)) for s in X + P}
c = [w[k0], w[Vm], w[k2]+w[A]+w[C], w[k3]+w[B], w[k5], w[k4]+w[D]]
cons = [w[K]-w[A]]                                    # sum K + A needs equal weights
dyn = cons + [w[X[i]] - c[r] for i in range(4) for r in range(6) if N[i, r] != 0]
s = {X[i]: sp.Symbol('s_'+str(X[i])) for i in range(4)}
ss = cons + [s[X[i]] - c[r] for i in range(4) for r in range(6) if N[i, r] != 0]

def basis(eqs, unknowns):
    M = sp.Matrix([[sp.diff(e, u) for u in unknowns] for e in eqs])
    return M.nullspace(), unknowns
U = [w[z] for z in X + P]
gd, _ = basis(dyn, U)
U2 = U + [s[x] for x in X]
gs, _ = basis(ss, U2)
print('dim g (dynamic) =', len(gd), ' dim g (steady state) =', len(gs))

def rhs_factory(p, src_enrich_in=1.0):
    vf = sp.lambdify([X, P], v, 'numpy')
    def f(t, y):
        x, L = y[:4], y[4:]
        e = L / x
        vv = np.array(vf(x, p), float)
        dx = np.array(N.tolist(), float) @ vv
        # labelled amounts: A gets k0*e_in, loses (v1+v2)*eA; B gets v1*eA, loses v3*eB; C gets 0 (unlabelled input),
        # loses v2*eC; D gets v2*(eA+eC)/2*2 atoms? use atom-pool convention: D carries the atoms of A and C, enrichment
        # of D's input = (eA+eC)/2, D's pool counted per atom-pair, so dL_D = v2*(eA+eC)/2 - v5*eD
        dL = np.array([vv[0]*src_enrich_in - (vv[1]+vv[2])*e[0],
                       vv[1]*e[0] - vv[3]*e[1],
                       0.0 - vv[2]*e[2],
                       vv[2]*(e[0]+e[2])/2 - vv[5]*e[3]])
        return np.concatenate([dx, dL])
    return f

rng = np.random.default_rng(20261129)
p0 = np.exp(rng.uniform(-1, 1, 7)); x0 = np.exp(rng.uniform(-1, 1, 4)); L0 = np.zeros(4)
tt = np.linspace(0, 10, 41)
def sim(p, x, L):
    sol = solve_ivp(rhs_factory(p), (0, 10), np.concatenate([x, L]), t_eval=tt, method='Radau', rtol=1e-11, atol=1e-14)
    assert sol.success
    return sol.y[:4], sol.y[4:] / sol.y[:4]

# 1. dynamic regime: random direction in g_dyn
wvec = sum((rng.normal()*b for b in gd), sp.zeros(len(U), 1))
wv = np.array([float(t) for t in wvec]); wv /= np.abs(wv).max(); lam = np.exp(0.3)
wx, wp = wv[:4], wv[4:]
x1, e1 = sim(p0, x0, L0)
x2, e2 = sim(p0 * lam**wp, x0 * lam**wx, L0)
print('dynamic: max |x_T/lam^w - x| / |x| =', np.max(np.abs(x2 / lam**wx[:, None] - x1) / np.abs(x1)))
print('dynamic: max |e_T - e|  (enrichment)   =', np.max(np.abs(e2 - e1)))
# negative control: a direction outside g_dyn changes the enrichment
G = np.array([[float(t) for t in b] for b in gd]).T
Pp = np.eye(len(U)) - G @ np.linalg.pinv(G); wc = Pp @ rng.normal(size=len(U)); wc /= np.abs(wc).max()
x3, e3 = sim(p0 * lam**wc[4:], x0 * lam**wc[:4], L0)
print('control (orthogonal to g): max |e_T - e| =', np.max(np.abs(e3 - e1)))

# 2. steady-state regime: start labelling at the metabolic steady state
def steady(p):
    sol = solve_ivp(rhs_factory(p), (0, 4000), np.concatenate([x0, L0]), method='Radau', rtol=1e-12, atol=1e-14)
    return sol.y[:4, -1]
xs = steady(p0)
Gs = np.array([[float(t) for t in b] for b in gs]).T
names = [str(u) for u in U2]
def turnover_functionals(wfull):
    return {str(x): wfull[names.index('s_'+str(x))] - wfull[names.index('w_'+str(x))] for x in X}
rows = []
for k in range(Gs.shape[1]):
    rows.append(turnover_functionals(Gs[:, k]))
print('steady-state basis: turnover functional s_i - w_xi per basis vector:')
for r in rows: print('   ', {k: round(v, 6) for k, v in r.items()})
# pick a steady-state direction with all turnover functionals zero and one with nonzero ones
TF = np.array([[r[str(x)] for x in X] for r in rows]).T          # 4 x dim
null = sp.Matrix(TF.round(12)).applyfunc(sp.nsimplify).nullspace()
for label, coef in [('turnover-preserving', null[0] if null else None), ('turnover-changing', None)]:
    if label == 'turnover-preserving':
        if coef is None: print('no turnover-preserving direction'); continue
        wfull = Gs @ np.array([float(t) for t in coef])
    else:
        wfull = Gs @ rng.normal(size=Gs.shape[1])
    wfull /= np.abs(wfull).max()
    wxs = np.array([wfull[names.index('w_'+str(x))] for x in X]); wps = np.array([wfull[names.index('w_'+str(q))] for q in P])
    xsT = steady(p0 * lam**wps) if False else None
    # steady state of transformed model equals lam^w x* (steady-state algebra); check, then label from there
    def ssim(p, x):
        sol = solve_ivp(rhs_factory(p), (0, 10), np.concatenate([x, np.zeros(4)]), t_eval=tt, method='Radau', rtol=1e-11, atol=1e-14)
        return sol.y[:4], sol.y[4:] / sol.y[:4]
    xa, ea = ssim(p0, xs); xb, eb = ssim(p0 * lam**wps, xs * lam**wxs)
    print(f'{label}: turnover functionals', {str(x): round(turnover_functionals(wfull)[str(x)], 4) for x in X},
          '| pool drift', f'{np.max(np.abs(xb/(xs*lam**wxs)[:,None]-1)):.1e}', '| max |e_T - e| =', f'{np.max(np.abs(eb-ea)):.2e}')
