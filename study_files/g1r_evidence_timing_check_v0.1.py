#!/usr/bin/env python3
"""Check pre-run provenance and existing aggregate summaries. No study commands.

Usage: python3 -I -B g1r_evidence_timing_check_v0.1.py --project . --out NEW.json
Reads frozen self-test, protocol and result, prior aggregate audits and the E1 aggregate.
Never opens participant files or reruns fitting/bootstrap/simulation.
"""
import argparse, hashlib, json, subprocess
from pathlib import Path
from scipy.stats import t

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();r=a.project.resolve()
    if a.out.exists():raise SystemExit('Refusing to overwrite existing output')
    paths=['g1r_out/selftest.json','g1r_out/FREEZE.json','g1r_out/g1r_result.json',
        'G1_REGULARISATION_PROTOCOL_v0.5.md','G1R_RESULT_v1.1.md',
        'METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json','METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json',
        'NHANES_FA_ADJACENT_CYCLE_H_RESULT.json','nhanes_fa_adjacent_cycle.py','nhanes_fa/frozen/p5_gate3a.py']
    before={p:sha(r/p) for p in paths}
    st=json.loads((r/paths[0]).read_text());freeze=json.loads((r/paths[1]).read_text());res=json.loads((r/paths[2]).read_text())
    audit=json.loads((r/paths[5]).read_text());old=json.loads((r/paths[6]).read_text());h=json.loads((r/paths[7]).read_text())
    assert before[paths[0]]==freeze['selftest_sha256']
    assert before[paths[3]]==freeze['protocol_sha256']
    assert res['freeze']==freeze
    for p in [paths[0],paths[1]]:
        blob=subprocess.run(['git','show','833c072:'+p],cwd=r,check=True,capture_output=True).stdout
        assert hashlib.sha256(blob).hexdigest()==before[p],p
    objective=st['objective_A'];conditions={x['idx']:x for x in res['conditions']};prior={x['idx']:x for x in audit['g1r']['rows']}
    assert len(objective)==len(conditions)==len(prior)==360
    count=[]
    for pos,n in enumerate(freeze['n_train']):
        ids=range(pos*72,(pos+1)*72);row=dict(n_train=n,n_conditions=72)
        for idx in ids:
            o=objective[str(idx)];p=prior[idx];c=conditions[idx]
            assert c['n_train']==n and c['jstar']==o['gaussian']
            assert o['A0']==p['operative_pick'] and o['A3']==p['nofloor_operative_pick'] and o['A2p']==p['unregularised_pick']
            assert o['A0_flips']==(o['A0']!=o['gaussian'])
        for arm in ['A0','A3','A2p']:
            row[arm+'_population_reorderings']=sum(objective[str(i)][arm]!=objective[str(i)]['gaussian'] for i in ids)
        count.append(row)
    assert [x['A0_population_reorderings'] for x in count]==[38,24,20,16,19]
    assert [x['A3_population_reorderings'] for x in count]==[38,24,20,14,7]
    assert [x['A2p_population_reorderings'] for x in count]==[0]*5
    secondary={}
    for key in ['A2S_vs_A2_form_effect','A2p_vs_A2_tuning_effect']:
        vals=[c['secondary'][key]['plain'] for c in res['conditions'] if c['secondary'][key]['assessable']]
        secondary[key]=dict(n_assessable=len(vals),mean_over_assessable=sum(v['mean'] for v in vals)/len(vals),
            one_sided_LB5_positive=sum(v['lcb95']>0 for v in vals),
            two_sided_CI95_upper_negative=sum(v['ci95'][1]<0 for v in vals),
            two_sided_CI95_lower_positive=sum(v['ci95'][0]>0 for v in vals),
            D1=conditions[110]['secondary'][key]['plain'],D2=conditions[104]['secondary'][key]['plain'])
    e=h['E1'];df=h['design']['df'];critical=float(t.ppf(.975,df));ceiling=(e['estimate']-e['benchmark'])/critical
    result=dict(version='0.1.0',inputs_sha256=before,
        pre_run_provenance=dict(freeze_commit='833c072',selftest_sha256=before[paths[0]],
            selftest_and_freeze_bytes_match_historical_commit=True,selftest_hash_matches_freeze=True,
            protocol_hash_matches_freeze=True,frozen_utc=freeze.get('frozen_utc')),
        objective_A=count,objective_A_all_360_match_prior_audit=True,secondary=secondary,
        E1_SE_sensitivity=dict(estimate=e['estimate'],benchmark=e['benchmark'],design_df=df,
            t_critical=critical,strict_total_SE_upper_threshold=ceiling,
            threshold_percentage_points=ceiling*100,
            class_at_equality='unresolved',
            note='Holding estimate, benchmark and df fixed; an algebraic sensitivity threshold, not an estimate or bound for omitted fitting variability'),
        folds=dict(participant_based_not_PSU_grouped=True,
            note='Verified from folds_for(subjects, seed) and evaluation use of SEQN; actual PSU-by-fold overlap was not recomputed from participant files'),
        status_of_new_summaries='Objective A recorded pre-run; secondary contrasts prespecified. Recovery cross-tabulation and floor-limit analyses remain post hoc.',
        source_files_unchanged=all(sha(r/p)==v for p,v in before.items()))
    assert result['source_files_unchanged']
    with a.out.open('x') as out:json.dump(result,out,indent=2,allow_nan=False);out.write('\n')
    print(json.dumps(dict(objective_A=count,secondary=secondary,E1_SE_sensitivity=result['E1_SE_sensitivity'],source_files_unchanged=True),indent=2))

if __name__=='__main__':main()
