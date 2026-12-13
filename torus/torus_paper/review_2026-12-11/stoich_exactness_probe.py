#!/usr/bin/env python3
"""EXPLORATORY check (11 Dec 2026) for CA-1 section 2: does summing stoichiometric coefficients in floating point (engine
v4.4, load()) give the same net stoichiometry, the same set of changed species and the same blocked reactions as summing
the SBML decimals exactly? Per analysed model, net coefficients from the XML text (exact decimals, summed as fractions)
against the engine's float sums and against two float-to-rational conversions."""
import importlib.util, json, math, os, sys
from fractions import Fraction
import sympy as sp, flint
PROBE = "/home/claude/torus_review_check/probe"
sys.path.insert(0, PROBE)
import steady_probe as P
spec = importlib.util.spec_from_file_location("osc", os.path.join(PROBE, "ode_scaling_v031_copy.py")); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
import xml.etree.ElementTree as ET

def raw_refs(path):
    """Per reaction: list of (species, sign, coefficient text, has id, has stoichiometryMath)."""
    loc = lambda t: t.rsplit("}", 1)[-1]
    model = next(e for e in ET.parse(path).getroot() if loc(e.tag) == "model")
    out = {}
    for ch in model:
        if loc(ch.tag) == "listOfReactions":
            for r in ch:
                refs = []
                for lst in r:
                    sign = {"listOfReactants": -1, "listOfProducts": 1}.get(loc(lst.tag))
                    if sign is None: continue
                    for s in lst:
                        refs.append((s.attrib["species"], sign, s.attrib.get("stoichiometry"), s.attrib.get("id")))
                out[r.attrib["id"]] = refs
    return out

def blocked_exact(rows, nr):
    M = flint.fmpq_mat(len(rows), nr, [flint.fmpq(x.numerator, x.denominator) for row in rows for x in row])
    R, rk = M.rref()
    piv = [next(j for j in range(nr) if R[i, j] != 0) for i in range(rk)]
    inc = set()
    for j in range(nr):
        if j in piv: continue
        inc.add(j); inc.update(p for i, p in enumerate(piv) if R[i, j] != 0)
    return sorted(set(range(nr)) - inc)

epath, cache, results, outp = sys.argv[1:5]
E = P.engine(epath)
files = [json.loads(l)['file'] for l in open(results) if json.loads(l).get('status') == "ok"]
tot = dict(models=0, pairs=0, both_sides=0, noninteger=0, missing_attr=0, zero_mismatch=0, lastbit=0, limden=0, nsimp=0, blocked_diff=0, changed_set_diff=0)
rows_out = []
for f in files:
    path = os.path.join(cache, f)
    md = E.load(path); E.fix_exponents(md)
    refs = raw_refs(path); rx = md['rxns']; nr = len(rx)
    rec = dict(file=f, both_sides=0, noninteger=0, missing_attr=0, zero_mismatch=[], lastbit=0, limden=0, nsimp=0)
    exact = []
    for r in rx:
        ex = {}
        seen = {}
        for sid, sign, txt, rid in refs[r['id']]:
            if txt is None: rec['missing_attr'] += 1
            q = Fraction(txt.strip()) if txt is not None else Fraction(1)
            if q.denominator != 1: rec['noninteger'] += 1
            seen[sid] = seen.get(sid, 0) + 1
            ex[sid] = ex.get(sid, Fraction(0)) + sign * q
        rec['both_sides'] += sum(1 for v in seen.values() if v > 1)
        exact.append(ex)
        for sid in set(ex) | set(r['stoich']):
            e = ex.get(sid, Fraction(0)); fl = r['stoich'].get(sid, 0.0)
            tot['pairs'] += 1
            if (e == 0) != (fl == 0): rec['zero_mismatch'].append([r['id'], sid, str(e), fl])
            if float(e) != fl: rec['lastbit'] += 1
            if Fraction(fl).limit_denominator(10 ** 6) != e: rec['limden'] += 1
            ns = sp.nsimplify(fl, rational=True)
            if Fraction(int(ns.p), int(ns.q)) != e: rec['nsimp'] += 1
    # changed species and blocked reactions from the exact coefficients
    d0 = [sid for sid in md['dyn']]
    ch_float = [sid for sid in d0 if any(abs(r['stoich'].get(sid, 0)) > 0 for r in rx)]
    ch_exact = [sid for sid in d0 if any(ex.get(sid, 0) != 0 for ex in exact)]
    rec['changed_set_same'] = ch_float == ch_exact
    Nex = [[ex.get(sid, Fraction(0)) for ex in exact] for sid in ch_exact]
    b_exact = [rx[k]['id'] for k in blocked_exact(Nex, nr)] if Nex else [r['id'] for r in rx]
    b_float = [rx[k]['id'] for k in P.structure(md)['blocked']]
    rec['blocked_same'] = b_exact == b_float
    rec['n_blocked_exact'] = len(b_exact)
    rows_out.append(rec)
    tot['models'] += 1
    for k in ("both_sides", "noninteger", "missing_attr", "lastbit", "limden", "nsimp"): tot[k] += rec[k]
    tot['zero_mismatch'] += len(rec['zero_mismatch']); tot['blocked_diff'] += not rec['blocked_same']; tot['changed_set_diff'] += not rec['changed_set_same']
json.dump(rows_out, open(outp, "w"))
print(json.dumps(tot))
print("models with a species on both sides of some reaction:", sum(1 for r in rows_out if r['both_sides']),
      "| with a non-integer coefficient:", sum(1 for r in rows_out if r['noninteger']),
      "| with both:", sum(1 for r in rows_out if r['both_sides'] and r['noninteger']))
for r in rows_out:
    if r['zero_mismatch'] or r['lastbit'] or r['limden'] or r['nsimp'] or not r['blocked_same'] or not r['changed_set_same']:
        print("  ", r['file'], {k: r[k] for k in ("zero_mismatch", "lastbit", "limden", "nsimp", "blocked_same", "changed_set_same")})
print("models with blocked reactions (exact):", sum(1 for r in rows_out if r['n_blocked_exact']))
