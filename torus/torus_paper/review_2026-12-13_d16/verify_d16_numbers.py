"""verify_d16_numbers.py: recompute every number that the D15 and D16 revisions added to the TORUS manuscript.

D16 adds checks for the manifest rows (distinct pairs and names, witness gaps), E3 applicability, the kind of
Layer 1 disagreement in BIOMD 183 and 966, and the D10 clarification for BIOMD 584 and 608.

Read-only. Usage:  python3 -I verify_d15_numbers.py <cohort_protocol/production folder> [out.json]
Prints one line per entry (match or MISMATCH) and writes the entries with source hashes to out.json.
Sources: the frozen aggregation output, B.jsonl (Layer 1 records, as copied into the D1 reproduction kit),
the D10 Layer 3 supplement and erratum E1, the D11 records D1-D5, the production report and the D1 closure record.
"""
import hashlib, json, sys
from collections import Counter, defaultdict

B = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'ledger_entries.json'
SRC = {'AGG': 'AGGREGATION_OUTPUT.json', 'REP': 'PRODUCTION_AUDIT_REPORT_2026-12-13.md',
       'E1': 'd10_2026-12-13/PRODUCTION_AUDIT_REPORT_2026-12-13_ERRATUM_E1.md',
       'L3S': 'd10_2026-12-13/LAYER3_REPORTING_SUPPLEMENT_D10.json',
       'D1R': 'd11_2026-12-13/D1_FIXED_PARAMETER_RECONCILIATION.json',
       'D2': 'd11_2026-12-13/D2_LAYER1_L3F_CORRESPONDENCE.json', 'D3': 'd11_2026-12-13/D3_HISTORICAL_JOIN.json',
       'D45': 'd11_2026-12-13/D4_D5_RETENTION_AND_STRATA.json',
       'CLOS': 'd13_independent_audit_2026-12-13/D1_CLOSURE_RECORD.md',
       'BREC': 'd1_reproduction_kit_2026-12-13/inputs/torus_production/RUN/records/B.jsonl',
       'REV': 'd13_independent_audit_2026-12-13/D13_INDEPENDENT_XML_RESULTS.json'}
H = {k: hashlib.sha256(open(B + v, 'rb').read()).hexdigest() for k, v in SRC.items()}
J = lambda k: json.load(open(B + SRC[k]))
agg, d45, d3, l3, d2, d1 = J('AGG'), J('D45'), J('D3'), J('L3S'), J('D2'), J('D1R')
rep, e1, clos = (open(B + SRC[k]).read() for k in ('REP', 'E1', 'CLOS'))
brec = [json.loads(l)['record'] for l in open(B + SRC['BREC']) if l.strip()]
p43, p45 = agg['per_model']['v4.3'], agg['per_model']['v4.5']
D4 = d45['D4']
PREFIX = [('certain nonzero', 'certain'), ('undefined baseline', 'undefined'), ('undecided survival', 'undecided'),
          ('missing evidence', 'missing'), ('certain zero', 'eliminated'), ('P4 membership not established', 'notest'),
          ('full retention certain', 'full'), ('undecided R', 'undecR'), ('partial retention', 'partial'),
          ('zero retention certain', 'zeroR')]


def cls(key, tab):
    out = Counter()
    for k, n in D4[key][tab].items():
        for pre, lab in PREFIX:
            if k.startswith(pre):
                out[lab] += n
    return out


done = [r for r in brec if r['execution']['status'] == 'completed']
num = lambda f: f[5:15].lstrip('0')
l1 = lambda blk, v: ','.join(num(r['file']) for r in done if r['payload']['blocks'][blk]['verdict'] == v)
bm3 = d3['bm3']
c3 = [r for r in bm3 if r['current_execution'] == 'completed']
eq3 = [r for r in c3 if r['L3']['L3-E'] == 'PASS']
models3 = {r['model'] for r in bm3}
member = lambda c, o: sum(1 for m in p43.values() if m['P4'][c][o] == 'yes')
ct = d2['cross_tab_L3F']
E = []


def add(i, ms, val, src, how):
    E.append(dict(id=i, manuscript=ms, recomputed=val, match=str(ms) == str(val), source=src, derivation=how))


