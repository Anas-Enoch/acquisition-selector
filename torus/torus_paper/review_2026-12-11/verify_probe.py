#!/usr/bin/env python3
"""Independent checks of steady_probe.py (exploratory, 11 Dec 2026).
For every analysed model, with the kernel of N from FLINT's integer nullspace (a different routine from the rref used
in the probe):
  V1  blocked reactions = reactions whose coordinate is zero in every kernel basis vector;
  V2  for u constant on each matroid component (a different integer per component, and per blocked reaction),
      N * diag(2^u) * k = 0 for every kernel basis vector k: rescaling the components separately keeps v in ker N;
  V3  every matroid component lies inside one graph component (so T is contained in F).
"""
import json, math, os, sys
from fractions import Fraction
import multiprocessing as mp
import flint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steady_probe as P

def check(args):
    epath, path = args
    E = P.engine(epath)
    md = E.load(path); E.fix_exponents(md)
    st = P.structure(md); N = st['N']; nr = len(md['rxns'])
    den = [math.lcm(*[x.denominator for x in row]) for row in N]
    Z = flint.fmpz_mat(len(N), nr, [int(x * d) for row, d in zip(N, den) for x in row])
    X, nul = Z.nullspace()
    ker = [[int(X[i, j]) for i in range(nr)] for j in range(nul)]
    blocked2 = sorted(r for r in range(nr) if all(k[r] == 0 for k in ker))
    v1 = blocked2 == st['blocked'] and nul == nr - st['rank']
    u = [None] * nr
    for c, comp in enumerate(st['matroid']):
        for r in comp: u[r] = c
    v2 = True
    for k in ker:
        kv = [k[r] * (1 << u[r]) for r in range(nr)]
        for i in range(len(N)):
            if sum(int(Z[i, r]) * kv[r] for r in range(nr)) != 0: v2 = False
    gmap = {r: g for g, comp in enumerate(st['graph']) for r in comp}
    v3 = all(len({gmap[r] for r in comp}) == 1 for comp in st['matroid'])
    # a partition that is too fine would fail V2; test that V2 has teeth: split one non-trivial component, expect failure
    teeth = None
    big = [c for c in st['matroid'] if len(c) > 1]
    if big:
        u2 = list(u); u2[big[0][0]] = len(st['matroid']) + 1
        teeth = any(sum(int(Z[i, r]) * k[r] * (1 << u2[r]) for r in range(nr)) != 0 for k in ker for i in range(len(N)))
    return dict(file=os.path.basename(path), v1=v1, v2=v2, v3=v3, teeth=teeth, nullity=nul)

if __name__ == "__main__":
    epath, cache, results = sys.argv[1:4]
    files = [json.loads(l)['file'] for l in open(results) if json.loads(l).get('status') == "ok"]
    with mp.Pool(2, maxtasksperchild=20) as pool:
        out = list(pool.imap_unordered(check, [(epath, os.path.join(cache, f)) for f in files], chunksize=1))
    n = len(out)
    print(f"models {n}: V1 blocked sets agree {sum(r['v1'] for r in out)}; V2 separate rescaling keeps ker N {sum(r['v2'] for r in out)}; "
          f"V3 matroid components inside graph components {sum(r['v3'] for r in out)}")
    t = [r['teeth'] for r in out if r['teeth'] is not None]
    print(f"teeth: splitting one component breaks V2 in {sum(t)} of {len(t)} models that have a component of size > 1")
    json.dump(out, open("verify_probe.json", "w"))
