#!/usr/bin/env python3
"""Post hoc population/aggregate audit. Never samples or opens participant data.

Usage: python3 -I -B audit_method_enhancements_v01.py --project ROOT --out NEW.json
Imports frozen structure definitions only. Does not invoke study commands.
All new outputs require a previously absent path. No frozen output is written.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import t

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def parts(S, p, k, ridge):
    A=S[:p,:p]; B=S[p:p+k,:p]; E=S[:p,p+k:]
    J=np.linalg.solve(A+ridge*np.eye(p),E)
    C=S[p:p+k,p+k:]-B@J
    v=np.diag(S[p+k:,p+k:]-E.T@J)
    return C,v,J

def exact_scores(S,p,k,a,eps=1e-6):
    mu=float(np.trace(S)/len(S))
    Sa=(1-a)*S+a*mu*np.eye(len(S))
    C,v,_=parts(Sa,p,k,eps)
    assert np.min(v)>1e-12
    return (C*C).sum(axis=0)/v

def derivative(S,p,k,eps):
    mu=float(np.trace(S)/len(S)); C,v,J=parts(S,p,k,eps)
    H=np.linalg.solve(S[:p,:p]+eps*np.eye(p),J)
    g=S[p:p+k,:p]@H
    q=np.sum(J*J,axis=0)
    c2=np.sum(C*C,axis=0)
    assert np.min(c2)>0 and np.min(v)>1e-12
    return -1+2*(mu+eps)*np.sum(C*g,axis=0)/c2-((mu+eps)*q+mu)/v

def summary(rows):
    return dict(n=len(rows),actual_flips=sum(r['actual_flip'] for r in rows),
        predicted_flips=sum(r['predicted_flip'] for r in rows),
        true_positive=sum(r['actual_flip'] and r['predicted_flip'] for r in rows),
        false_positive=sum(not r['actual_flip'] and r['predicted_flip'] for r in rows),
        false_negative=sum(r['actual_flip'] and not r['predicted_flip'] for r in rows),
        true_negative=sum(not r['actual_flip'] and not r['predicted_flip'] for r in rows),
        exact_argmax_matches=sum(r['actual_pick']==r['predicted_pick'] for r in rows),
        missed_condition_ids=[r['idx'] for r in rows if r['actual_flip'] and not r['predicted_flip']],
        false_positive_condition_ids=[r['idx'] for r in rows if not r['actual_flip'] and r['predicted_flip']])

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--project',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args(); root=args.project.resolve(); out=args.out.resolve()
    if out.exists(): raise SystemExit('Refusing to overwrite existing output')
    sources=['g1r_run.py','g1r_integrity.py','nova_d_run.py','nova_d_calib.py',
        'nova_d_exact_ordering.py','nova_d_exact_ordering_alpha_n.py',
        'g1r_out/FREEZE.json','g1r_out/selftest.json','g1r_out/g1r_result.json','g1r_out/integrity.json',
        'nova_d_out/FREEZE.json','nova_d_out/nova_d_result.json',
        'nova_d_out/exact_ordering.json','nova_d_out/exact_ordering_alpha_n.json',
        'nhanes_fa/frozen/p5_gate3a.py','nhanes_fa/frozen/p6_n2.py',
        'CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S2_Table.csv',
        'CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S5_Table.csv',
        'METHOD_ENHANCEMENT_FROM_REFERENCE_LIBRARY_v0.1.md','enhance_e1_e2.py','enhance_e3.py','enhance_e4.py']
    before={s:digest(root/s) for s in sources}
    sys.dont_write_bytecode=True;sys.path.insert(0,str(root))
    R=importlib.import_module('nova_d_run'); X=importlib.import_module('nova_d_exact_ordering'); G=importlib.import_module('g1r_run')
    freeze=json.loads((root/'g1r_out/FREEZE.json').read_text())
    for name in ('g1r_run.py','g1r_integrity.py','nova_d_calib.py'):
        assert before[name]==freeze[name], 'Frozen G1-R source drift: '+name
    assert before['nhanes_fa/frozen/p5_gate3a.py']==freeze['p5_gate3a.py']
    assert before['g1r_out/selftest.json']==freeze['selftest_sha256']
    nf=json.loads((root/'nova_d_out/FREEZE.json').read_text())
    for name in ('nova_d_run.py','nova_d_calib.py'):
        assert before[name]==nf[name], 'Frozen NOVA-D source drift: '+name
    for name in ('p5_gate3a.py','p6_n2.py'):
        assert before['nhanes_fa/frozen/'+name]==nf[name]
    # Exact imported-source versions are pinned in the output; frozen data remain read-only.
    s2=list(csv.DictReader((root/sources[16]).open(newline='')))
    empirical=defaultdict(dict)
    for r in s2: empirical[int(r['condition'])][r['arm']]=r
    saved_conditions=json.loads((root/'g1r_out/g1r_result.json').read_text())['conditions']
    assert len(saved_conditions)==len(empirical)==360
    for c in saved_conditions:
        for arm,stats in c['arms'].items():
            for key in ('mean_regret','p_optimal'):
                assert abs(float(empirical[c['idx']][arm][key])-stats[key])<1e-14
    nd=[]; max_score_error=0.; max_fd_rel=0.; max_marginal_error=0.
    for c in R.conditions():
        st=R.structure(c); cov=X.population_cov(st); sd=np.sqrt(np.diag(cov)); S=cov/np.outer(sd,sd)
        p,k=R.D_O,R.D_T
        s0=exact_scores(S,p,k,0); L=derivative(S,p,k,1e-6); Lold=derivative(S,p,k,0.)
        h=1e-7
        fd=(np.log(exact_scores(S,p,k,h))-np.log(exact_scores(S,p,k,-h)))/(2*h)
        max_fd_rel=max(max_fd_rel,float(np.max(np.abs(fd-L))/max(1.,np.max(np.abs(L)))))
        max_marginal_error=max(max_marginal_error,float(np.max(np.abs(np.diag(cov)[p:p+k]/st['c_marg']-1))))
        n=c['n']; train=sorted({n-m for m in (n//5,math.ceil(n/5))})
        for nt in train:
            a=max(.05,(p+k+R.P)/(p+k+R.P+nt))
            actual=exact_scores(S,p,k,a); reference=X.frozen_rule_scores(cov,a)
            max_score_error=max(max_score_error,float(np.max(np.abs(actual-reference))))
            assert np.allclose(actual,reference,rtol=1e-12,atol=1e-14)
            actual_pick=int(np.argmax(actual)); pred=int(np.argmax(np.log(s0)+a*L))
            oldbase=exact_scores(S,p,k,0,eps=0.)
            oldpred=int(np.argmax(np.log(oldbase)+a*Lold))
            nd.append(dict(idx=c['idx'],n=n,n_train=nt,alpha=a,mech=c['mech'],gamma=c['gam'],
                gaussian_pick=int(np.argmax(st['G'])),alpha_zero_pick=int(np.argmax(s0)),actual_pick=actual_pick,
                predicted_pick=pred,submitted_ridgeless_prediction=oldpred,
                actual_flip=bool(actual_pick!=np.argmax(st['G'])),predicted_flip=bool(pred!=np.argmax(st['G'])),
                top2_pair_prediction=bool((np.log(s0[0])-np.log(s0[1]))+a*(L[0]-L[1])<0),
                top2_pair_actual=bool(actual[1]>actual[0])))
    assert max_fd_rel<1e-6, 'Derivative finite-difference check failed'
    ndsummary={}
    for pos,label in ((0,'smaller_training_size'),(1,'larger_training_size')):
        rows=[nd[2*i+pos] for i in range(72)]
        ndsummary[label]=summary(rows)
        ndsummary[label]['by_n']={str(n):summary([r for r in rows if r['n']==n]) for n in sorted({r['n'] for r in rows})}
        ndsummary[label]['original_top_two_pair_sign_matches']=sum(r['top2_pair_prediction']==r['top2_pair_actual'] for r in rows)
    baseline=json.loads((root/'nova_d_out/exact_ordering_alpha_n.json').read_text())['rows']
    assert all(nd[2*i]['actual_pick']==r['argmax_at_alpha_n'] for i,r in enumerate(baseline))
    assert all(nd[2*i]['actual_pick']==nd[2*i+1]['actual_pick'] for i in range(72))
    pop=[]
    for c in G.conditions():
        st=G.structure(c); cov=G.population_cov(st); S=G.standardise_cov(cov)
        sf=exact_scores(S,G.D_O,G.D_T,.05); s0=exact_scores(S,G.D_O,G.D_T,0.)
        sn=exact_scores(S,G.D_O,G.D_T,G.alpha_frozen(c['n_train']))
        su=G.score(*G.schur(S,0.))[0]
        sr=exact_scores(S,G.D_O,G.D_T,G.alpha_nofloor(c['n_train']))
        assert np.allclose(sf,G.frozen_algebra(S,.05)[2],rtol=1e-12,atol=1e-14)
        j=int(np.argmax(sf)); j0=int(np.argmax(s0)); jn=int(np.argmax(sn));ju=int(np.argmax(su));jr=int(np.argmax(sr))
        emp=empirical[c['idx']]
        pop.append(dict(**c,population_covariance_sha256=hashlib.sha256(np.asarray(cov,dtype='<f8').tobytes()).hexdigest(),
            floor_pick=j,vanishing_alpha_limit_pick=j0,unregularised_pick=ju,operative_pick=jn,nofloor_operative_pick=jr,
            floor_limit_regret=G.regret(st,j),vanishing_alpha_limit_regret=G.regret(st,j0),
            unregularised_regret=G.regret(st,ju),operative_regret=G.regret(st,jn),nofloor_operative_regret=G.regret(st,jr),
            floor_score_top_two_gap=float(np.sort(sf)[-1]-np.sort(sf)[-2]),
            saved_A0_mean_regret=float(emp['A0']['mean_regret']),saved_A3_mean_regret=float(emp['A3']['mean_regret']),
            saved_A2p_mean_regret=float(emp['A2p']['mean_regret']),saved_A2_mean_regret=float(emp['A2']['mean_regret']),
            stuck=bool(float(emp['A0']['p_optimal'])<.2 and float(emp['A2p']['p_optimal'])>.5)))
    gsummary={}
    for n in G.N_TRAIN:
        rows=[r for r in pop if r['n_train']==n]; mean=lambda f:float(np.mean([r[f] for r in rows]))
        total=sum(r['saved_A0_mean_regret'] for r in rows)
        gsummary[str(n)]=dict(n_conditions=len(rows),alpha=G.alpha_frozen(n),
            floor_limit_mean_regret=mean('floor_limit_regret'),
            floor_limit_wrong_picks=sum(r['floor_pick']!=0 for r in rows),
            zero_alpha_wrong_picks=sum(r['vanishing_alpha_limit_pick']!=0 for r in rows),
            unregularised_wrong_picks=sum(r['unregularised_pick']!=0 for r in rows),
            operative_population_mean_regret=mean('operative_regret'),
            nofloor_operative_population_mean_regret=mean('nofloor_operative_regret'),
            saved_A0_mean_regret=mean('saved_A0_mean_regret'),saved_A3_mean_regret=mean('saved_A3_mean_regret'),
            saved_A2p_mean_regret=mean('saved_A2p_mean_regret'),saved_A2_mean_regret=mean('saved_A2_mean_regret'),
            saved_A0_minus_floor_limit=mean('saved_A0_mean_regret')-mean('floor_limit_regret'),
            population_limit_to_saved_A0_ratio=mean('floor_limit_regret')/mean('saved_A0_mean_regret'),
            saved_floor_removal_gain=mean('saved_A0_mean_regret')-mean('saved_A3_mean_regret'),
            saved_A2_recovery=mean('saved_A0_mean_regret')-mean('saved_A2_mean_regret'),
            stuck_count=sum(r['stuck'] for r in rows),stuck_share_of_saved_A0_regret=sum(r['saved_A0_mean_regret'] for r in rows if r['stuck'])/total,
            minimum_floor_top_two_score_gap=min(r['floor_score_top_two_gap'] for r in rows))
    s5=[r for r in csv.DictReader((root/sources[17]).open(newline='')) if r['pair_family']=='winner_vs_others']
    assert len(s5)==40
    bounds={}
    for m in (8,40):
        q=float(t.ppf(1-.05/m,15))
        bounds[str(m)]={str(b):max(0.,max(q*float(r['design_se'])-float(r['estimate_fraction_base_loss']) for r in s5 if int(r['block'])==b)) for b in range(1,6)}
    gh,sh,gg,sg=.18640343155997008,.009981519431004322,.15770794508230182,.012535474690176884
    tq=float(t.ppf(.975,15)); cutoff=(gh-tq*sh)/gg
    fc=float(brentq(lambda f:gh-f*gg-tq*math.sqrt(sh*sh+f*f*sg*sg),.1,2.))
    ratio=gh/gg; ratiose=math.hypot(sh/gg,gh*sg/(gg*gg))
    after={s:digest(root/s) for s in sources}; assert before==after
    result=dict(audit_version='0.1.0',label='POST HOC: population algebra and saved aggregate arithmetic only; no new study run',
        runtime=dict(python=sys.version,numpy=np.__version__),
        frozen_source_hash_gates_pass=True,s2_matches_frozen_result=True,
        inputs_sha256=before,source_files_unchanged=before==after,
        nova_d=dict(summary=ndsummary,rows=nd,max_score_difference_from_frozen_mirror=max_score_error,
            max_central_difference_relative_error=max_fd_rel,max_target_marginal_variance_error=max_marginal_error,
            exact_operative_picks_equal_saved=True,both_fold_sizes_same_exact_argmax=True),
        g1r=dict(summary_by_training_size=gsummary,rows=pop,
            different_population_structure_per_training_size=True,
            floor_minimiser_unique_numerically=all(r['floor_score_top_two_gap']>0 for r in pop)),
        nhanes_saved_aggregate_only=dict(bonferroni_upper_bounds=bounds,df=15,
            fixed_development_fraction_strict_cutoff=cutoff,
            propagated_se_approximate_fraction_strict_cutoff=fc,
            ratio_point=ratio,ratio_delta_se=ratiose,ratio_delta_t_interval=[ratio-tq*ratiose,ratio+tq*ratiose],
            caveat='Nominal design-Taylor/t sensitivity, conditional on fitted predictions; no full fitting-variability coverage claim'),
        minimax_algebra=dict(exponential_constant=math.exp(-.5)/(4*math.sqrt(2)),pinsker_constant=1/(4*math.sqrt(2)),
            caveat='Only if an admissible opposite-optimum pair exists at Gamma=(2 n kappa)^(-1/2), with wrong-action cost >= Gamma and per-row KL <= kappa Gamma^2; minimax, not pointwise'))
    with out.open('x') as f: json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:result[k] for k in ['source_files_unchanged','nhanes_saved_aggregate_only','minimax_algebra']},indent=2))
    print(json.dumps(ndsummary,indent=2));print(json.dumps(gsummary,indent=2))

if __name__=='__main__':main()