add('N01 relaxed O-rel', 582, sum(m['P3']['O-alg/O-rel']['member'] == 'yes' for m in p43.values()), 'AGG', 'P3 O-alg/O-rel')
add('N02 relaxed O-abs', 264, sum(m['P3']['O-abs']['member'] == 'yes' for m in p43.values()), 'AGG', 'P3 O-abs')
EXP = {('a', 'O-alg/O-rel'): (dict(certain=562, undecided=16, eliminated=3, undefined=44, missing=1),
                              dict(certain=50, undecided=16, eliminated=3, notest=1), 549, 37, 69),
       ('a', 'O-abs'): (dict(certain=254, undecided=7, eliminated=3, undefined=361, missing=1),
                        dict(certain=27, undecided=7, eliminated=3, notest=1), 245, 18, 37),
       ('b', 'O-alg/O-rel'): (dict(certain=561, undecided=17, eliminated=3, undefined=44, missing=1),
                              dict(certain=50, undecided=17, eliminated=3, missing=1), 548, 37, 71),
       ('b', 'O-abs'): (dict(certain=254, undecided=7, eliminated=3, undefined=361, missing=1),
                        dict(certain=28, undecided=7, eliminated=3, notest=1), 245, 19, 38)}
for (c, o), (p1, p4, f1, f4, mem) in EXP.items():
    key = f'{c}|{o}'
    c1, c4 = cls(key, 'P1_survival'), cls(key, 'P4_survival')
    for lab, v in p1.items():
        add(f'K-IA({c}) {o} P1 {lab}', v, c1[lab], 'D45', f'D4[{key}].P1_survival')
    for lab, v in p4.items():
        add(f'K-IA({c}) {o} P4 {lab}', v, c4[lab], 'D45', f'D4[{key}].P4_survival')
    add(f'K-IA({c}) {o} P1 full', f1, cls(key, 'P1_full_retention')['full'], 'D45', 'P1_full_retention')
    add(f'K-IA({c}) {o} P4 full', f4, cls(key, 'P4_full_retention')['full'], 'D45', 'P4_full_retention')
    add(f'K-IA({c}) {o} P4 members', mem, member(c, o), 'AGG', 'per_model P4 = yes')
add('562/626 %', 89.8, round(100 * 562 / 626, 1), '-', 'arithmetic')
add('254/626 %', 40.6, round(100 * 254 / 626, 1), '-', 'arithmetic')
r784, r608 = p43['BIOMD0000000784.xml'], p43['BIOMD0000000608.xml']
add('784 endpoint', 'crash,crash', f"{r784['endpoint']['a']['execution']},{r784['endpoint']['b']['execution']}", 'AGG', 'per_model')
add('784 P4', 'a:NE,NE b:yes,NE', 'a:{},{} b:{},{}'.format(r784['P4']['a']['O-alg/O-rel'], r784['P4']['a']['O-abs'],
                                                            r784['P4']['b']['O-alg/O-rel'], r784['P4']['b']['O-abs']).replace('not established', 'NE'), 'AGG', 'per_model')
add('608 P4', 'a:no,no b:yes,yes', 'a:{},{} b:{},{}'.format(r608['P4']['a']['O-alg/O-rel'], r608['P4']['a']['O-abs'],
                                                            r608['P4']['b']['O-alg/O-rel'], r608['P4']['b']['O-abs']), 'AGG', 'per_model')
