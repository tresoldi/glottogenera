"""Compute fair rule baselines and calibration sensitivity from saved nodes.

No lexical scores are recalculated and no release files are modified.
"""
import csv,hashlib,json,os,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera import divergence as dv
from glottogenera.glottolog import Glottolog
from glottogenera.wals import load_wals,wals_eval_set

def groups(part):
 result=defaultdict(set)
 for x,n in part.items():result[n].add(x)
 return result

def membership_changes(part,baseline):
 if set(part)!=set(baseline):raise ValueError('Membership comparisons require identical language sets')
 a,b=groups(part),groups(baseline)
 return sum(a[part[x]]!=b[baseline[x]] for x in part)

def write_csv(path,rows):
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def write_report(out,membership,calibration):
 lines=['# Comparisons corrected after independent review','',
 'These checks use saved rounded node measurements. They add comparisons against each rule\'s own unperturbed partition and assess whether calibration rankings survive the tested lexical changes. They do not recompute lexical scores or select a new reference partition.','',
 '## Membership changes against the same rule baseline','',
 'Each side uses its own equal-family recalibrated threshold. The baseline is the unperturbed own partition at 0.81 or max partition at 0.798. This isolates lexical sensitivity within a rule instead of combining it with the effect of changing rules.','',
 '| Experiment | Condition | Own changed membership | Max changed membership |','|---|---|---:|---:|']
 for dirname in ['lexical_sensitivity','lexical_retraining']:
  conditions=list(dict.fromkeys(r['condition'] for r in membership if r['experiment']==dirname))
  for condition in conditions:
   vals={r['rule']:r for r in membership if r['experiment']==dirname and r['condition']==condition and r['threshold']=='recalibrated'}
   lines.append(f"| {dirname} | {condition} | {100*vals['own']['membership_change_fraction_vs_same_rule_baseline']:.2f}% | {100*vals['max']['membership_change_fraction_vs_same_rule_baseline']:.2f}% |")
 lines+=['','Max changes fewer memberships in all five retrained conditions. In the fixed-scorer language25, overlap15 and overlap25 conditions, own changes fewer. Neither rule is uniformly more stable over the tested perturbations. Sparse descendants explain some splits but do not demonstrate that max is generally noisier. The old release-relative comparisons remain valid measures of migration cost.','',
 '## Calibration sensitivity with the same 49 evaluation families','',
 'The at-least-ten criterion trains on 29 eligible families. For an omitted smaller family, its removal changes no eligible training family. All 49 are evaluated under both criteria; the distinction is retained in calibration_folds.csv.','',
 '| Experiment | Condition | Rule | Held-out equal-family ARI | Held-out at-least-ten ARI |','|---|---|---|---:|---:|']
 for dirname in ['lexical_sensitivity','lexical_retraining']:
  for condition in dict.fromkeys(r['condition'] for r in calibration if r['experiment']==dirname):
   for rule in ['own','max']:
    vals={r['criterion']:r for r in calibration if r['experiment']==dirname and r['condition']==condition and r['rule']==rule}
    lines.append(f"| {dirname} | {condition} | {rule} | {vals['equal_family']['held_out_mean_all49_family_ari']:.4f} | {vals['families_at_least_10_languages']['held_out_mean_all49_family_ari']:.4f} |")
 lines+=['',
 'The ordering between equal-family and at-least-ten calibration depends on the lexical condition. Neither is established as a generally better predictive criterion. The author can choose a weighting objective, while reporting its consequences and sensitivity. Repeated use of these same development data does not constitute independent method selection.','',
 '## Scope and reproduction','',
 'within_rule_membership.csv contains all 78 saved rule/threshold combinations, including fixed delta 0.75 and 0.81. calibration_sensitivity.csv contains 52 criterion comparisons across 26 rule/input conditions; calibration_folds.csv contains 2,548 family-fold results. Run ../post_review_checks.py with the dataset virtual environment. Input node-file hashes are recorded in results.json. The manuscript and release files remain unchanged.','']
 (out/'report.md').write_text('\n'.join(lines))

