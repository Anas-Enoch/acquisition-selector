#!/usr/bin/env python3
"""
ebi_source_audit.py — source audit of an EBI BioModels download against the mirror copies. Read-only.

For every model ID present in both caches:
  1. Provenance: retrieval URL recorded at download time (provenance.json) must be an EBI endpoint; the recorded
     SHA-256 must equal the SHA-256 of the file on disk (and, optionally, the sha256 in a torus_results.jsonl).
  2. Byte level: are the EBI and mirror files identical?
  3. Stripped level: after removing every <annotation> and <notes> element, are the documents identical?
  4. Semantic level (what the analysis consumes): species (compartment, initial value, boundary/constant flags,
     hasOnlySubstanceUnits), compartments (size, constant), global parameters (value, constant), rules, events,
     function definitions, and each reaction's reactants/products/stoichiometry, kinetic-law math and local
     parameter values, after the same libsbml conversions the engine applies.
Writes audit.json and prints a per-model classification:
  identical bytes / annotation-or-notes only / semantic difference (listed field by field).

Usage
  python3 ebi_source_audit.py --ebi biomodels_cache_ebi --mirror cache_all [--results torus_results.jsonl] --out audit.json
"""
import argparse, hashlib, json, math
from pathlib import Path

import libsbml

EBI_PREFIX = "https://www.ebi.ac.uk/biomodels/"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def strip(sb):
    """Remove annotations and notes recursively; return canonical XML string."""
    doc = libsbml.readSBMLFromFile(str(sb))
    for el in doc.getListOfAllElements():
        el.unsetAnnotation(); el.unsetNotes()
    doc.unsetAnnotation(); doc.unsetNotes()
    m = doc.getModel()
    if m is not None:
        m.unsetAnnotation(); m.unsetNotes()
    return libsbml.writeSBMLToString(doc)


def num(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)


def semantic(path):
    doc = libsbml.readSBMLFromFile(str(path))
    for conv in ("expandFunctionDefinitions", "expandInitialAssignments"):
        props = libsbml.ConversionProperties(); props.addOption(conv, True); doc.convert(props)
    m = doc.getModel()
    if m is None:
        return dict(error="no model")
    out = dict(level=f"L{m.getLevel()}V{m.getVersion()}", n_events=m.getNumEvents(),
               n_function_definitions=m.getNumFunctionDefinitions())
    out['compartments'] = {c.getId(): dict(size=num(c.getSize()) if c.isSetSize() else None, constant=c.getConstant())
                           for c in m.getListOfCompartments()}
    out['species'] = {s.getId(): dict(
        compartment=s.getCompartment(),
        init_conc=num(s.getInitialConcentration()) if s.isSetInitialConcentration() else None,
        init_amount=num(s.getInitialAmount()) if s.isSetInitialAmount() else None,
        boundary=s.getBoundaryCondition(), constant=s.getConstant(), hosu=s.getHasOnlySubstanceUnits())
        for s in m.getListOfSpecies()}
    out['parameters'] = {p.getId(): dict(value=num(p.getValue()) if p.isSetValue() else None, constant=p.getConstant())
                         for p in m.getListOfParameters()}
    out['rules'] = {(r.getVariable() or f"algebraic_{i}"): dict(type=r.getElementName(), math=libsbml.formulaToL3String(r.getMath()) if r.isSetMath() else None)
                    for i, r in enumerate(m.getListOfRules())}
    rx = {}
    for r in m.getListOfReactions():
        kl = r.getKineticLaw()
        lps = []
        if kl is not None:
            lps = [kl.getLocalParameter(i) for i in range(kl.getNumLocalParameters())] if m.getLevel() >= 3 else \
                  [kl.getParameter(i) for i in range(kl.getNumParameters())]
        rx[r.getId()] = dict(
            reactants=sorted((sr.getSpecies(), num(sr.getStoichiometry())) for sr in r.getListOfReactants()),
            products=sorted((sr.getSpecies(), num(sr.getStoichiometry())) for sr in r.getListOfProducts()),
            modifiers=sorted(mr.getSpecies() for mr in r.getListOfModifiers()),
            math=libsbml.formulaToL3String(kl.getMath()) if (kl is not None and kl.isSetMath()) else None,
            local={lp.getId(): num(lp.getValue()) for lp in lps})
    out['reactions'] = rx
    return out


def diff(a, b, path=""):
    """Field-by-field differences between two nested dicts."""
    d = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a:
                d.append(f"{path}/{k}: only in mirror")
            elif k not in b:
                d.append(f"{path}/{k}: only in EBI")
            else:
                d += diff(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, float) and isinstance(b, float):
        if not (a == b or abs(a - b) <= 1e-12 * max(abs(a), abs(b))):
            d.append(f"{path}: EBI {a!r} vs mirror {b!r}")
    elif a != b:
        d.append(f"{path}: EBI {a!r} vs mirror {b!r}")
    return d