st = agg['steady']['v4.3']
add('steady reduced (a), (b), unresolved', '7,9,1,1', f"{st['a']['demonstrated reduction']},{st['b']['demonstrated reduction']},{st['a']['unresolved']},{st['b']['unresolved']}", 'AGG', 'steady')
add('L1-H partial', 75, sum(r['payload']['blocks']['L1-H']['verdict'] == 'PARTIAL' for r in done), 'BREC', 'L1-H')
ev = Counter(m['evidence_level'] for m in p43.values())
add('reconstruction E3, E2, not computed', '470,154,2', f"{ev['E3']},{ev['E2']},{ev['not computed']}", 'AGG', 'evidence_level')
add('not reconstructed', '579,723', ','.join(num(k) for k, m in p43.items() if m['evidence_level'] == 'not computed'), 'AGG', 'evidence_level')
add('240 s limit in report', True, 'engine analysis limit 240 s' in rep, 'REP', 'Sect. 2')
common = [k for k in p43 if k in p45]
add('v4.5 summary-row changes', 0, sum(p43[k]['summary_row'] != p45[k]['summary_row'] for k in common), 'AGG', '625 common')
add('579 outside v4.5', True, 'BIOMD0000000579.xml' not in p45 and '579 is not in the frozen v4.5 population' in e1, 'AGG, E1', '')
add('Layer 1 completed', 624, len(done), 'BREC', 'status')
add('Layer 1 crashed', '498,739', ','.join(num(r['file']) for r in brec if r['execution']['status'] != 'completed'), 'BREC', 'status')
agree = {'value_scaled', 'band_rounding_value_scaled'}
ok = lambda b: b['verdict'] == 'PASS' and b['configs_not_formed'] == 0 and not any(n for k, n in b['outcomes'].items() if k not in agree)
add('rates and RHS agree at every tested configuration', 609, sum(all(ok(r['payload']['blocks'][b]) for b in ('L1-C', 'L1-D')) for r in done), 'BREC', 'L1-C, L1-D')
add('L1-C partial', 12, sum(r['payload']['blocks']['L1-C']['verdict'] == 'PARTIAL' for r in done), 'BREC', 'L1-C')
add('L1-C fail', '393', l1('L1-C', 'FAIL'), 'BREC', 'L1-C')
add('L1-C unresolved', '183,966', l1('L1-C', 'UNRESOLVED'), 'BREC', 'L1-C')
add('L1-B fail', '393,584,608', l1('L1-B', 'FAIL'), 'BREC', 'L1-B')
add('584, 608 rates', 'PASS,PASS,PASS,PASS', ','.join(r['payload']['blocks'][b]['verdict'] for r in done if num(r['file']) in ('584', '608') for b in ('L1-C', 'L1-D')), 'BREC', '')
lg = agg['l1g']['verdicts']['census']
add('L1-G census', '1045,12,1,633', f"{lg['PASS']},{lg['PARTIAL']},{lg['UNRESOLVED']},{','.join(num(x) for x in agg['l1g']['unresolved']['census'])}", 'AGG', 'l1g')
ms = agg['manifest']['v4.3']
add('manifest', '32999,1475,292,346,110', f"{ms['sums']['CONFORMING']},{ms['sums']['UNDOCUMENTED']},{ms['models_with_undocumented']},{ms['sums']['INCONSISTENT']},{ms['models_with_inconsistent']}", 'AGG', 'manifest')
add('mechanisms', '153,132,61', ','.join(str(v) for v in d1['summary']['mechanism_counts'].values()), 'D1R', 'summary')
add('reviewer 346, 342, 324, 22', True, all(s in clos for s in ('Exponent dependence | 346/346', '342 with the parameter itself', 'kinetic-law dependence witnesses | 324/346; 22 unresolved')), 'CLOS', 'closure table')
acc, vd, fam = l3['accounting'], l3['verdict_distributions_historical_completed'], l3['by_family']
add('Layer 3 inputs', '492,450,42', f"{acc['inventory']['historical']},{acc['by_family']['BM3']},{acc['by_family']['BM2-B']}", 'L3S', 'accounting')
h = acc['execution_by_role']['historical']
add('rebuilt, not run', '485,7', f"{h['completed']},{h['crash'] + h['time limit']}", 'L3S', 'accounting')
add('L3-E pass, fail', '479,6', f"{vd['L3-E']['PASS']},{vd['L3-E']['FAIL']}", 'L3S', 'verdicts')
add('L3-F fail inputs, models', '44,14', f"{vd['L3-F']['FAIL']},{sum(v['models'] for k, v in ct.items() if k.startswith('FAIL'))}", 'L3S, D2', '')
k41 = next(k for k in ct if 'global exponent' in k); k3 = next(k for k in ct if k.startswith('FAIL | no such'))
add('explained 41/13, unexplained 3/1, passes with parameter 0', '41,13,3,1,0',
    f"{ct[k41]['instances']},{ct[k41]['models']},{ct[k3]['instances']},{ct[k3]['models']},{sum(v['instances'] for k, v in ct.items() if k.startswith('PASS') and 'no such' not in k)}", 'D2', 'cross_tab_L3F')
add('BM2-B rebuilt, completed+76, L3-E pass, L3-F fail', '38,42,37,1,38,2',
    f"{fam['BM2-B']['completed']},{fam['BM2-B']['instances']},{acc['historical_record_by_family_x_execution']['BM2-B | result | completed']},{acc['historical_record_by_family_x_execution']['BM2-B | error | completed']},{fam['BM2-B']['by_block']['L3-E']['PASS']},{fam['BM2-B']['by_block']['L3-F']['FAIL']}", 'L3S', 'by_family')
