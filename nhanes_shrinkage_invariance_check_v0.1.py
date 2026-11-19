#!/usr/bin/env python3
"""Saved-aggregate check only. No participant files, model fitting or study commands.

Usage: python3 -I -B nhanes_shrinkage_invariance_check_v0.1.py --project . --out NEW.json
Checks the reported three joint-shrinkage settings and separately zero conditioning ridge.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();r=a.project.resolve()
    if a.out.exists():raise SystemExit('Refusing to overwrite existing output')
    sources=['nhanes_fa_stab_out/dev_fit.json','nhanes_fa_blocks_v0.4.json','nhanes_shrinkage_invariance.py',
        'nhanes_fa_stability.py','nhanes_fa/frozen/p5_gate3a.py']
    before={p:sha(r/p) for p in sources}
    assert before['nhanes_fa/frozen/p5_gate3a.py']=='4600e2f3e3bb652affadcc6f6935380d8b9a77a4237e7cb306f056f849478130'
    fit=json.loads((r/sources[0]).read_text());blocks=json.loads((r/sources[1]).read_text())['blocks']
    assert sha(r/sources[1])==fit['inputs']['blocks']
    names=fit['allvars'];cov=np.array(fit['cov_ddof1']);n=fit['n_eligible'];ix={v:i for i,v in enumerate(names)}
    assert n==1725 and cov.shape==(29,29) and np.isfinite(cov).all()
    assert fit['recorded_picks_match'] and fit['dev_C']==0
    rows=[];worst=0.
    for k,b in enumerate(blocks):
        idx=[ix[v] for v in b['O']+b['T']+b['P']];S=cov[np.ix_(idx,idx)]
        sd=np.sqrt(S.diagonal());S=S/np.outer(sd,sd);p=len(b['O']);t=len(b['T']);d=len(idx)
        nofloor=d/(d+n);alph=max(.05,nofloor)
        settings={}
        for label,alpha,epsilon in [('frozen',alph,1e-6),('no_floor',nofloor,1e-6),
            ('zero_joint_shrinkage',0.,1e-6),('zero_joint_shrinkage_and_zero_ridge',0.,0.)]:
            U=(1-alpha)*S+alpha*np.trace(S)/d*np.eye(d)
            Q=np.linalg.solve(U[:p,:p]+epsilon*np.eye(p),U[:p,p+t:])
            C=U[p:p+t,p+t:]-U[p:p+t,:p]@Q
            v=np.diag(U[p+t:,p+t:]-U[p+t:,:p]@Q)
            assert v.min()>1e-12
            scores=(C*C).sum(axis=0)/v
            order=sorted(range(len(scores)),key=lambda j:(-scores[j],j));winner=order[0]
            settings[label]=dict(alpha=alpha,epsilon=epsilon,pick=winner,pick_name=b['P'][winner],
                runner_up=b['P'][order[1]],relative_top_two_gap=float(1-scores[order[1]]/scores[winner]),
                candidate_names=b['P'],scores=scores.tolist(),ranking=[b['P'][j] for j in order],
                minimum_unclipped_residual_variance=float(v.min()))
        saved=np.asarray(fit['full_fit_scores'][k]);fresh=np.asarray(settings['frozen']['scores'])
        error=float(np.max(np.abs(fresh-saved)/np.maximum(np.abs(saved),1e-300)));worst=max(worst,error)
        assert error<1e-12
        assert all(q['pick']==fit['full_fit_picks'][k] for q in settings.values())
        assert all(j==fit['full_fit_picks'][k] for j in fit['dev_cycle_picks'][k])
        rows.append(dict(block=k+1,n_full_development=n,d=d,settings=settings,
            frozen_scores_max_relative_difference=error,
            reported_three_setting_winners_identical=True,
            all_four_setting_winners_identical=True,
            reported_three_full_rankings_identical=len({tuple(settings[x]['ranking']) for x in ['frozen','no_floor','zero_joint_shrinkage']})==1))
    result=dict(version='0.1.0',label='post hoc; saved 2011-12 covariance only; no participant data or new evaluation',
        inputs_sha256=before,n_eligible=n,full_sample_nofloor_alpha=29/(29+n),
        development_outer_training_size=1380,development_outer_nofloor_alpha=29/(29+1380),
        floor_active_at_full_and_outer_training_sizes=True,
        max_frozen_score_relative_difference=worst,blocks=rows,
        scope='Four stated parameter settings on one full-development covariance; no inference about all alpha, resampled fits or counterfactual 2013-14 choices',
        source_files_unchanged=all(sha(r/p)==h for p,h in before.items()))
    assert result['source_files_unchanged']
    with a.out.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(dict(max_frozen_score_relative_difference=worst,
        picks=[b['settings']['frozen']['pick_name'] for b in rows],
        zero_joint_shrinkage_gaps=[b['settings']['zero_joint_shrinkage']['relative_top_two_gap'] for b in rows],
        all_four_setting_winners_identical=True,source_files_unchanged=True),indent=2))

if __name__=='__main__':main()
