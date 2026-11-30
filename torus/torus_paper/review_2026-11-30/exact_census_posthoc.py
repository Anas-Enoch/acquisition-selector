#!/usr/bin/env python3
"""Post-hoc diagnostics for the exact census v0.1 (written after the full run; not part of the frozen protocol).
(a) For models whose two constraint systems differ entry by entry: are the row spaces of A equal, and does each flux
    row differ only by an element of that row space? (b) Where is the literal kept unchanged and the Float left in
    the declared reading? (c) What are the exponent parameters whose value could not be read from the XML?"""
import json, os, sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_census as X
import flint, sympy as sp
import libsbml

repo = os.path.abspath(sys.argv[1])
res = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]
E = X.load_engine(repo)


def both(fname):
    path = os.path.join(repo, X.CACHE, fname)
    md_e = E.load(path); E.fix_exponents(md_e)
    new, st = X.rewrite_literals(open(path, "rb").read())
    tmp = os.path.join(os.path.expanduser("~"), "tmp_exact", "posthoc_" + fname)
    open(tmp, "wb").write(new)
    md_d = E.load(tmp); os.remove(tmp)
    vals, ia = X.xml_parameter_values(path)
    for key, s in vals.items():
        if key in ia or key not in md_d['values']:
            continue
        try:
            q = Fraction(s.strip())
        except ValueError:
            continue
        md_d['values'][key] = sp.Rational(q.numerator, q.denominator)
    E.fix_exponents(md_d)
    return md_e, md_d, new


def rank(rows, N):
    rows = [r for r in rows if r]
    if not rows:
        return 0
    M = flint.fmpz_mat([[0] * N for _ in rows])
    for i, r in enumerate(rows):
        for k, v in r:
            M[i, k] = v
    return M.rank()


print("(a) row-space check")
for r in res:
    if all(r[m]['system_equal'] for m in X.MODES):
        continue
    md_e, md_d, _ = both(r['file'])
    out = []
    for mode in X.MODES:
        se, sd = X.exact_system(E, md_e, mode), X.exact_system(E, md_d, mode)
        assert se['names'] == sd['names'] and se['prow'] == sd['prow']
        N = se['N']
        Ae = [X.int_row(d) for d in se['A'] if d]; Ad = [X.int_row(d) for d in sd['A'] if d]
        re_, rd, ru = rank(Ae, N), rank(Ad, N), rank(Ae + Ad, N)
        diffs = []
        for a, b in zip(se['Lf'], sd['Lf']):
            d = {k: a.get(k, 0) - b.get(k, 0) for k in set(a) | set(b)}
            d = {k: v for k, v in d.items() if not v == 0}
            if d:
                diffs.append(X.int_row(d))
        fl = rank(Ae + diffs, N) == re_
        lc = all(a == b for a, b in zip(se['Lc'], sd['Lc']))
        out.append(f"{mode}: rank A {re_}/{rd}, stacked {ru}, flux rows differing {len(diffs)}, "
                   f"differences in row space of A: {fl}, concentration rows equal: {lc}")
    print(" ", r['file'], "|", " | ".join(out), flush=True)

print("(b) literals kept and Floats left in the declared reading")
for r in res:
    d = r['declared']
    if d['literals']['kept_overflow'] or d['literals']['kept_unparsed'] or d['n_float_atoms']:
        md_e, md_d, new = both(r['file'])
        kept = [m.group(0).decode() for m in X.CN.finditer(new) if b'rational' not in m.group(0) and b'integer' not in m.group(0)]
        print(" ", r['file'], d['literals'], "kept literal(s):", kept[:3])
        for rx in md_d['rxns']:
            fl = rx['expr'].atoms(sp.Float)
            if fl:
                pw = [p for p in rx['expr'].atoms(sp.Pow) if p.exp.has(sp.Float)]
                fn = [f for f in rx['expr'].atoms(sp.Function) if any(a.has(sp.Float) for a in f.args)]
                print("    reaction", rx['id'], "Floats", sorted(map(str, fl)), "in exponents:", len(pw),
                      "in function arguments:", len(fn))

print("(c) exponent parameters not read from the XML")
for r in res:
    ks = r['declared']['exponent_values_not_exact']
    if not ks:
        continue
    path = os.path.join(repo, X.CACHE, r['file'])
    doc = libsbml.readSBMLFromFile(path); m = doc.getModel()
    md_e = E.load(path)
    for k in ks:
        p = m.getParameter(k)
        ia = m.getInitialAssignment(k)
        f = libsbml.formulaToL3String(ia.getMath()) if ia is not None else None
        v = md_e['values'].get(k)
        print(f"  {r['file']} {k}: value attribute set {p.isSetValue() if p else None}, "
              f"initial assignment {f!r}, engine value {v!r}, engine exponent {sp.nsimplify(v, rational=True)}")