def main():
 out=P/'review_followup';out.mkdir(exist_ok=True);g=Glottolog.load()
 with (ROOT/'data/nodes.tsv').open() as f:base={r['node']:{'D':float(r['crown_divergence']),'n_pairs':int(r['crown_pairs'])} for r in csv.DictReader(f,delimiter='\t')}
 wl=dv.genealogical_wals(wals_eval_set(g,load_wals(ROOT/'data/sources')))
 base_env={rule:dv.envelope(g,base,rule) for rule in ['own','max']}
 base_delta={rule:dv.Calibration(g,env,wl).delta()[0] for rule,env in base_env.items()}
 assert base_delta=={'own':0.81,'max':0.798}
 membership=[];calibration=[];folds=[];inputs={}
 for dirname in ['lexical_sensitivity','lexical_retraining']:
  saved=json.loads((P/dirname/'results.json').read_text());family_names=None
  for condition in saved['completed_conditions']:
   path=P/dirname/f'{condition}_nodes.json';nodes=json.loads(path.read_text());inputs[str(path.relative_to(P))]=hashlib.sha256(path.read_bytes()).hexdigest()
   for rule in ['own','max']:
    env=dv.envelope(g,nodes,rule)
    relevant=[r for r in saved['results'] if r['condition']==condition and r['rule']==rule]
    for r in relevant:
     d=r['delta'];bd=base_delta[rule] if r['threshold']=='recalibrated' else d
     part=dv.divergence_genera(g,env,d)[0];baseline=dv.divergence_genera(g,base_env[rule],bd)[0]
     a=groups(part)
     changed=membership_changes(part,baseline)
     membership.append({'experiment':dirname,'condition':condition,'rule':rule,'threshold':r['threshold'],'delta':d,'same_rule_baseline_delta':bd,'genera':len(a),'changed_memberships':changed,'languages':len(part),'membership_change_fraction_vs_same_rule_baseline':changed/len(part),'membership_change_fraction_vs_release':r['membership_change_fraction']})
    cal=dv.Calibration(g,env,wl);family_names=cal.names;sizes=np.array([len(cal.families[f]) for f in cal.names])
    assert len(cal.names)==49 and sum(sizes)==1704 and sum(sizes>=10)==29
    allrows=np.arange(len(cal.names))
    for criterion in ['equal_family','families_at_least_10_languages']:
     eligible=allrows if criterion=='equal_family' else allrows[sizes>=10]
     delta=cal.delta(eligible)[0];scores=[];held_deltas=[]
     for i,f in enumerate(cal.names):
      training=eligible[eligible!=i];d=cal.delta(training)[0];score=float(cal.ari[i,cal.at(d)])
      scores.append(score);held_deltas.append(d)
      folds.append({'experiment':dirname,'condition':condition,'rule':rule,'criterion':criterion,'family_id':f,'family':g.name(f),'wals_languages':len(cal.families[f]),'family_eligible_for_training':i in eligible,'training_families':len(training),'delta':d,'held_out_ari':score})
     calibration.append({'experiment':dirname,'condition':condition,'rule':rule,'criterion':criterion,'eligible_training_families':len(eligible),'evaluated_families':49,'delta':delta,'in_sample_mean_all49_family_ari':float(cal.ari[:,cal.at(delta)].mean()),'held_out_mean_all49_family_ari':float(np.mean(scores)),'held_out_delta_min':min(held_deltas),'held_out_delta_max':max(held_deltas)})
   print('Checked',dirname,condition,flush=True)
 write_csv(out/'within_rule_membership.csv',membership)
 write_csv(out/'calibration_sensitivity.csv',calibration)
 write_csv(out/'calibration_folds.csv',folds)
 (out/'results.json').write_text(json.dumps({'within_rule_membership':membership,'calibration_sensitivity':calibration,'input_sha256':inputs,'note':'Saved-node recomputations; same 49 evaluation families. These exploratory comparisons are not an independent selection test.'},indent=2)+'\n')
 write_report(out,membership,calibration)
 assert len(membership)==78 and len(calibration)==52 and len(folds)==2548
 print('Completed fair baselines and calibration sensitivity.',flush=True)
if __name__=='__main__':main()
