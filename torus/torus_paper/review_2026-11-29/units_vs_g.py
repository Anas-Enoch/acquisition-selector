"""
units_vs_g.py -- TORUS enhancement E1: how many scaling directions can a change of units produce, compared with dim g?

Usage:  python3 -I units_vs_g.py <torus_results.jsonl> <sbml_dir> <out_prefix>

For every analysed model (status "ok") in the version-4.3 results file, the script reads the SBML file and collects the
units of every symbol TORUS treats as unknown or fixed: species, compartments, global parameters and local (kinetic-law)
parameters, plus the model-level defaults. Each unit is converted to SI base units with libSBML.

TORUS fixes time and compartment sizes (weight 0), so a change of units can rescale the model only through the other
base dimensions that occur: substance (mole, item, avogadro), mass, temperature, current and luminous intensity. Each such
base dimension contributes at most one scaling direction, so the unit-induced scalings span at most d_u directions,
where d_u is the number of those dimensions that occur. If dim g > d_u, then g contains directions that no change of units
can produce. That conclusion is rigorous only when every symbol has a declared or level-default unit (class "complete");
for classes "partial" and "none", d_u counts only the declared units and the comparison is reported separately.

Species test (needs species units only, which SBML level 2 always defines). A change of units multiplies every species
whose units involve the same free base dimensions by the same factor, because volumes are fixed. On the species
coordinates, the unit-induced scalings therefore span at most d_s directions, where d_s is the number of free base
dimensions in the species units. The results file records rank_abs_conc, the rank of the absolute-concentration
functionals, which is the rank of g on the species coordinates. If rank_abs_conc > d_s, g contains directions that no
change of units produces, whatever the units of the parameters.

No numerical data are read; only SBML unit declarations and the dimensions already recorded in the results file.
Outputs: <out_prefix>.csv (one row per model) and <out_prefix>_summary.txt.
"""
import sys, os, re, json, csv, collections
import libsbml

FREE = {'mole': 'substance', 'item': 'substance', 'avogadro': 'substance', 'kilogram': 'mass', 'gram': 'mass',
        'kelvin': 'temperature', 'ampere': 'current', 'candela': 'luminous_intensity'}
FIXED = {'second': 'time', 'metre': 'length', 'litre': 'length'}
NONE = {'dimensionless', 'radian', 'steradian', 'invalid'}


def dims_of(ud):
    """Set of free base dimensions with a nonzero exponent in UnitDefinition ud (after conversion to SI)."""
    if ud is None or ud.getNumUnits() == 0:
        return None
    si = libsbml.UnitDefinition.convertToSI(ud)
    out = set()
    for k in range(si.getNumUnits()):
        u = si.getUnit(k)
        kind = libsbml.UnitKind_toString(u.getKind())
        if u.getExponentAsDouble() == 0 or kind in NONE or kind in FIXED:
            continue
        out.add(FREE.get(kind, 'other:' + kind))
    return out


def model_units(path):
    doc = libsbml.readSBMLFromFile(path)
    m = doc.getModel()
    if m is None:
        return dict(status='unreadable', errors=doc.getNumErrors(libsbml.LIBSBML_SEV_ERROR))
    level = doc.getLevel()
    dims, sdims, n_sym, n_units, n_sp, n_sp_units = set(), set(), 0, 0, 0, 0
    per_kind = collections.Counter()

    def add(obj, kind, declared):
        nonlocal n_sym, n_units
        n_sym += 1
        d = dims_of(obj.getDerivedUnitDefinition()) if declared else None
        if d is not None:
            n_units += 1
            dims.update(d)
        else:
            per_kind[kind] += 1

    for s in m.getListOfSpecies():
        # level 2 defines default substance units; level 3 needs model or species substanceUnits
        declared = level < 3 or s.isSetSubstanceUnits() or m.isSetSubstanceUnits()
        add(s, 'species_without_units', declared)
        n_sp += 1
        d = dims_of(s.getDerivedUnitDefinition()) if declared else None
        if d is not None:
            n_sp_units += 1
            sdims.update(d)
    for c in m.getListOfCompartments():
        declared = level < 3 or c.isSetUnits() or (c.getSpatialDimensionsAsDouble() == 3 and m.isSetVolumeUnits())
        add(c, 'compartments_without_units', declared)
    for p in m.getListOfParameters():
        add(p, 'global_parameters_without_units', p.isSetUnits())
    for r in m.getListOfReactions():
        kl = r.getKineticLaw()
        if kl is None:
            continue
        lps = kl.getListOfLocalParameters() if level >= 3 else kl.getListOfParameters()
        for p in lps:
            add(p, 'local_parameters_without_units', p.isSetUnits())
    if level >= 3:
        for attr in ('Substance', 'Extent'):
            if getattr(m, 'isSet%sUnits' % attr)():
                ud = m.getUnitDefinition(getattr(m, 'get%sUnits' % attr)())
                if ud is not None:
                    dims.update(dims_of(ud) or set())
                else:  # a base-unit name such as "mole"
                    kind = getattr(m, 'get%sUnits' % attr)()
                    if kind in FREE:
                        dims.add(FREE[kind])
    cls = 'complete' if n_units == n_sym else ('none' if n_units == 0 else 'partial')
    return dict(status='ok', level=level, n_symbols=n_sym, n_with_units=n_units, unit_class=cls,
                free_dims=sorted(dims), d_u=len(dims), missing=dict(per_kind),
                species_units_complete=(n_sp_units == n_sp), species_dims=sorted(sdims), d_s=len(sdims))


