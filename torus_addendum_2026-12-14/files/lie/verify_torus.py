#!/usr/bin/env python3
"""Verification of Theorem A (greedy = brute force on real pathway motifs) and Proposition B (synergy example)."""
import itertools, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sympy as sp
from torus_selector import symmetry_algebra, functional, rank, greedy, residual

def param_dim(G, m, R):
    return G[m:m + R, :].rank() if G.cols else 0

def run(name, species, reactions, mode, cands_spec):
    G, m, R = symmetry_algebra(species, reactions, mode)
    idx = {s: i for i, s in enumerate(species)}
    cands = {lab: functional({idx[s]: c for s, c in mu.items()}, m, G) for lab, mu in cands_spec.items()}
    print(f"\n== {name} ({mode}): species {m}, reactions {R}, dim g = {G.cols}, parameter-acting dim = {param_dim(G, m, R)}")
    full = rank(list(cands.values()))
    for B in range(1, len(cands) + 1):
        gch, gr = greedy(cands, B)
        best = max(rank([cands[c] for c in S]) for S in itertools.combinations(cands, B))
        assert gr == best, (name, B, gr, best)
        if B <= full + 1:
            Gs = residual(G, [cands[c] for c in gch])
            print(f"  B={B}: greedy {gch} rank {gr} = brute-force {best}; residual dim {Gs.cols}, parameter-acting {param_dim(Gs, m, R)}")
    print(f"  minimum absolute measurements to break all scaling symmetries reachable: {full}")
    return G, m, R, cands

# 1. Michaelis-Menten enzyme mechanism  E + S <-> C -> E + P
mm = run("Michaelis-Menten", ["E", "S", "C", "P"],
         [({"E": 1, "S": 1}, {"C": 1}), ({"C": 1}, {"E": 1, "S": 1}), ({"C": 1}, {"E": 1, "P": 1})], "dynamic",
         {"[E]": {"E": 1}, "[S]": {"S": 1}, "[C]": {"C": 1}, "[P]": {"P": 1}, "[P]/[S]": {"P": 1, "S": -1}})

# 2. Linear pathway with inflow and bimolecular step:  0 -> A -> B ; A + B -> C -> D -> 0
lp = run("Branch pathway", ["A", "B", "C", "D"],
         [({}, {"A": 1}), ({"A": 1}, {"B": 1}), ({"A": 1, "B": 1}, {"C": 1}), ({"C": 1}, {"D": 1}), ({"D": 1}, {})], "dynamic",
         {f"[{s}]": {s: 1} for s in "ABCD"} | {"[D]/[C]": {"D": 1, "C": -1}})

# 3. Same pathway, steady-state data only
ss = run("Branch pathway", ["A", "B", "C", "D"],
         [({}, {"A": 1}), ({"A": 1}, {"B": 1}), ({"A": 1, "B": 1}, {"C": 1}), ({"C": 1}, {"D": 1}), ({"D": 1}, {})], "steady",
         {f"[{s}]": {s: 1} for s in "ABCD"})

# 4. Steady state + one measured flux (e.g. 13C tracer): flux of reaction D -> 0 is k_4 * [D]
G, m, R = symmetry_algebra(["A", "B", "C", "D"],
    [({}, {"A": 1}), ({"A": 1}, {"B": 1}), ({"A": 1, "B": 1}, {"C": 1}), ({"C": 1}, {"D": 1}), ({"D": 1}, {})], "steady")
conc = [functional({i: 1}, m, G) for i in range(4)]
fl = functional({3: 1}, m, G, flux=4)
print(f"\n== Steady state: all 4 concentrations absolute -> residual parameter-acting dim {param_dim(residual(G, conc), m, R)}; "
      f"+ one flux measurement -> {param_dim(residual(G, conc + [fl]), m, R)}")

# 5. Proposition B realised: calibration transfer.  Module 1: X1 -> X3 (first order, no inflow);
#    module 2: 0 -> X2 -> 0.  Candidates: absolute [X1], ratio [X2]/[X1], absolute [X3]
G5, m5, R5 = symmetry_algebra(["X1", "X2", "X3"], [({"X1": 1}, {"X3": 1}), ({}, {"X2": 1}), ({"X2": 1}, {})], "dynamic")
c5 = {"[X1]": functional({0: 1}, m5, G5), "[X2]/[X1]": functional({1: 1, 0: -1}, m5, G5), "[X3]": functional({2: 1}, m5, G5)}
base = param_dim(G5, m5, R5)
d = {k: param_dim(residual(G5, [v]), m5, R5) for k, v in c5.items()}
d12 = param_dim(residual(G5, [c5["[X1]"], c5["[X2]/[X1]"]]), m5, R5)
print(f"\n== Calibration transfer: dim g = {G5.cols}, parameter-acting {base}; single measurements leave {d}; "
      f"[X1] + [X2]/[X1] together leave {d12}")
assert d["[X1]"] == base and d["[X2]/[X1]"] == base and d12 < base, "synergy example failed"
print("   PROPOSITION B CONFIRMED: neither measurement alone breaks the parameter symmetry; together they do")

# Relative (untargeted) measurement: unknown scale absorbs the symmetry -> contributes no constraint
print("\nRelative intensity of any species adds rank 0 (its unknown scale c_i absorbs a_i): by construction, no functional.")

# Proposition B: search all candidate pairs in the examples for synergy on the parameter-only objective
def synergy(G, m, R, cands):
    hits = []
    base = param_dim(G, m, R)
    for c1, c2 in itertools.combinations(cands, 2):
        d1 = param_dim(residual(G, [cands[c1]]), m, R); d2 = param_dim(residual(G, [cands[c2]]), m, R)
        d12 = param_dim(residual(G, [cands[c1], cands[c2]]), m, R)
        if d1 == base and d2 == base and d12 < base:
            hits.append((c1, c2, base, d12))
    return hits
for lab, (G, m, R, c) in {"Michaelis-Menten": mm, "Branch dynamic": lp, "Branch steady": ss}.items():
    print(f"synergy pairs ({lab}):", synergy(G, m, R, c) or "none")
print("\nALL GREEDY = BRUTE FORCE CHECKS PASSED")
