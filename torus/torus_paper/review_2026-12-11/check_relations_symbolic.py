"""Symbolic check (SymPy, exact) of the rate-law relations in the five models where they force further fluxes to zero,
and of the newly blocked sets by an independent integer kernel computation."""
import os, sys, math
import sympy as sp, flint
sys.path.insert(0, "/home/claude/torus_review_check/probe"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steady_probe as P, kinetic_linear_probe as K
epath, cache = sys.argv[1], sys.argv[2]
E = P.engine(epath)
for bid in (802, 863, 882, 914, 924):
    path = os.path.join(cache, f"BIOMD{bid:010d}.xml")
    md = E.load(path); E.fix_exponents(md); st = P.structure(md); rx = md['rxns']; nr = len(rx)
    info, rel, exprs, free = K.find_relations(E, md, [20261211, nr])
    sym_ok = [sp.simplify(sum(sp.Rational(c.numerator, c.denominator) * exprs[k] for k, c in a.items())) == 0 for a in rel]
    b2 = K.blocked_with(st, rel, nr)
    # independent: integer kernel of [N; relations], zero coordinates
    rows = [list(r) for r in st['N']] + [[a.get(k, 0) for k in range(nr)] for a in rel]
    den = [math.lcm(*[getattr(x, 'denominator', 1) for x in row]) for row in rows]
    Z = flint.fmpz_mat(len(rows), nr, [int(x * d) for row, d in zip(rows, den) for x in row])
    X, nul = Z.nullspace()
    b3 = sorted(r for r in range(nr) if all(int(X[r, j]) == 0 for j in range(nul)))
    print(f"BIOMD {bid}: relations {len(rel)}, all identically zero symbolically: {all(sym_ok)}; zero-flux set agrees with independent kernel: {b3 == b2}; "
          f"newly zero: {[rx[k]['id'] for k in sorted(set(b2) - set(st['blocked']))]}")
    for a in rel[:3]:
        print("     ", " + ".join(f"({c})*v[{rx[k]['id']}]" for k, c in a.items())[:150])