def index_sbml(root):
    by_name, by_id = {}, collections.defaultdict(list)
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith('.xml'):
                p = os.path.join(dp, f)
                by_name.setdefault(f, []).append(p)
                mm = re.search(r'BIOMD0*(\d+)', f)
                if mm:
                    by_id[int(mm.group(1))].append(p)
    return by_name, by_id


def main(jsonl, sbml_dir, out):
    by_name, by_id = index_sbml(sbml_dir)
    rows = []
    for line in open(jsonl):
        r = json.loads(line)
        if not r.get('status') == 'ok':
            continue
        base = os.path.basename(str(r['file']))
        mm = re.search(r'BIOMD0*(\d+)', base)
        cand = by_name.get(base) or (by_id.get(int(mm.group(1))) if mm else None) or []
        row = dict(file=base, biomd=int(mm.group(1)) if mm else None,
                   dim_g_dynamic=r['dynamic']['dim_g'], dim_g_steady=r['steady']['dim_g'],
                   rank_conc_dynamic=r['dynamic']['rank_abs_conc'], rank_conc_steady=r['steady']['rank_abs_conc'])
        if not len(cand) == 1:
            row.update(status='sbml_not_found' if not cand else 'sbml_ambiguous', n_candidates=len(cand))
        else:
            row.update(model_units(cand[0]), sbml_path=cand[0])
        if row.get('status') == 'ok':
            row['g_exceeds_units_dynamic'] = row['dim_g_dynamic'] > row['d_u']
            row['g_exceeds_units_steady'] = row['dim_g_steady'] > row['d_u']
            for reg in ('dynamic', 'steady'):
                row[f'species_test_{reg}'] = (row[f'rank_conc_{reg}'] > row['d_s']) if row['species_units_complete'] else None
        rows.append(row)
    keys = ['file', 'biomd', 'status', 'level', 'unit_class', 'n_symbols', 'n_with_units', 'free_dims', 'd_u',
            'dim_g_dynamic', 'dim_g_steady', 'g_exceeds_units_dynamic', 'g_exceeds_units_steady',
            'species_units_complete', 'species_dims', 'd_s', 'rank_conc_dynamic', 'rank_conc_steady',
            'species_test_dynamic', 'species_test_steady', 'missing', 'sbml_path']
    with open(out + '.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        for row in rows:
            w.writerow({k: (json.dumps(row[k]) if isinstance(row.get(k), (list, dict)) else row.get(k)) for k in keys})
    ok = [x for x in rows if x.get('status') == 'ok']
    L = [f'models in results file with status ok: {len(rows)}; SBML read: {len(ok)}; '
         f'not found/ambiguous/unreadable: {len(rows) - len(ok)}']
    for cls in ('complete', 'partial', 'none', 'all'):
        S = ok if cls == 'all' else [x for x in ok if x['unit_class'] == cls]
        if not S:
            L.append(f'[{cls}] 0 models'); continue
        du = collections.Counter(x['d_u'] for x in S)
        dims = collections.Counter(d for x in S for d in x['free_dims'])
        L.append(f'[{cls}] {len(S)} models | d_u distribution {dict(sorted(du.items()))} | free dimensions {dict(dims)}')
        for reg in ('dynamic', 'steady'):
            ex = sum(x[f'g_exceeds_units_{reg}'] for x in S)
            pos = sum(x[f'dim_g_{reg}'] > 0 for x in S)
            L.append(f'    {reg}: dim g > d_u in {ex} of {len(S)} (of the {pos} with dim g > 0)')
    S = [x for x in ok if x['species_units_complete']]
    L.append(f'[species test] species units defined in {len(S)} of {len(ok)} models | d_s distribution '
             f'{dict(sorted(collections.Counter(x["d_s"] for x in S).items()))}')
    for reg in ('dynamic', 'steady'):
        ex = sum(bool(x[f'species_test_{reg}']) for x in S)
        pos = sum(x[f'rank_conc_{reg}'] > 0 for x in S)
        L.append(f'    {reg}: rank on species > d_s (g has directions no unit change produces) in {ex} of {len(S)} '
                 f'(of the {pos} with rank > 0)')
    open(out + '_summary.txt', 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    if not len(sys.argv) == 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
