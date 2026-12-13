#!/usr/bin/env python3
"""EXPLORATORY check 2 for CA-1 section 2 (11 Dec 2026): exact against float net stoichiometry BEFORE any filtering.
(a) All 1058 files, from the XML text alone, no engine: per reaction and species, the coefficients summed as fractions
    and summed as floats in document order (reactants, then products), as engine v4.4 load() does. Every reaction and
    every species, boundary and constant ones included.
(b) Every file that engine v4.4 load() parses: the engine's own float sums (before fix_exponents) against the exact sums.
Also: species references targeted by an initial assignment or a rule, in all 1058 files."""
import json, os, sys, collections
from fractions import Fraction
import xml.etree.ElementTree as ET
sys.path.insert(0, "/home/claude/torus_review_check/probe")
import steady_probe as P
epath, cache, results, outp = sys.argv[1:5]
E = P.engine(epath)
loc = lambda t: t.rsplit("}", 1)[-1]
status = {json.loads(l)['file']: json.loads(l).get('status') for l in open(results)}
tot = collections.Counter(); bad = []; ia_hits = []; rows = []
for f in sorted(status):
    path = os.path.join(cache, f)
    try:
        root = ET.parse(path).getroot()
    except Exception as e:
        tot['xml_unreadable'] += 1; continue
    level = int(root.attrib.get("level", "2"))
    model = next((e for e in root if loc(e.tag) == "model"), None)
    if model is None: tot['no_model'] += 1; continue
    exact, flt, ref_ids, ia, rules, unparsed = {}, {}, set(), set(), set(), 0
    for ch in model:
        t = loc(ch.tag)
        if t == "listOfInitialAssignments": ia |= {a.attrib.get("symbol") for a in ch}
        elif t == "listOfRules": rules |= {a.attrib.get("variable") for a in ch if a.attrib.get("variable")}
        elif t == "listOfReactions":
            for r in ch:
                ex, fl = {}, {}
                for lst in r:
                    sign = {"listOfReactants": -1, "listOfProducts": 1}.get(loc(lst.tag))
                    if sign is None: continue
                    for s in lst:
                        if "id" in s.attrib: ref_ids.add(s.attrib["id"])
                        txt = s.attrib.get("stoichiometry")
                        if txt is None and level >= 3: unparsed += 1; continue      # unset in Level 3: engine reports it
                        try:
                            q = Fraction(txt.strip()) if txt is not None else Fraction(1)
                            x = float(txt) if txt is not None else 1.0
                        except Exception:
                            unparsed += 1; continue
                        sp_ = s.attrib["species"]
                        ex[sp_] = ex.get(sp_, Fraction(0)) + sign * q
                        fl[sp_] = fl.get(sp_, 0.0) + sign * x
                exact[r.attrib["id"]] = ex; flt[r.attrib["id"]] = fl
    tot['files'] += 1; tot['reactions'] += len(exact)
    rec = dict(file=f, status=status[f], exact_zero_float_nonzero=[], float_zero_exact_nonzero=[], value_differs=0, engine_differs=0,
               ia_on_reference=sorted(ref_ids & ia), rule_on_reference=sorted(ref_ids & rules), level3_unset=unparsed)
    for rid in exact:
        for sp_, e in exact[rid].items():
            x = flt[rid][sp_]; tot['pairs'] += 1
            if e == 0 and x != 0: rec['exact_zero_float_nonzero'].append([rid, sp_, x])
            if e != 0 and x == 0: rec['float_zero_exact_nonzero'].append([rid, sp_, str(e)])
            if float(e) != x: rec['value_differs'] += 1
    # (b) the engine's own sums, before fix_exponents
    try:
        if status[f] == "crash":          # the two files on which libSBML itself crashes (segmentation fault)
            tot['engine_skipped_libsbml_crash'] += 1; raise KeyError
        md = E.load(path); tot['engine_loaded'] += 1
        for r in md['rxns']:
            for sp_ in set(r['stoich']) | set(exact.get(r['id'], {})):
                tot['engine_pairs'] += 1
                e = exact.get(r['id'], {}).get(sp_, Fraction(0)); x = r['stoich'].get(sp_, 0.0)
                if (e == 0) != (x == 0) or float(e) != x: rec['engine_differs'] += 1
    except KeyError:
        pass
    except E.Unsupported as e:
        tot['engine_unsupported_before_reactions'] += 1
    except Exception as e:
        tot['engine_error'] += 1
    if rec['ia_on_reference'] or rec['rule_on_reference']: ia_hits.append((f, status[f], rec['ia_on_reference'][:3], rec['rule_on_reference'][:3]))
    if rec['exact_zero_float_nonzero'] or rec['float_zero_exact_nonzero'] or rec['value_differs'] or rec['engine_differs']: bad.append(rec)
    tot['level3_unset_refs'] += unparsed
    rows.append(rec)
json.dump(rows, open(outp, "w"))
print(json.dumps(dict(tot)))
print("files with any exact/float disagreement:", len(bad))
for r in bad[:10]: print("  ", r['file'], r['status'], {k: r[k] for k in ('exact_zero_float_nonzero', 'float_zero_exact_nonzero', 'value_differs', 'engine_differs')})
print("files where an initial assignment or a rule targets a species reference:", len(ia_hits))
for h in ia_hits[:20]: print("  ", h)