def _child(fn, path, q):
    try:
        q.put(("ok", fn(path)))
    except Exception as e:
        q.put(("error", f"{type(e).__name__}: {e}"[:200]))


def isolated(fn, path, timeout=300):
    """Run a libsbml-based function in a child process: libsbml can segfault on some models."""
    import multiprocessing as mp, queue
    ctx = mp.get_context("fork" if hasattr(__import__("os"), "fork") else "spawn")
    import time as _t
    q = ctx.Queue(); pr = ctx.Process(target=_child, args=(fn, str(path), q)); pr.start()
    t0, st, val = _t.time(), None, None
    while st is None:
        try:
            st, val = q.get(timeout=0.2)
        except queue.Empty:
            if not pr.is_alive():
                try:
                    st, val = q.get(timeout=1.0)
                except queue.Empty:
                    st, val = "crash", f"child died (exit code {pr.exitcode})"
            elif _t.time() - t0 > timeout:
                pr.kill(); st, val = "timeout", f"> {timeout} s"
    pr.join(5)
    if pr.is_alive():
        pr.kill()
    return st, val


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ebi", required=True); ap.add_argument("--mirror", required=True)
    ap.add_argument("--results", default=None, help="torus_results.jsonl from the EBI run (optional hash cross-check)")
    ap.add_argument("--out", default="audit.json")
    a = ap.parse_args()
    ebi, mir = Path(a.ebi), Path(a.mirror)
    prov = json.loads((ebi / "provenance.json").read_text()) if (ebi / "provenance.json").exists() else None
    res_sha = {}
    if a.results:
        for line in Path(a.results).read_text().splitlines():
            if line.strip():
                r = json.loads(line); res_sha[r['file']] = r.get('sha256')
    ids = sorted(p.stem for p in ebi.glob("BIOMD*.xml"))
    report, counts = {}, {"identical bytes": 0, "annotation/notes only": 0, "semantic difference": 0, "missing in mirror": 0}
    prov_issues = []
    for mid in ids:
        fe, fm = ebi / f"{mid}.xml", mir / f"{mid}.xml"
        h = sha(fe)
        rec = dict(sha256_ebi=h)
        if prov is None:
            prov_issues.append(f"{mid}: no provenance.json")
        else:
            pr = prov.get(mid)
            if pr is None:
                prov_issues.append(f"{mid}: not in provenance.json")
            else:
                rec['url'] = pr.get('url')
                if not str(pr.get('url', '')).startswith(EBI_PREFIX):
                    prov_issues.append(f"{mid}: non-EBI url {pr.get('url')}")
                if pr.get('sha256') != h:
                    prov_issues.append(f"{mid}: provenance sha256 != file on disk")
        if res_sha and res_sha.get(f"{mid}.xml") not in (None, h):
            prov_issues.append(f"{mid}: results sha256 != file on disk")
        if not fm.exists():
            rec['class'] = "missing in mirror"; counts[rec['class']] += 1; report[mid] = rec; continue
        rec['sha256_mirror'] = sha(fm)
        if rec['sha256_mirror'] == h:
            rec['class'] = "identical bytes"
        else:
            (s1, se), (s2, sm) = isolated(semantic, fe), isolated(semantic, fm)
            if s1 != "ok" or s2 != "ok":
                rec['class'] = "unparseable"; rec['reason'] = f"EBI: {s1} {se if s1 != 'ok' else ''} | mirror: {s2} {sm if s2 != 'ok' else ''}"[:300]
                counts[rec['class']] = counts.get(rec['class'], 0) + 1; report[mid] = rec; continue
            d = diff(se, sm)
            (t1, x1), (t2, x2) = isolated(strip, fe), isolated(strip, fm)
            rec['stripped_identical'] = (t1 == "ok" and t2 == "ok" and x1 == x2)
            rec['class'] = "annotation/notes only" if (not d and rec['stripped_identical']) else (
                "semantic difference" if d else "annotation/notes only")
            rec['semantic_differences'] = d[:50]
            rec['n_semantic_differences'] = len(d)
            if not d and not rec['stripped_identical']:
                rec['note'] = "non-annotation XML differs but no analysed field differs (e.g. units, ordering, metadata)"
        counts[rec['class']] += 1
        report[mid] = rec
    Path(a.out).write_text(json.dumps(dict(counts=counts, provenance_issues=prov_issues, models=report), indent=1))
    print(json.dumps(counts, indent=1))
    print(f"provenance issues: {len(prov_issues)}"); [print("  ", x) for x in prov_issues[:20]]
    for mid, r in report.items():
        if r['class'] == "semantic difference":
            print(f"{mid}: {r['n_semantic_differences']} semantic differences, e.g. {r['semantic_differences'][:3]}")
        elif r.get('note'):
            print(f"{mid}: {r['note']}")


if __name__ == "__main__":
    main()