f3 = [r for r in eq3 if r['L3']['L3-F'] == 'FAIL']
add('BM3 rebuilt, equal, F-fail runs, F-fail models, D-only runs, E-fail', '447,441,42,14,3,6',
    f"{len(c3)},{len(eq3)},{len(f3)},{len({r['model'] for r in f3})},{sum(r['L3']['L3-D'] == 'FAIL' for r in eq3)},{len(c3) - len(eq3)}", 'D3', 'bm3')
sb = d3['strata']['bm3_b2_by_model_stratum']
add('B2 equal strata 107,14,1,2; exceptions 25 no FAIL; evaluable 149', '107,14,1,2,25,149',
    f"{sb['equal | no FAIL block']},{sb['equal | L3-F FAIL only (configuration non-correspondence candidate)']},{sb['equal | L3-D FAIL only (harness parser)']},{sb['equal | L3-E FAIL (comparator system not TORUS side T)']},{d3['strata']['b2_exception_strata'].get('no FAIL block')},{len(models3) - sb['not evaluable | not completed today']}", 'D3', 'strata')
add('716/717 equal in B2', True, d3['strata']['biomd716_717']['b2'].startswith('equal'), 'D3', 'strata')

# ---- D16 additions
rev = J('REV')
inc = [r for r in rev['rows'] if r['verdict'] == 'INCONSISTENT']
add('D16 flagged rows, distinct model-symbol pairs, distinct names, models', '346,346,236,110',
    f"{len(inc)},{len({(r['file'], r['name']) for r in inc})},{len({r['name'].split('::')[-1] for r in inc})},{len({r['file'] for r in inc})}", 'REV', 'rows with verdict INCONSISTENT')
add('D16 rows without positive-base witness', '51 vPFK::nPFK; 246 n_ex1',
    '; '.join(f"{num(r['file'])} {r['name']}" for r in inc if not r.get('basew')), 'REV', 'basew empty')
add('D16 rows without kinetic-law witness', 22, sum(1 for r in inc if not r.get('ratew')), 'REV', 'ratew empty')
add('D16 rows with the parameter itself as exponent', 342, sum(1 for r in inc if r.get('exponent_is_parameter')), 'REV', '')
add('D16 E3 applies / E2 only', '470,154', f"{ev['E3']},{ev['E2']}", 'AGG', 'evidence_level; discrepancy at E3 = %d' % agg['evidence']['v4.3']['levels']['discrepancy at E3'])
for f in ('BIOMD0000000183.xml', 'BIOMD0000000966.xml'):
    r = next(x for x in done if x['file'] == f)
    add(f'D16 {num(f)} unresolved by reference disagreement', True,
        all(r['payload']['blocks'][b]['outcomes']['reference_disagreement'] > 0 for b in ('L1-C', 'L1-D')), 'BREC', 'L1-C, L1-D outcomes')
for f in ('BIOMD0000000584.xml', 'BIOMD0000000608.xml'):
    r = next(x for x in done if x['file'] == f)
    add(f'D16 {num(f)} rates and RHS: all 12 configurations formed and value-scaled; L1-B FAIL', True,
        all(ok(r['payload']['blocks'][b]) and r['payload']['blocks'][b]['configs_tested'] == 12 for b in ('L1-C', 'L1-D')) and r['payload']['blocks']['L1-B']['verdict'] == 'FAIL', 'BREC', '')
add('D16 PASS rate/RHS blocks with any term-scaled-only or outside-regime outcome', 0,
    sum(1 for r in done for b in ('L1-C', 'L1-D') if r['payload']['blocks'][b]['verdict'] == 'PASS' and (r['payload']['blocks'][b]['outcomes']['term_scaled_only'] or r['payload']['blocks'][b]['outcomes']['outside_qualified_regime'])), 'BREC', '')

for e in E:
    print(('match    ' if e['match'] else 'MISMATCH ') + e['id'], '|', e['manuscript'], '|', e['recomputed'])
print(len(E), 'entries,', sum(not e['match'] for e in E), 'mismatches')
json.dump({'sources': {k: {'path': v, 'sha256': H[k]} for k, v in SRC.items()}, 'entries': E}, open(OUT, 'w'), indent=1, default=str)
