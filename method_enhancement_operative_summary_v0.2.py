#!/usr/bin/env python3
"""Post hoc summary of existing population-audit rows and frozen aggregates only.

No covariance construction, sampling, participant-file access or study rerun.
Usage: python3 -I -B method_enhancement_operative_summary_v0.2.py --project . --out NEW.json
"""
import argparse, hashlib, json, math
from pathlib import Path
from scipy.optimize import brentq
from scipy.stats import norm

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();root=a.project.resolve()
    if a.out.exists(): raise SystemExit('Refusing to overwrite existing output')
    paths=['METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json','METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.md',
        'method_enhancement_population_audit_v0.1.py','g1r_out/g1r_result.json','g1r_run.py']
    before={p:sha(root/p) for p in paths}
    audit=json.loads((root/paths[0]).read_text());saved=json.loads((root/paths[3]).read_text())
    assert before['g1r_run.py']==audit['inputs_sha256']['g1r_run.py']
    assert before['g1r_out/g1r_result.json']==audit['inputs_sha256']['g1r_out/g1r_result.json']
    rows=audit['g1r']['rows'];conditions={c['idx']:c for c in saved['conditions']}
    assert len(rows)==len(conditions)==360
    for r in rows:
        c=conditions[r['idx']]
        for arm in ('A0','A2','A2p','A3'):
            assert abs(r['saved_'+arm+'_mean_regret']-c['arms'][arm]['mean_regret'])<1e-14
    summaries=[]
    for n in (102,410,820,1640,3280):
        rs=[r for r in rows if r['n_train']==n]
        # Gaussian optimum is recorded in the frozen result, not assumed by label.
        flipped=[r for r in rs if r['operative_pick']!=conditions[r['idx']]['jstar']]
        regular=[r for r in rs if r['operative_pick']==conditions[r['idx']]['jstar']]
        entry=dict(n_train=n,alpha=max(.05,60/(60+n)),n_conditions=len(rs),
            n_operative_population_flips=len(flipped),n_nonflips=len(regular),groups={})
        for label,subset in [('flipped',flipped),('nonflipped',regular)]:
            entry['groups'][label]=dict(n_conditions=len(subset))
            for arm in ('A2p','A2'):
                gains=[r['saved_A0_mean_regret']-r['saved_'+arm+'_mean_regret'] for r in subset]
                entry['groups'][label][arm]=dict(mean_recovery=sum(gains)/len(gains),
                    signed_recovery_sum=sum(gains))
        for arm in ('A2p','A2'):
            full=sum(r['saved_A0_mean_regret']-r['saved_'+arm+'_mean_regret'] for r in rs)
            entry[arm+'_flipped_share_of_signed_recovery']=entry['groups']['flipped'][arm]['signed_recovery_sum']/full
        summaries.append(entry)
    assert [r['n_operative_population_flips'] for r in summaries]==[38,24,20,16,19]
    c=conditions[110];d1=next(r for r in rows if r['idx']==110)
    secondary=c['secondary']['A2p_vs_A2_tuning_effect']['plain']
    assert abs(secondary['mean']-(c['arms']['A2']['mean_regret']-c['arms']['A2p']['mean_regret']))<1e-14
    z=float(brentq(lambda z:norm.sf(z)-z*norm.pdf(z),0,4))
    result=dict(version='0.2.0',status='post hoc, descriptive; existing population rows and frozen aggregate records only',
        inputs_sha256=before,groups_defined_by='operative population argmax differs from frozen Gaussian jstar',
        summary_by_training_size=summaries,
        D1=dict(population=d1,arms=c['arms'],contrast_mean_rA2_minus_rA2p=secondary,
            note='Positive difference favours A2p; closeness is not equality or an equivalence result'),
        normal_decision_constant=dict(definition='max_{z>=0} z Phi(-z)',maximiser=z,value=float(z*norm.sf(z)),
            source='https://arxiv.org/pdf/2403.01386',location='Lemma 2.2 and supplement equations S41-S44',
            distinction='Not the 1/(4 sqrt(2)) Pinsker/KL constant; transfer requires matching loss and information scaling'),
        source_files_unchanged=all(sha(root/p)==h for p,h in before.items()))
    assert result['source_files_unchanged']
    with a.out.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(dict(counts=[r['n_operative_population_flips'] for r in summaries],
        D1_secondary=secondary,normal_decision_constant=result['normal_decision_constant'],unchanged=True),indent=2))

if __name__=='__main__': main()
