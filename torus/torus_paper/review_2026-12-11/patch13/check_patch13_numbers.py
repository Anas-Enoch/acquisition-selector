#!/usr/bin/env python3
"""Traces every number that manuscript patches 11 to 13 introduce or relabel to its record (text after patch 13).

For each fact: the value is recomputed from the record, compared with the expected value, and the phrase that
carries it is searched in the patched TeX (whitespace-insensitive, exactly as written). Reads only; writes nothing
except its report on stdout. Standard library only.

usage: python3 check_patch13_numbers.py [REPO_ROOT] [--tex DIR] [--bm3 PATH_TO_bm3_comparison.json]
       REPO_ROOT defaults to the current directory; --tex defaults to REPO_ROOT/torus_paper."""
import json, os, re, sys, hashlib, statistics

args = sys.argv[1:]
def opt(name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
TEXDIR = opt('--tex', None); BM3 = opt('--bm3', None)
ROOT = args[0] if args else '.'
TEXDIR = TEXDIR or os.path.join(ROOT, 'torus_paper')
P = lambda *a: os.path.join(ROOT, *a)
RV = 'torus_paper/review_2026-12-11'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
norm = lambda s: re.sub(r'\s+', ' ', s)

TEX = {f: norm(open(os.path.join(TEXDIR, f)).read()) for f in
       ('torus_main.tex', 'torus_intro.tex', 'torus_methods.tex', 'torus_results.tex', 'torus_discussion.tex',
        'torus_supplement.tex', 'torus_references.bib')}
ALL = ' '.join(v for k, v in TEX.items() if k.endswith('.tex'))

def load(path):
    return {r['file']: r for r in map(json.loads, open(path)) if r['status'] == 'ok'}
V44 = load(P('lie/runs/ebi_user_full_v44_derived/torus_results.jsonl'))
V45 = load(P('lie/runs/ebi_user_full_v45/torus_results.jsonl'))
ACC = json.load(open(P('tests_v4_5/acceptance/acceptance_R1_R4.json')))
DM = json.load(open(P('tests_v4_5/acceptance/diag_mac_compare.json')))
D579 = json.load(open(P('tests_v4_5/acceptance/diag_579_compare.json')))
D579R = [json.loads(l) for l in open(P('tests_v4_5/acceptance/diag_579/v45/torus_results.jsonl'))][0]
R3 = json.load(open(P(RV, 'exact_census_v0_2/run/exact_census_v0_2_r3_summary.json')))
RED = json.load(open(P(RV, 'exact_census_v0_2/run_reduced/exact_census_v0_2_reduced_summary.json')))
B3R = json.load(open(P(RV, 'bm3_partA_reduced/run/bm3_A_reduced_summary.json')))
PROBE = json.load(open(P(RV, 'probe_lists.json')))
BM3 = BM3 or next((p for p in (P('bm3_sijl/bm3_comparison.json'), P('torus/bm3_sijl/bm3_comparison.json')) if os.path.exists(p)), None)
B3 = json.load(open(BM3))['totals']

S = lambda r: r['steady']; Dy = lambda r: r['dynamic']
num = lambda f: int(re.search(r'(\d+)\.xml', f).group(1))
FL, FLR, CF = 'param_dim_after_all_conc_and_flux', 'param_dim_after_all_conc_and_flux_excl_blocked', 'param_dim_after_all_abs_conc'
SEL, SELR = 'param_selection_conc_flux', 'param_selection_conc_flux_excl_blocked'
def frac(recs, f):
    v = [x for x in (f(r) for r in recs.values()) if x is not None]
    return f'{sum(1 for x in v if x)} of {len(v)}'
def cnt(recs, f): return sum(1 for r in recs.values() if f(r))
def stalled(key): return lambda r: (S(r)[key]['greedy_stalled'] if S(r).get(key) else None)
def larger(key): return lambda r: (None if not S(r).get(key) or S(r)[key].get('min_size') is None
                                   else S(r)[key]['greedy_size'] > S(r)[key]['min_size'])
def syn(key): return lambda r: (None if S(r)[key] is None else S(r)[key] > 0)
def quart(v):
    v = sorted(v); q = statistics.quantiles(v, n=4, method='inclusive')
    f = lambda x: str(int(x)) if float(x).is_integer() else str(x)
    return f'{f(statistics.median(v))} ({f(q[0])}--{f(q[2])})'
pct = lambda a, b: f'{100 * a / b:.1f}'

only44 = sorted(set(V44) - set(V45)); r579 = V44['BIOMD0000000579.xml']
surv_f = {f for f, r in V45.items() if S(r)[FL] > 0}; surv_r = {f for f, r in V45.items() if S(r)[FLR] > 0}
low_f = {f for f, r in V45.items() if S(r)[CF] > S(r)[FL]}; low_r = {f for f, r in V45.items() if S(r)[CF] > S(r)[FLR]}
dyn264 = {f for f, r in V44.items() if Dy(r)[CF] > 0}; st264 = {f for f, r in V44.items() if S(r)[FL] > 0}
inc = [S(r)[FLR] - S(r)[FL] for r in V45.values()]
nb = {f: len(r['blocked_reactions']) for f, r in V45.items()}
fmax = max(nb, key=nb.get)
both_syn = [r for r in V45.values() if S(r)['synergy_pairs'] is not None and S(r)['synergy_pairs_excl_blocked'] is not None]
b100_44 = {f: r for f, r in V44.items() if num(f) <= 100}; b100_45 = {f: r for f, r in V45.items() if num(f) <= 100}
gk = ACC['R1']['gate_keys']
a2 = B3R['reduced']['A2r_status']; a2k = {k.split(' ')[0]: v for k, v in a2.items()}

# (name, computed, expected, [phrases that must be present, each in the named file or anywhere])
F = []
def fact(name, got, exp, *phrases): F.append((name, got, exp, phrases))

# ---- cohorts and the BIOMD 579 exception
fact('census of record (v4.4-derived, ok)', len(V44), 626, ('torus_methods.tex', 'The census of record remains the 626 models'))
fact('v4.5 completed', len(V45), 625, ('torus_methods.tex', 'the 625 models that completed under v4.5'))
fact('model in the census and not in v4.5', only44, ['BIOMD0000000579.xml'], ('torus_methods.tex', 'BIOMD 579 timed out during the v4.5 analysis'))
ch = ACC['R1']['status_or_reason_changed']
fact('R1: files whose status changed', [c['file'] for c in ch], ['BIOMD0000000579.xml'], ('torus_methods.tex', 'It failed on one file: BIOMD 579'))
fact('R1: 579 v4.3/v4.4 seconds', ch[0]['v44_seconds'], 189.2, ('torus_methods.tex', r'in 189\,s by v4.3'), ('torus_supplement.tex', r'analysed (189.2\,s)'))
fact('R1: 579 v4.5 status, phase, guard', (ch[0]['v45'][1], ch[0]['timeout_phase'], ch[0]['guard_status']), ('timeout 240s', 'analysis', 'completed'),
     ('torus_supplement.tex', r'a timeout at 240\,s during the analysis phase; its guard had completed'))
fact('R1 verdict', ACC['R1']['pass'], False, ('torus_methods.tex', 'the acceptance run therefore failed, on R1'))
fact('R1: substantive differences elsewhere', ACC['R1']['substantive_differences'], 0, ('torus_methods.tex', 'In the other 1057 files no status and no substantive field changed'))
fact('R1: gate floats differing / files', (ACC['R1']['gate_differences'], ACC['R1']['gate_files']), (792, 212),
     ('torus_methods.tex', '792 floating-point diagnostics of the validity gates differed in 212 files'), ('torus_supplement.tex', '792 floating-point values differed in 212 files'))
fact('R1: singular values / trajectory errors among them',
     (sum(v for k, v in gk.items() if 'gap' in k), sum(v for k, v in gk.items() if 'trajectory' in k)), (789, 3),
     ('torus_supplement.tex', '789 singular values on either side of the numerical rank gap and three trajectory errors'))
fact('status counts v4.5', ACC['R1']['status_v45'], {'skipped': 423, 'ok': 625, 'crash': 2, 'timeout': 8})
fact('R2 verdict / models without blocked reaction', (ACC['R2']['pass'], ACC['R2']['without_blocked_reaction'], len(ACC['R2']['violations'])), (True, 400, 0),
     ('torus_methods.tex', 'in the 400 analysed models without a blocked reaction'), ('torus_supplement.tex', 'in all 400 analysed models without a blocked reaction'))
fact('R3 verdict / match / mismatch / unevaluable', (R3['verdict'], R3['counts']['match'], len(R3['mismatches']), len(R3['unevaluable'])), ('PASSES', 625, 0, 0),
     ('torus_methods.tex', 'they equal the engine\'s sets in all 625 models'), ('torus_supplement.tex', 'in 625 of 625 models'))
fact('R4 verdict / pairs / guard status', (ACC['R4']['pass'], ACC['R4']['guard_pairs_total'], ACC['R4']['guard_status']),
     (True, 162799, {'completed': 1054, 'incomplete': 2, 'not_completed': 2}),
     ('torus_methods.tex', r'162\,799 reaction--species pairs'), ('torus_supplement.tex', 'The guard completed on 1054 files, was incomplete on 2 files'))
fact('R4: incomplete / not completed files', ([c['file'][-8:-4].lstrip('0') for c in ACC['R4']['c_incomplete']], [c['file'][-8:-4].lstrip('0') for c in ACC['R4']['d_not_completed']]),
     (['40', '437'], ['429', '499']), ('torus_supplement.tex', 'BIOMD 40 and 437'), ('torus_supplement.tex', 'BIOMD 429 and 499'))
fact('Mac diagnostic: 579 alone, v4.5', (DM['d1_579_v45_alone']['status'], DM['d1_579_v45_alone']['seconds'], DM['d1_579_v45_alone']['timeout_phase']), ('timeout', 240.2, 'analysis'),
     ('torus_supplement.tex', r'(240.2\,s, analysis phase)'), ('torus_methods.tex', 'again reached the limit under v4.5'))
fact('Mac diagnostic: 579 alone, v4.4', (DM['d2_579_v44_alone']['status'], DM['d2_579_v44_alone']['seconds'], DM['d2_579_v44_alone']['october_record_to_today']['values_compared'],
      DM['d2_579_v44_alone']['october_record_to_today']['other_differences'] + DM['d2_579_v44_alone']['october_record_to_today']['gate_output_differences']), ('ok', 180.2, 91, 0),
     ('torus_supplement.tex', r'completed in 180.2\,s and reproduced the original record in all 91 compared values'), ('torus_methods.tex', r'completed in 180\,s under v4.4'))
d3 = DM['d3_003_v45_alone']
fact('Mac diagnostic: BIOMD 3 alone, v4.5', (d3['october_record_to_alone']['other_differences'] + d3['october_record_to_alone']['gate_output_differences'], d3['october_record_to_full_run']['gate_output_differences']), (0, 4),
     ('torus_supplement.tex', 'four of its gate diagnostics differed'))
fact('exploratory run: 579 blocked / reactions / seconds / floors', (len(D579R['blocked_reactions']), D579R['n_reactions'], D579['seconds_cloud_v45'], S(D579R)[FL], S(D579R)[FLR]), (97, 167, 589.5, 0, 0),
     ('torus_methods.tex', '97 of the 167 reactions of BIOMD 579 were stoichiometrically blocked'), ('torus_supplement.tex', r'it completed in 590\,s, and 97 of its 167 reactions were blocked'))
fact('largest blocked count among the 625', (nb[fmax], V45[fmax]['n_reactions'], num(fmax)), (74, 102, 175),
     ('torus_methods.tex', 'the largest number among the 625 completed models is 74'), ('torus_supplement.tex', '74 of 102 reactions, in BIOMD 175'))
# ---- blocked reactions
fact('models with a blocked reaction / blocked / all reactions', (cnt(V45, lambda r: r['blocked_reactions']), sum(nb.values()), sum(r['n_reactions'] for r in V45.values())), (225, 1392, 14680),
     ('torus_results.tex', 'In 225 of the 625 models at least one reaction is stoichiometrically blocked'), ('torus_supplement.tex', r'1392 of 14\,680 reactions'))
fact('all reactions blocked / some', (cnt(V45, lambda r: r['blocked_reactions'] and len(r['blocked_reactions']) == r['n_reactions']),
      cnt(V45, lambda r: r['blocked_reactions'] and len(r['blocked_reactions']) < r['n_reactions'])), (47, 178), ('torus_supplement.tex', 'In 47 models every reaction is blocked, and in 178 some are'))
# ---- paired comparison on the same 625 (records) and its exact verification
fact('survival, original pool, 625', len(surv_f), 264, ('torus_results.tex', 'the formal count for the same 625 models is 264'))
fact('survival, reduced pool, 625', (len(surv_r), pct(len(surv_r), 625)), (323, '51.7'), ('torus_results.tex', r'323 of the 625 models that completed the corrective recomputation (51.7\%)'),
     ('torus_results.tex', r'323 of 625 (51.7\%)\footnotemark[2]'),
     ('torus_results.tex', 'This is the exact count under the reduced formal constraints, not a bound'),
     ('torus_results.tex', '323 is a lower bound on the number of models in which a parameter-acting symmetry'))
fact('fluxes lower the concentration-only floor: original -> reduced, 625', (len(low_f), len(low_r)), (599, 553), ('torus_supplement.tex', 'Fluxes of the pool lower the concentration-only floor & 600 & 599 & 553'))
fact('exact census v0.2: same four numbers', (RED['descriptive']['formal']['D1_floor_positive'], RED['descriptive']['reduced']['D1_floor_positive'],
      RED['descriptive']['formal']['D2_fluxes_lower_conc_floor'], RED['descriptive']['reduced']['D2_fluxes_lower_conc_floor']), (264, 323, 599, 553))
fact('exact census v0.2: reduced rank and floor equal the engine', (RED['C1_declared_reduced']['models_equal'], RED['C2_engine_interp_reduced']['models_equal'], RED['C3_declared_formal_six']['models_equal'], len(RED['not_evaluated'])), (625, 625, 625, 0),
     ('torus_methods.tex', 'equal the engine\'s values in all 625 models'), ('torus_methods.tex', 'conditional on the shared model translation and weight construction'),
     ('torus_supplement.tex', 'conditional on that shared model translation and weight construction'))
fact('floor zero: original / reduced, 625', (625 - len(surv_f), 625 - len(surv_r)), (361, 302), ('torus_supplement.tex', '& 362 & 361 & 302'))
fact('reduced floor above / below the original', (sum(x > 0 for x in inc), sum(x < 0 for x in inc)), (109, 0), ('torus_results.tex', 'raises the formal parameter floor in 109 models'),
     ('torus_supplement.tex', 'raises the formal parameter floor in 109 models and lowers it in none'))
fact('increase by 1 / 2 / 3 / >=4 / max', (inc.count(1), inc.count(2), inc.count(3), sum(x >= 4 for x in inc), max(inc), num(max(V45, key=lambda f: S(V45[f])[FLR] - S(V45[f])[FL]))), (69, 20, 8, 12, 19, 451),
     ('torus_supplement.tex', 'by 1 in 69 models, by 2 in 20, by 3 in 8 and by 4 or more in 12 (largest increase 19, in BIOMD 451)'))
fact('zero -> positive / no longer lowering (set differences)', (len(surv_r - surv_f), len(surv_f - surv_r), len(low_f - low_r), len(low_r - low_f)), (59, 0, 46, 0),
     ('torus_supplement.tex', 'In 59 of these models'), ('torus_supplement.tex', 'In 46 models'))
# ---- historical formal counts, 626 (unchanged values, now under the formal label)
fact('626: param-acting / survive conc / survive conc+flux / zero / fluxes lower / conc alone',
     (cnt(V44, lambda r: S(r)['param_acting_dim'] > 0), cnt(V44, lambda r: S(r)[CF] > 0), len(st264), 626 - len(st264), cnt(V44, lambda r: S(r)[CF] > S(r)[FL]), cnt(V44, lambda r: S(r)['rank_abs_conc'] == S(r)['dim_g'])),
     (622, 608, 264, 362, 600, 18), ('torus_results.tex', r'survives in 608 of the 626 models (97.1\%)'), ('torus_results.tex', r'608 (97.1\%)\footnotemark[1]'),
     ('torus_supplement.tex', '& 622 & 621 & 621'), ('torus_supplement.tex', '& 608 & 607 & 607'), ('torus_supplement.tex', '& 264 & 264 & 323'), ('torus_supplement.tex', '& 18 & 18 & 18'))
fact('625: param-acting / survive conc / conc alone', (cnt(V45, lambda r: S(r)['param_acting_dim'] > 0), cnt(V45, lambda r: S(r)[CF] > 0), cnt(V45, lambda r: S(r)['rank_abs_conc'] == S(r)['dim_g'])), (621, 607, 18))
fact('shares printed before the amendment', (pct(608, 626), pct(264, 626), pct(600, 626), pct(18, 626)), ('97.1', '42.2', '95.8', '2.9'),
     ('torus_supplement.tex', r'608 of 626 is 97.1\%, 264 of 626 is 42.2\%, 600 of 626 is 95.8\% and 18 of 626 is 2.9\%'))
fact('600 = 599 + BIOMD 579', (S(r579)[CF] > S(r579)[FL], S(r579)[FL]), (True, 0), ('torus_supplement.tex', 'The count 600 is the count 599 plus BIOMD 579'))
fact('median concentrations for maximum rank (IQR): 626 / 625', (quart([S(r)['rank_abs_conc'] for r in V44.values()]), quart([S(r)['rank_abs_conc'] for r in V45.values()])), ('5 (3--12)', '5 (3--12)'),
     ('torus_supplement.tex', '& 5 (3--12) & 5 (3--12) & 5 (3--12)'))
fact('264-model identity with the dynamic regime: 626 / 625', (st264 == dyn264, surv_f == {f for f, r in V45.items() if Dy(r)[CF] > 0}, surv_r == {f for f, r in V45.items() if Dy(r)[CF] > 0}), (True, True, False),
     ('torus_results.tex', 'are the same 264 models as in the dynamic regime'), ('torus_results.tex', 'It does not hold for the reduced pool'))
fact('BIOMD 1-100: analysed / fluxes lower (626, 625 original, 625 reduced)', (len(b100_44), cnt(b100_44, lambda r: S(r)[CF] > S(r)[FL]), len(b100_45), cnt(b100_45, lambda r: S(r)[CF] > S(r)[FL]), cnt(b100_45, lambda r: S(r)[CF] > S(r)[FLR])), (72, 72, 72, 72, 67),
     ('torus_supplement.tex', 'BIOMD 1--100 (72 analysed): fluxes lower the floor & 72 & 72 & 67'), ('torus_discussion.tex', '(72 of 72, on the original pool)'))
fact('time-dependent models', cnt(V44, lambda r: r['uses_time']), 28, ('torus_results.tex', 'The 28 models with explicitly time-dependent kinetic laws'))
# ---- formal selection statistics
fact('synergy, original pool: 626 / 625', (frac(V44, syn('synergy_pairs')), sum(S(r)['synergy_pairs'] or 0 for r in V44.values()), frac(V45, syn('synergy_pairs')), sum(S(r)['synergy_pairs'] or 0 for r in V45.values())),
     ('104 of 515', 10568, '104 of 515', 10568), ('torus_supplement.tex', 'Synergy pairs present & 104 of 515 & 104 of 515 & 98 of 525'), ('torus_supplement.tex', r'& 10\,568 & 10\,568 & 9693'))
fact('synergy, reduced pool', (frac(V45, syn('synergy_pairs_excl_blocked')), sum(S(r)['synergy_pairs_excl_blocked'] or 0 for r in V45.values())), ('98 of 525', 9693))
fact('synergy on the models evaluated with both pools', (len(both_syn), sum(S(r)['synergy_pairs'] > 0 for r in both_syn), sum(S(r)['synergy_pairs_excl_blocked'] > 0 for r in both_syn),
      cnt(V45, lambda r: S(r)['synergy_pairs'] is None and S(r)['synergy_pairs_excl_blocked'] is not None)), (515, 104, 93, 10),
     ('torus_supplement.tex', 'Ten models pass this limit only with the reduced pool'), ('torus_supplement.tex', 'present in 104 with the original pool and in 93 with the reduced pool'))
fact('stalls with fluxes: 626 / 625 original / 625 reduced', (frac(V44, stalled(SEL)), frac(V45, stalled(SEL)), frac(V45, stalled(SELR))), ('139 of 622', '138 of 621', '127 of 620'),
     ('torus_supplement.tex', 'Myopic greedy rule stalled & 139 of 622 & 138 of 621 & 127 of 620'))
fact('greedy larger than minimum with fluxes', (frac(V44, larger(SEL)), frac(V45, larger(SEL)), frac(V45, larger(SELR))), ('1 of 277', '1 of 277', '2 of 298'),
     ('torus_supplement.tex', 'Greedy larger than the brute-force minimum & 1 of 277 & 1 of 277 & 2 of 298'))
fact('concentration pool: stalls / larger (626; 625)', (frac(V44, stalled('param_selection_conc')), frac(V44, larger('param_selection_conc')), frac(V45, stalled('param_selection_conc')), frac(V45, larger('param_selection_conc'))),
     ('120 of 605', '2 of 441', '119 of 604', '2 of 441'), ('torus_results.tex', 'stalled in 120 of 605 models and was larger than the brute-force minimum in 2 of 441'),
     ('torus_supplement.tex', 'Myopic greedy rule stalled & 120 of 605 & 119 of 604 & 119 of 604'), ('torus_supplement.tex', 'Greedy larger than the brute-force minimum & 2 of 441 & 2 of 441 & 2 of 441'))
fact('dynamic: synergy / stalls / larger (conc, flux)', (frac(V44, lambda r: None if Dy(r)['synergy_pairs'] is None else Dy(r)['synergy_pairs'] > 0), sum(Dy(r)['synergy_pairs'] or 0 for r in V44.values()),
      frac(V44, lambda r: Dy(r)['param_selection_conc']['greedy_stalled'] if Dy(r).get('param_selection_conc') else None),
      frac(V44, lambda r: None if not Dy(r).get('param_selection_conc') or Dy(r)['param_selection_conc'].get('min_size') is None else Dy(r)['param_selection_conc']['greedy_size'] > Dy(r)['param_selection_conc']['min_size']),
      frac(V44, lambda r: None if not Dy(r).get(SEL) or Dy(r)[SEL].get('min_size') is None else Dy(r)[SEL]['greedy_size'] > Dy(r)[SEL]['min_size'])),
     ('5 of 479', 40, '5 of 555', '0 of 493', '0 of 426'), ('torus_results.tex', 'occurred in 5 of 479 models (40 pairs in total)'), ('torus_results.tex', 'in 5 of 555 models'),
     ('torus_results.tex', '(0 of 493 with concentrations, 0 of 426 with fluxes added)'), ('torus_discussion.tex', r'occurred in 1\% of the models in time-course data'))
fact('maximum-rank check at steady state, 626', (cnt(V44, lambda r: S(r)['greedy_checks']), sum(S(r)['greedy_checks'] or 0 for r in V44.values()), cnt(V44, lambda r: S(r)['greedy_eq_bruteforce'] is False)), (613, 1937, 0),
     ('torus_supplement.tex', '613 models and 1937 budgets'))
fact('no reduced-pool selection record', [num(f) for f, r in V45.items() if S(r).get(SEL) and not S(r).get(SELR)], [915], ('torus_supplement.tex', 'because BIOMD 915'))
# ---- BM3: frozen numbers newly quoted in the abstract; post hoc recomputation
fact('BM3 frozen: completed / B2 / extra parameters / models', (B3['done'], f"{B3['b2_equal']} of {B3['b2_models']}", sum(len(e['only_abs']) for e in B3['b2_exceptions']), len(B3['b2_exceptions']), len(B3['contradictions'])),
     (447, '124 of 149', 97, 25, 0), ('torus_main.tex', '447 completed analyses gave no contradiction'), ('torus_main.tex', 'identified the same parameters in 124 of 149 models; full calibration identified 97 additional parameter instances across the other 25 models'),
     ('torus_discussion.tex', '150 small rational models, of which 149 were evaluable'))
fr = B3R['frozen_bm3_same_models']; rd = B3R['reduced']; pa = B3R['paired']
fact('BM3 post hoc: panels frozen / reduced / without panel', (fr['panels'], rd['panels'], [num(x['file']) for x in B3R['no_reduced_panel']]), (621, 620, [915]),
     ('torus_results.tex', '621 have a steady-state panel'), ('torus_results.tex', '620 have one on the reduced pool'), ('torus_results.tex', 'The exception is BIOMD 915'))
fact('BIOMD 915: reactions / blocked', (V45['BIOMD0000000915.xml']['n_reactions'], nb['BIOMD0000000915.xml']), (8, 8), ('torus_results.tex', 'all 8 of its reactions are stoichiometrically blocked'))
fact('BM3 post hoc: A1 / floor = engine / panels with a blocked flux', (rd['A1r_pass'], rd['exact_floor_equals_engine_reduced_floor'], len(rd['panels_with_blocked_flux'])), (620, 620, 0),
     ('torus_results.tex', 'All 620 reduced-pool panels attained the exact floor of the reduced pool (A1), and none contains a blocked flux'))
fact('BM3 post hoc: A2 computed / agreed / equal / non-rational / certificate / unresolved', (a2k['computed'], rd['A2r_models_gT_eq_gODE'], rd['A2r_equal'], a2k['non-rational'], a2k['covered'], a2k['unresolved']), (470, 466, 466, 138, 11, 1),
     ('torus_results.tex', 'computed for 470 models and held in all 466'), ('torus_results.tex', 'for 138 non-rational models, for 11 models settled only by the certified bound and for the unresolved BIOMD 239'))
fact('BM3 post hoc: gap models as in the frozen run', sorted(num(g['file']) for g in rd['gap_models']) == sorted(num(g) for g in fr['gap_models']), True, ('torus_results.tex', 'the result was the same as in the frozen run'))
fact('BM3 post hoc: panels equal / differing / floor higher / equal / lower', (pa['models'] - pa['differing_panels'], pa['differing_panels'], pa['reduced_floor_greater'], pa['reduced_floor_equal'], pa['reduced_floor_smaller']), (475, 145, 108, 37, 0),
     ('torus_results.tex', 'equals the original one in 475 models. In the 145 models where it differs'), ('torus_results.tex', 'higher than that of the original pool in 108 and equal in 37'))
# ---- the owner's sentence and its probe
fact('exploratory extension: larger algebra', len(PROBE['dimF_gt_dimT']), 253, ('torus_results.tex', 'An exploratory extension of the steady-state construction produced a strictly larger algebra in 253 of 626 models. Thus, agreement with the equation-wise covariance comparator does not establish completeness for equilibrium-preserving scalings. The extension was not adopted in the reported method.'),
     ('torus_discussion.tex', 'strictly larger algebra in 253 of 626 models'))
# ---- timing attribution (original census)
sec = [r['seconds'] for r in V44.values()]
fact('original census: median / max seconds / hours', (round(statistics.median(sec), 1), round(max(sec)), round(sum(sec) / 3600, 2)), (1.3, 189, 0.55), ('torus_results.tex', 'In the original census (version 4.3), the median run time per model'))

# ---- record hashes printed in the supplement
HASH = [('CA-1 v1.0', P(RV, 'TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md'), '4620fff1e70fc4115becec4a0c54694d8ce35c931660f4a6643a91d441c7ea9b'),
        ('engine v4.5', P('biomodels_torus_v4_5.py'), '7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52'),
        ('v4.5 records', P('lie/runs/ebi_user_full_v45/torus_results.jsonl'), '502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be'),
        ('acceptance evaluation', P('tests_v4_5/acceptance/acceptance_R1_R4.json'), 'cb4e151be1059ccb00c171ef6bf9f5c33a0f70afc74c5c370950fb655026e0a2'),
        ('census v0.2 R3 spec', P(RV, 'exact_census_v0_2/EXACT_CENSUS_v0_2_R3_SPEC.md'), 'b7f11f0717d8f6ac3ec47b81da58d7495e7ae8e97571aeeb2a9229125f269347'),
        ('census v0.2 R3 results', P(RV, 'exact_census_v0_2/run/exact_census_v0_2_r3_results.jsonl'), '9bba3d03c3185dc08d02c9f1e91e419ffa457984a1ba147aefcbe8b163a82caf'),
        ('census v0.2 reduced spec', P(RV, 'exact_census_v0_2/EXACT_CENSUS_v0_2_REDUCED_SPEC.md'), '62016e0962179f2e563588247325b3450490982be595cd6af51779553b298728'),
        ('census v0.2 reduced results', P(RV, 'exact_census_v0_2/run_reduced/exact_census_v0_2_reduced.jsonl'), '9ab912ba5d96ee1c4b02054dd46c8838cffb1756c60c07dfabeeabf75c068a5e'),
        ('BM3 Part A reduced protocol', P(RV, 'bm3_partA_reduced/BM3_PARTA_REDUCED_POSTHOC_SPEC.md'), '766cb490a04758f7ed2db514b3642e6b2e19a39f07ec03f1884cc44b2f9f7cf5'),
        ('BM3 Part A reduced results', P(RV, 'bm3_partA_reduced/run/bm3_A_reduced.jsonl'), 'd83ddfb331734671fadbc7a564ba73d37481c8f2a489f6812e1adc7cecc4f288')]
for name, path, h in HASH:
    fact('sha256 ' + name, sha(path) if os.path.exists(path) else 'FILE MISSING', h, ('torus_supplement.tex', h))
fact('probe note / per-model output hash prefixes', (sha(P(RV, 'TORUS_REVIEW_CHECK_2026-12-11.md'))[:8], sha(P(RV, 'census_probe.jsonl'))[:8]), ('d7ed7ace', 'fdac33d3'),
     ('torus_supplement.tex', r'\texttt{d7ed7ace\ldots}'), ('torus_supplement.tex', r'\texttt{fdac33d3\ldots}'))

# ---- patch 12: wording that must be present
PRESENT = [('Proposition 2, the owner\'s two sentences', 'torus_methods.tex', 'For a fixed panel, its formal rank is an upper bound on its observational rank. A panel attaining maximum formal rank need not attain maximum observational rank.'),
           ('Tanburn et al. cited in Sect. 7.2', 'torus_discussion.tex', r'Tanburn et al.~\cite{tanburn2025}'), ('Tanburn et al. cited in Sect. 2.4', 'torus_methods.tex', r'Tanburn et al.~\cite{tanburn2025} state explicitly, for rational ODE systems and with a worked example'),
           ('Meinsma cited in Sect. 2.4 with section and example', 'torus_methods.tex', r'Meinsma~\cite[Sect.~5 and Example~5.5]{meinsma2019}'),
           ('Meinsma bibliography entry', 'torus_references.bib', '@article{meinsma2019,'), ('Meinsma DOI', 'torus_references.bib', 'doi = {10.1137/16M1107127}'),
           ('empirical contribution, no priority claim (2.4)', 'torus_methods.tex', 'no priority over earlier repository-scale studies is claimed'),
           ('empirical contribution, no priority claim (7.2)', 'torus_discussion.tex', 'claim no priority over earlier repository-scale studies'),
           ('bibliography entry', 'torus_references.bib', '@misc{tanburn2025,'), ('arXiv identifier in the entry', 'torus_references.bib', 'howpublished = {arXiv:2512.13455}'),
           ('desr release in Sect. 7.2 as in the bibliography', 'torus_discussion.tex', 'version 0.1 of that library (commit cbebb5db, 2018)'), ('desr bibliography note', 'torus_references.bib', 'Version 0.1, commit cbebb5db'),
           ('BIOMD 579 facts kept', 'torus_methods.tex', 'absent from both sides of every such comparison. In an exploratory run')]

# ---- text that must be absent after the patch
ABSENT = [('abstract 96% claim', 'torus_main.tex', r'fluxes lowered the residual in 96\%'), ('88.5% anywhere', None, '88.5'), ('"exact measurement prioritisation"', None, 'exact measurement prioritisation'),
          ('"exact measurement selection" in the title', 'torus_main.tex', 'and exact measurement selection'), ('"There was no amendment"', 'torus_methods.tex', 'There was no amendment'),
          ('Discussion 96%', 'torus_discussion.tex', r'96\%'), ('Discussion 20% synergy', 'torus_discussion.tex', r'20\% of steady-state models'), ('"unless fluxes are measured"', None, 'unless fluxes are'),
          ('Table 3 steady 600 (95.8%)', 'torus_results.tex', r'600 (95.8\%)'), ('Table 3 steady 18 (2.9%)', 'torus_results.tex', r'18 (2.9\%)'), ('"common at steady state"', 'torus_results.tex', 'common at steady state'),
          ('"greedy selection exact at every cardinality budget" unscoped', 'torus_intro.tex', 'makes greedy selection exact at every cardinality budget'),
          ('"This omission is not neutral"', None, 'omission is not neutral'), ('"gives no bound on the rank"', None, 'gives no bound on the rank'), ('"at least 323"', 'torus_results.tex', 'at least 323'),
          (r'"\geq" in the census table', 'torus_results.tex', r'$\geq'), ('"97 more in the other 25"', 'torus_main.tex', '97 more in the other 25')]

ok = bad = 0
for name, got, exp, phrases in F:
    good = got == exp
    miss = [ph for f, ph in phrases if norm(ph) not in (TEX[f] if f else ALL)]
    st = 'OK  ' if good and not miss else 'FAIL'
    ok += st == 'OK  '; bad += st == 'FAIL'
    print(f'{st} {name}: {got}' + ('' if good else f'   EXPECTED {exp}'))
    for ph in miss: print(f'       phrase not found: {ph}')
for name, f, ph in PRESENT:
    present = norm(ph) in TEX[f]
    ok += present; bad += not present
    print(f'{"OK  " if present else "FAIL"} present: {name}')
for name, f, ph in ABSENT:
    present = norm(ph) in (TEX[f] if f else ALL)
    ok += not present; bad += present
    print(f'{"FAIL" if present else "OK  "} absent: {name}')
ab = re.search(r'\\abstract\{(.*?)\} \\keywords', TEX['torus_main.tex']).group(1)
t = re.sub(r'\\[a-zA-Z]+', '', ab.replace('\\%', '%').replace('\\ ', ' '))
nw = len(t.split()); good = nw <= 242; ok += good; bad += not good
print(f'{"OK  " if good else "FAIL"} abstract length: {nw} words (limit 242)')
print(f'\n{ok} checks passed, {bad} failed')
sys.exit(1 if bad else 0)
