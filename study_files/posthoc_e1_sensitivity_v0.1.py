"""posthoc_e1_sensitivity_v0.1 -- reproduce the Section 4.5 benchmark-sensitivity and loss-excess figures.

Post hoc, aggregate-only. Reads two saved result files, checks their SHA-256 before parsing, and writes one JSON record
with exclusive create (never overwrites). No participant-level file is read and nothing is refitted.

Inputs (names may be given as paths):
  NHANES_FA_ADJACENT_CYCLE_H_RESULT.json   -- frozen 2013-14 aggregate result (E1 estimate, SE, interval, E3 contrasts)
  development result                       -- the frozen 2011-12 result or its labelled redacted copy; only the
                                              recorded development estimate and design SE are used

Reproduces, as reported in Section 4.5 and the Discussion of the manuscript:
  1. benchmark-fraction cutoff with the development estimate treated as fixed (exceeded for fractions strictly below);
  2. an approximate cutoff propagating both reported standard errors with a 15-df t multiplier;
  3. the strict total-SE threshold holding gain, benchmark and the 15-df t rule fixed;
  4. loss-excess bounds of each fixed choice over the best of its nine evaluated candidates: one-sided limits at
     familywise level 0.05, Bonferroni over all 40 fixed-choice-versus-alternative contrasts, clipped at zero.
All quantities are conditional on the fitted predictions and omit refitting variability.

Usage: python3 -I -B posthoc_e1_sensitivity_v0.1.py <H_result.json> <development_result.json> <out.json>
"""

import hashlib
import json
import platform
import sys

import scipy
from scipy import optimize, stats

H_SHA = 'e850cfbf0b52e1fd0d2cb48295f73b09ad0696bd3733a2f1bc4cfe933b67d4b3'
DEV_SHA = {
    'f7f9f5cad1c25edcd9e395ae4198b5997880d80c58552fee4aa77b91121c2101': 'original frozen development result',
    'de017cba8489943e5fcd2275a087d76c20e8218da3a657f07209d6f2479e94aa': 'labelled redacted development result',
}
FAMILY = 40
ALPHA = 0.05


def load(path, allowed):
    with open(path, 'rb') as handle:
        data = handle.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest not in allowed:
        raise SystemExit(f'{path}: unexpected SHA-256 {digest}')
    return json.loads(data), digest


def main(argv):
    h, h_sha = load(argv[1], {H_SHA})
    dev, dev_sha = load(argv[2], DEV_SHA)
    est, se, ci = h['E1']['estimate'], h['E1']['se'], h['E1']['ci95']
    benchmark, df = h['E1']['benchmark'], h['design']['df']
    dev_est = dev['inference']['sq']['delta_g1_base']
    dev_se = dev['inference']['sq']['se_g1_base']
    t975 = stats.t.ppf(0.975, df)
    if abs(0.75 * dev_est - benchmark) > 1e-15:
        raise SystemExit('benchmark is not 75% of the recorded development estimate')

    fixed_cutoff = ci[0] / dev_est

    def gap(f):
        return est - t975 * (se ** 2 + (f * dev_se) ** 2) ** 0.5 - f * dev_est
    propagated_cutoff = optimize.brentq(gap, 0.5, 1.5, xtol=1e-14)

    se_threshold = (est - benchmark) / t975

    t_family = stats.t.ppf(1 - ALPHA / FAMILY, df)
    blocks = []
    n_contrasts = 0
    for block in h['E3']['blocks']:
        rows = block['winner_vs_others']
        n_contrasts += len(rows)
        limits = [max(0.0, -r['estimate'] + t_family * r['se']) for r in rows]
        nearest = min(rows, key=lambda r: r['estimate'])
        blocks.append({'block': block['block'], 'fixed_choice': rows[0]['higher_rank'],
                       'loss_excess_upper_limit_fraction_base_loss': max(limits),
                       'smallest_margin': {'alternative': nearest['lower_rank'], 'estimate': nearest['estimate'],
                                           'se': nearest['se']}})
    if n_contrasts != FAMILY:
        raise SystemExit(f'expected {FAMILY} fixed-choice contrasts, found {n_contrasts}')

    out = {
        'record': 'POSTHOC_E1_SENSITIVITY', 'version': '0.1.0', 'status': 'POST_HOC_AGGREGATE_REPRODUCTION',
        'inputs': {'H_result_sha256': h_sha, 'development_result_sha256': dev_sha,
                   'development_result_kind': DEV_SHA[dev_sha]},
        'software': {'python': platform.python_version(), 'scipy': scipy.__version__},
        'E1': {'estimate': est, 'se': se, 'ci95': ci, 'benchmark': benchmark, 'df': df, 't975': t975,
               'development_estimate': dev_est, 'development_se': dev_se},
        'benchmark_fraction_cutoff_fixed_reference': fixed_cutoff,
        'benchmark_fraction_cutoff_propagated_se_approximate': propagated_cutoff,
        'strict_total_se_threshold': se_threshold,
        'loss_excess': {'family_size': FAMILY, 'familywise_one_sided_alpha': ALPHA, 't_critical': t_family,
                        'blocks': blocks},
        'scope': 'Post hoc; conditional on the fitted predictions; omits refitting and fold-assignment variability; '
                 'does not justify the 75% benchmark on assay-relevance grounds; a zero clipped limit is not '
                 'certainty that population regret is zero.',
    }
    with open(argv[3], 'x', encoding='ascii') as handle:
        handle.write(json.dumps(out, ensure_ascii=True, indent=1) + '\n')
    summary = {'fixed_cutoff': round(fixed_cutoff, 4), 'propagated_cutoff': round(propagated_cutoff, 4),
               'se_threshold_pp': round(100 * se_threshold, 4),
               'loss_excess_pp': [round(100 * b['loss_excess_upper_limit_fraction_base_loss'], 2) for b in blocks],
               'smallest_margin_pp': [round(100 * b['smallest_margin']['estimate'], 2) for b in blocks]}
    print(json.dumps(summary))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
