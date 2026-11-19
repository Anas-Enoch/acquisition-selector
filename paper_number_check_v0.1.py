#!/usr/bin/env python3
"""paper_number_check_v0.1 -- recompute the manuscript's headline numbers from the saved aggregate outputs.

Post hoc and read-only. Reads only saved result files in this package; it fits nothing, samples nothing and opens no
participant-level or NHANES file. Each line prints the value as printed in the manuscript (v1.12), the value
recomputed here at the same rounding, the source file, and OK or MISMATCH. Exit status 0 only if every line is OK.

Usage: python3 -I -B paper_number_check_v0.1.py [ROOT]      (ROOT defaults to the directory of this script)
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
rows, bad = [], 0


def load(p):
    return json.loads((ROOT / p).read_text())


def check(section, what, printed, value, source):
    global bad
    ok = printed == value
    bad += not ok
    rows.append((section, what, printed, value, source, 'OK' if ok else 'MISMATCH'))


pct = lambda x, d=1: f'{100 * x:.{d}f}%'

# ---- 3.1 NOVA-D -------------------------------------------------------------------------------------------------
nd = load('nova_d_out/nova_d_result.json')
cond = {r['idx']: r for r in nd['conditions']}
for idx, lab in ((31, 'primary'), (43, 'positive control')):
    a = cond[idx]['arms']['NOVA-S']
    check('3.1/Table 1', f'NOVA-D {lab}: NOVA-S departures per fold decision', '0', f"{cond[idx]['p_dep'] * 500:.0f}",
          'nova_d_out/nova_d_result.json')
    check('3.1/Table 1', f'NOVA-D {lab}: rho and its one-sided 95% lower bound', '0, 0',
          f"{a['rho']:.0f}, {a['rho_lcb95']:.0f}", 'nova_d_out/nova_d_result.json')
check('3.1', 'near-tie screens with a qualifying improvement', '0', str(len(nd['decisions']['near_tie_effective_conditions'])),
      'nova_d_out/nova_d_result.json')
below = sum(v['ci95'][1] < 0 for r in nd['conditions'] for v in r['paired_screen_gain'].values())
check('3.1', 'condition-threshold comparisons with paired interval wholly below zero', '18', str(below),
      'nova_d_out/nova_d_result.json')
recs = [json.loads(l) for l in (ROOT / 'nova_d_out/replicates.jsonl').read_text().splitlines() if l.strip()]
for idx, printed in ((31, ('75', '1.19', '45.4%', '59.6%')), (43, ('83', '1.03', '52.0%', '67.4%'))):
    rs = [r for r in recs if r['idx'] == idx]
    picks = [(p, r['jstar'], t) for r in rs for p, t in zip(r['picks'], r['t'])]
    dis = [t for p, _, t in picks if p['NOVA-V'] != p['G1']]
    n = len(picks)
    vals = (str(len(dis)), f'{max(dis):.2f}', pct(sum(p['NOVA-V'] == j for p, j, _ in picks) / n),
            pct(sum(p['G1'] == j for p, j, _ in picks) / n))
    for w, a, b in zip(('NOVA-V disagreements with G1 (of 500)', 'largest paired statistic among disagreements',
                        'NOVA-V optimum-pick rate', 'G1 optimum-pick rate'), printed, vals):
        check('3.1', f'condition {idx}: {w}', a, b, 'nova_d_out/replicates.jsonl')
ex = load('nova_d_out/exact_ordering_alpha_n.json')['summary']
check('3.1', 'population winner changes at operative shrinkage (of 72)', '27', str(ex['n_flips_at_alpha_n']),
      'nova_d_out/exact_ordering_alpha_n.json')
check('3.1', 'changes with 2% / 20% top-two gap (of 36 each)', '24 / 3',
      f"{ex['flips_at_alpha_n_by_gamma_rel']['0.02']} / {ex['flips_at_alpha_n_by_gamma_rel']['0.2']}",
      'nova_d_out/exact_ordering_alpha_n.json')
check('3.1', 'designated-condition population score gaps', '3.2%, 4.1%',
      f"{pct(ex['primary_31']['top2_relgap'])}, {pct(ex['positive_control_43']['top2_relgap'])}",
      'nova_d_out/exact_ordering_alpha_n.json')

# ---- 3.2 G1-R ---------------------------------------------------------------------------------------------------
g = load('g1r_out/g1r_result.json')
gc = {r['idx']: r for r in g['conditions']}
d1, d2 = gc[g['freeze']['D1'][0]], gc[g['freeze']['D2'][0]]
q1, q2 = d1['contrasts_vs_A0']['A2']['Q1'], d2['contrasts_vs_A0']['A2']['Q2']
f6 = lambda x: f'{x:.6f}'
check('Table 1', 'D1 mean, lower bound, interval of 0.9 r0 - r2', '0.000984, 0.000888, [0.000871, 0.001125]',
      f"{f6(q1['mean'])}, {f6(q1['lcb95'])}, [{f6(q1['ci95'][0])}, {f6(q1['ci95'][1])}]", 'g1r_out/g1r_result.json')
check('Table 1', 'D2 mean, lower bound, interval of 1.1 r0 - r2', '-0.000174, -0.000408, [-0.000456, 0.000102]',
      f"{f6(q2['mean'])}, {f6(q2['lcb95'])}, [{f6(q2['ci95'][0])}, {f6(q2['ci95'][1])}]", 'g1r_out/g1r_result.json')
check('3.2', 'D1 optimum hit rate A0 -> A2', '17.8% -> 56.8%',
      f"{pct(d1['arms']['A0']['p_optimal'])} -> {pct(d1['arms']['A2']['p_optimal'])}", 'g1r_out/g1r_result.json')
check('3.2', 'D1 mean regret A0 -> A2', '0.002574 -> 0.001332',
      f"{f6(d1['arms']['A0']['mean_regret'])} -> {f6(d1['arms']['A2']['mean_regret'])}", 'g1r_out/g1r_result.json')
check('3.2', 'D2 optimal-pick frequency A0 / A2', '96.8% / 95.9%',
      f"{pct(d2['arms']['A0']['p_optimal'])} / {pct(d2['arms']['A2']['p_optimal'])}", 'g1r_out/g1r_result.json')
A_g1 = d1['A'] - d1['arms']['A0']['mean_regret']
bar = 0.10 * A_g1 * (1 - A_g1)
check('3.2', 'D1 analogous bar; A0 regret and A2 gain as share of it', '0.01257, 20.5%, 9.9%',
      f"{bar:.5f}, {pct(d1['arms']['A0']['mean_regret'] / bar)}, "
      f"{pct((d1['arms']['A0']['mean_regret'] - d1['arms']['A2']['mean_regret']) / bar)}", 'g1r_out/g1r_result.json')

TABLE2 = {  # (gap, hetero): printed Table 2 row
    (0.02, 0): '0.241 0.054 4 34/26/0 32/19(60) 0/0 0.09', (0.02, 1): '0.266 0.083 7 36/24/0 34/17(56) 3/0 0.25',
    (0.05, 0): '0.347 0.093 7 37/23/0 34/20(58) 1/0 0.38', (0.05, 1): '0.399 0.140 11 36/24/0 35/18(55) 1/0 0.24',
    (0.20, 0): '0.323 0.101 10 31/15/14 20/9(32) 1/0 0.37', (0.20, 1): '0.617 0.401 18 38/12/10 22/4(27) 11/0 0.88',
    'all': '0.365 0.145 57 212/124/24 177/87(288) 17/0 0.88'}


def table2_row(rs):
    r0 = np.array([r['arms']['A0']['mean_regret'] for r in rs]); r2 = np.array([r['arms']['A2']['mean_regret'] for r in rs])
    ag = np.array([r['A'] for r in rs]) - r0; bar_ = 0.10 * ag * (1 - ag); rec = r0 - r2
    ass = [r['contrasts_vs_A0']['A2'] for r in rs if r['contrasts_vs_A0']['A2']['assessable']]
    up = sum(c['plain']['ci95'][0] > 0 for c in ass); dn = sum(c['plain']['ci95'][1] < 0 for c in ass)
    return (f'{100 * r0.mean():.3f} {100 * rec.mean():.3f} {int((r0 >= bar_).sum())} '
            f'{int((rec > 0).sum())}/{int((rec < 0).sum())}/{int((rec == 0).sum())} {up}/{dn}({len(ass)}) '
            f'{int((rec >= bar_).sum())}/{int((-rec >= bar_).sum())} {max(0.0, float((-rec / bar_).max())):.2f}')


for key, printed in TABLE2.items():
    rs = g['conditions'] if key == 'all' else [r for r in g['conditions'] if (r['gamma'], r['hetero']) == key]
    check('Table 2', f'cell {key}', printed, table2_row(rs), 'g1r_out/g1r_result.json')

# ---- 4.1 Paper IV, 4.2 archive and development ------------------------------------------------------------------
p4 = load('p4e_scale_sensitivity.json')['reproduced_primary']
check('4.1', 'G1 minus RIG mean; RIG/G1 favoured counts; zeros', '0.0193; 51/38; 97',
      f"{p4['mean']:.4f}; {p4['positive']}/{p4['negative']}; {p4['zero']}", 'p4e_scale_sensitivity.json')
ga = load('gate3a_out/gate3a_summary.json')['g1_fold_vs_full_design_agreement']
check('4.2', 'Gate 3A refit agreement', '3,376 of 4,760', f'{ga[0]:,} of {ga[1]:,}', 'gate3a_out/gate3a_summary.json')
dv = load('nhanes_fa_out/FAS_G_development_v04_result.json')['inference']
check('4.2', '2011-12 eligible; G1 gain; one-sided 97.5% lower bound', '1725; 15.8%; 13.1%',
      f"{dv['n_eligible']}; {pct(dv['sq']['delta_g1_base'])}; {pct(dv['sq']['lower_97.5_g1_base'])}",
      'nhanes_fa_out/FAS_G_development_v04_result.json')

# ---- 4.4 NHANES 2013-14 -----------------------------------------------------------------------------------------
h = load('NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
e = h['E1']
check('4.4', 'E1 gain [95% CI]; benchmark; verdict', '18.64% [16.51%, 20.77%]; 11.83%; exceeded',
      f"{pct(e['estimate'], 2)} [{pct(e['ci95'][0], 2)}, {pct(e['ci95'][1], 2)}]; {pct(e['benchmark'], 2)}; {e['class']}",
      'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
d = h['design']
check('4.4', 'eligible; PSUs; strata; df; design SE', '2035; 30; 15; 15; 1.00 pp',
      f"{d['eligible']}; {d['domain_psus']}; {d['domain_strata']}; {d['df']}; {100 * e['se']:.2f} pp",
      'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
b = h['bounded_loss_sensitivity']
check('4.4', 'bounded-loss gain [95% CI]', '18.51% [16.63%, 20.39%]',
      f"{pct(b['estimate'], 2)} [{pct(b['ci95'][0], 2)}, {pct(b['ci95'][1], 2)}]", 'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
check('4.4', 'benchmark = 0.75 x development G1 gain', f"{0.75 * dv['sq']['delta_g1_base']!r}", repr(e['benchmark']),
      'both result files')
TABLE4 = ['LBXTSA 24.7% 19.3%-30.0% 0.78', 'LBXEPA 15.3% 8.5%-22.2% 0.67', 'LBXDTA 18.1% 15.5%-20.6% 0.80',
          'LBXEPA 17.9% 12.7%-23.2% 0.92', 'LBXDTA 15.8% 13.9%-17.7% 0.88']
for pb, eb, printed in zip(h['per_block_squared_gain'], h['E2']['blocks'], TABLE4):
    check('Table 4', f"block {pb['block']}", printed,
          f"{pb['choice']} {pct(pb['estimate'])} {pct(pb['ci95'][0])}-{pct(pb['ci95'][1])} {eb['spearman']:.2f}",
          'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
e2 = h['E2']
check('4.4', 'E2 mean Spearman; percentile range', '0.81; 0.74-0.84',
      f"{e2['mean_within_block_spearman']:.2f}; {e2['conditional_percentile_range'][0]:.2f}-{e2['conditional_percentile_range'][1]:.2f}",
      'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
win = [c for blk in h['E3']['blocks'] for c in blk['winner_vs_others']]
adj = [c for blk in h['E3']['blocks'] for c in blk['adjacent']]
check('4.4', 'leader-vs-alternative intervals above zero (of 40)', '39', str(sum(c['ci95'][0] > 0 for c in win)),
      'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
check('4.4', 'adjacent-rank intervals above / including / below zero', '14 / 22 / 4',
      f"{sum(c['ci95'][0] > 0 for c in adj)} / {sum(c['ci95'][0] <= 0 <= c['ci95'][1] for c in adj)} / "
      f"{sum(c['ci95'][1] < 0 for c in adj)}", 'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
margins = [min(c['estimate'] for c in blk['winner_vs_others']) for blk in h['E3']['blocks']]
check('4.4', 'smallest fixed-choice margins (pp of block base loss)', '6.7, 5.6, 6.2, 7.9, 5.0',
      ', '.join(f'{100 * m:.1f}' for m in margins), 'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')
check('4.4', 'within-block refit disagreements (of 50 pairs)', '0', str(h['observed_refit_disagreement']['total']),
      'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json')

# ---- 4.5 post hoc -----------------------------------------------------------------------------------------------
ps = load('POSTHOC_E1_SENSITIVITY_v0.1.json')
check('4.5', 'benchmark-fraction cutoffs (fixed; propagated)', '1.047; 0.969',
      f"{ps['benchmark_fraction_cutoff_fixed_reference']:.3f}; {ps['benchmark_fraction_cutoff_propagated_se_approximate']:.3f}",
      'POSTHOC_E1_SENSITIVITY_v0.1.json')
check('4.5', 'loss-excess upper limits (pp)', '0, 4.27, 1.51, 4.21, 0',
      ', '.join(f"{100 * b_['loss_excess_upper_limit_fraction_base_loss']:.2f}".rstrip('0').rstrip('.') if
                b_['loss_excess_upper_limit_fraction_base_loss'] else '0' for b_ in ps['loss_excess']['blocks']),
      'POSTHOC_E1_SENSITIVITY_v0.1.json')

w = max(len(r[1]) for r in rows)
for r in rows:
    print(f'{r[5]:8} {r[0]:12} {r[1]:<{w}}  printed: {r[2]}  |  recomputed: {r[3]}  [{r[4]}]')
print(f'\n{len(rows)} checks, {bad} mismatches')
sys.exit(1 if bad else 0)
