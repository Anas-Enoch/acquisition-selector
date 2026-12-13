"""Exact SymPy test of candidate scaling directions on the toy models.
For each toy: (1) parametrise the steady-state set, (2) apply z -> lam^{w_z} z, (3) check that every right-hand side
still vanishes, (4) check which outputs (concentrations, reaction rates) change."""
import sympy as sp
lam = sp.Symbol("lam", positive=True)

def test(name, syms, rates, N, steady_subs, w, note):
    f = [sum(N[i][r] * rates[r] for r in range(len(rates))) for i in range(len(N))]
    f_ss = [sp.simplify(e.subs(steady_subs)) for e in f]
    assert all(e == 0 for e in f_ss), (name, f_ss)          # the parametrisation is a steady state
    T = {s: lam ** w.get(str(s), 0) * s for s in syms}
    on_ss = lambda e: sp.simplify(e.subs(T, simultaneous=True).subs(steady_subs))
    f_T = [on_ss(e) for e in f]
    conc = [s for s in syms if str(s).isupper()]
    conc_change = {str(s): sp.simplify(on_ss(s) / s.subs(steady_subs)) for s in conc}
    v_ss = [sp.simplify(v.subs(steady_subs)) for v in rates]
    v_T = [on_ss(v) for v in rates]
    print(f"{name}: direction {w}  ({note})")
    print("   right-hand sides at the transformed steady state:", f_T)
    print("   concentration factors:", conc_change)
    print("   rates at steady state:", v_ss, "-> after scaling:", v_T)

X, E, C, Y = sp.symbols("X E C Y", positive=True)
p, q, k1, k2, k3, k4 = sp.symbols("p q k1 k2 k3 k4", positive=True)
test("TOY_A", [X, p, q], [(p - X) / (1 + q * X)], [[1]], {X: p}, {"q": 1}, "reviewer's example")
test("TOY_B", [X, E, C, k1, k2, k3, k4], [k1, k2 * X, k3 * X * E - k4 * C], [[1, -1, -1], [0, 0, -1], [0, 0, 1]],
     {X: k1 / k2, C: k3 * (k1 / k2) * E / k4}, {"k3": 1, "k4": 1}, "dead-end binding, open system")
test("TOY_C", [X, E, C, k3, k4], [k3 * X * E - k4 * C], [[-1], [-1], [1]], {C: k3 * X * E / k4},
     {"k3": 1, "k4": 1}, "closed binding; direction is IN the detected algebra")
test("TOY_D", [X, Y, k1, k2, k3, k4], [k1, k2 * X * Y, k3, k4 * Y], [[1, -1, 0, 0], [1, -1, 1, -1]],
     {Y: k3 / k4, X: k1 * k4 / (k2 * k3)}, {"k3": 1, "k4": 1}, "two separately balanced cycles")
