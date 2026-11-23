"""Contract internal branching nodes and recompute affected crown measurements."""
import csv,gc,hashlib,json,os,random,resource,sys,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from sklearn.metrics import adjusted_rand_score
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera import divergence as dv,pmi,tree
from glottogenera.glottolog import Glottolog
from glottogenera.wals import load_wals,wals_eval_set

def groups(part):
 out=defaultdict(set)
 for x,n in part.items():out[n].add(x)
 return out

def main():
 start=time.monotonic();out=P/'tree_resolution';out.mkdir(exist_ok=True)
 g=Glottolog.load();original=g.tree();lists=dv.load_wordlists(ROOT/'data',g)
 with (ROOT/'data/genera.tsv').open() as f:ref={r['glottocode']:r['genus_id'] for r in csv.DictReader(f,delimiter='\t')}
 with (ROOT/'data/nodes.tsv').open() as f:baseline={r['node']:{'D':float(r['crown_divergence']),'n_pairs':int(r['crown_pairs'])} for r in csv.DictReader(f,delimiter='\t')}
 refsets=groups(ref);wl=dv.genealogical_wals(wals_eval_set(g,load_wals(ROOT/'data/sources')));families=dv.calibration_families(g,wl)
 saved=json.loads((P/'lexical_profile/baseline_scorer.json').read_text())
 for n,h in saved['input_sha256'].items():assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h
 scorer=pmi.Scorer({(a,b):v for a,b,v in saved['scores']})
 print('Reproducing baseline crowns and initializing pair cache',flush=True)
 crowns=dv.Crowns(g,lists,scorer)
 assert {n:{**v,'D':round(v['D'],6)} for n,v in crowns.divergence().items()}==baseline
 ps=tree.crown_pairs(original,lists);unique=sorted({p for pairs in ps.values() for p in pairs})
 kept=[(a,b) for a,b in unique if sum(bool(x) and bool(y) for x,y in zip(lists[a],lists[b]))>=20]
 vals=crowns.components.values();assert len(vals)==len(kept)
 cache={p:None if np.isnan(v) else float(v) for p,v in zip(kept,vals)}
 del crowns;gc.collect()
 eligible=sorted(n for n in original.parent if original.parent[n] is not None and len(original.children.get(n,[]))>=2 and n not in original.leaves)
 base_by_rule={}
 for rule in ['own','max']:
  env=tree.cut_values(original,baseline,rule);d=dv.Calibration(g,env,wl).delta()[0]
  base_by_rule[rule]={'delta':d,'part':tree.genera(original,env,d)[0]}
 rows=[];family_rows=[];contractions=[]
 for fraction in [0.10,0.25]:
  for seed in [20261120,20261121,20261122]:
   t=time.monotonic();removed=set(random.Random(seed).sample(eligible,round(len(eligible)*fraction)))
   parent={}
   for n,p in original.parent.items():
    if n in removed:continue
    while p in removed:p=original.parent[p]
    parent[n]=p
   contracted=tree.Tree(parent,original.leaves)
   assert contracted.leaves==original.leaves
   assert all(contracted.root(x)==original.root(x) for x in original.leaves)
   assert all(contracted.lineage(x)==[n for n in original.lineage(x) if n not in removed] for x in original.leaves)
   name=f'contract_{int(fraction*100)}_{seed}'
   (out/f'{name}_parent.json').write_text(json.dumps(parent)+'\n')
   pairs=tree.crown_pairs(contracted,lists);unique=sorted({pair for ps in pairs.values() for pair in ps});new=0
   for a,b in unique:
    if (a,b) not in cache:
     cache[(a,b)]=dv.distance(lists[a],lists[b],scorer,f'{a}|{b}');new+=1
   measured={}
   for n,ps in pairs.items():
    v=[cache[p] for p in ps if cache[p] is not None]
    if v:measured[n]={'D':round(float(np.mean(v)),6),'n_pairs':len(v)}
   (out/f'{name}_nodes.json').write_text(json.dumps(measured)+'\n')
   contractions.append({'condition':name,'fraction':fraction,'seed':seed,'eligible_nodes':len(eligible),'removed_nodes':sorted(removed),'new_pair_scores':new,'seconds_before_calibration':time.monotonic()-t})
   for f,ls in families.items():
    froot=g.family_gc(ls[0]);ef=[n for n in eligible if original.root(n)==froot]
    family_rows.append({'condition':name,'family_id':froot,'family':g.name(froot),'eligible_nodes':len(ef),'removed_nodes':sum(n in removed for n in ef),'reference_languages':len(ls),'original_mean_leaf_depth':float(np.mean([len(original.lineage(x))-1 for x in ls])),'contracted_mean_leaf_depth':float(np.mean([len(contracted.lineage(x))-1 for x in ls]))})
   for rule in ['own','max']:
    env=tree.cut_values(contracted,measured,rule)
    cal=tree.Calibration(contracted,env,wl,group=g.family_gc,grid=dv.DELTA_GRID,half_width=dv.SMOOTHING);d=cal.delta()[0]
    for label,delta in [('fixed_0.75',0.75),('fixed_0.81',0.81),('recalibrated',d)]:
     part,method=tree.genera(contracted,env,delta);sets=groups(part)
     same_base_delta=base_by_rule[rule]['delta'] if label=='recalibrated' else delta
     basepart=tree.genera(original,tree.cut_values(original,baseline,rule),same_base_delta)[0];basesets=groups(basepart)
     inversions=set()
     for n,v in measured.items():
      if v['D']>delta:inversions.update(a for a in contracted.lineage(n)[:-1] if a in sets)
     family_ari={f:float(adjusted_rand_score([wl[x] for x in ls],[part[x] for x in ls])) for f,ls in families.items()}
     rows.append({'condition':name,'fraction':fraction,'seed':seed,'rule':rule,'threshold':label,'delta':delta,'genera':len(sets),'measured_nodes':len(measured),'mean_family_ari':float(np.mean(list(family_ari.values()))),'pooled_ari_2233':float(adjusted_rand_score([wl[x] for x in sorted(wl)],[part[x] for x in sorted(wl)])),'membership_change_fraction_vs_release':sum(frozenset(sets[part[x]])!=frozenset(refsets[ref[x]]) for x in ref)/len(ref),'membership_change_fraction_vs_same_rule_baseline':sum(frozenset(sets[part[x]])!=frozenset(basesets[basepart[x]]) for x in ref)/len(ref),'baseline_delta_for_same_rule_comparison':same_base_delta,'genus_id_change_fraction_vs_release':sum(part[x]!=ref[x] for x in ref)/len(ref),'above_threshold_descendant_genera':len(inversions),'genus_method_counts':dict(Counter(method[next(iter(s))] for s in sets.values())),'per_family_ari':family_ari})
   payload={'baseline_exactly_reproduced':True,'eligible_nodes':len(eligible),'completed_conditions':len(contractions),'contractions':contractions,'results':rows,'elapsed_seconds':time.monotonic()-start,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'source_sha256':saved['input_sha256'],'interpretation':'Controlled random node contractions, not plausible alternative genealogies or a probability model of tree uncertainty.'}
   (out/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
   print(name,'removed',len(removed),'new pairs',new,'own delta',next(r['delta'] for r in rows if r['condition']==name and r['rule']=='own' and r['threshold']=='recalibrated'),'seconds',round(time.monotonic()-t,1),flush=True)
 for filename,data in [('summary.csv',rows),('family_contractions.csv',family_rows)]:
  with (out/filename).open('w',newline='') as f:
   fields=[k for k,v in data[0].items() if not isinstance(v,dict)];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(data)
 print('Finished in',round(time.monotonic()-start,1),'seconds',flush=True)
if __name__=='__main__':main()
