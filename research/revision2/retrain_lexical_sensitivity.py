"""Retrain on changed lexical inputs, keeping published training settings.

Five conditions, four distinct training inputs: language15 and joint15 share
wordlists and a scorer. Fixed-scorer results remain separate and unchanged.
"""
import csv,gc,hashlib,importlib.metadata,json,os,resource,sys,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from sklearn.metrics import adjusted_rand_score
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera import divergence as dv,pmi
from glottogenera.glottolog import Glottolog
from glottogenera.wals import load_wals,wals_eval_set

def classes(part):
 result=defaultdict(set)
 for x,n in part.items():result[n].add(x)
 return result

def main():
 started=time.monotonic();out=P/'lexical_retraining';out.mkdir(exist_ok=True)
 g=Glottolog.load();base=dv.load_wordlists(ROOT/'data',g)
 with (ROOT/'data/genera.tsv').open() as f:ref={r['glottocode']:r['genus_id'] for r in csv.DictReader(f,delimiter='\t')}
 refsets=classes(ref);inside=set(ref)
 wl=dv.genealogical_wals(wals_eval_set(g,load_wals(ROOT/'data/sources')));families=dv.calibration_families(g,wl);wlangs=sorted(wl)
 with (ROOT/'data/sources/asjp_languages.csv').open() as f:
  gc_of={r['ID']:r['Glottocode'] for r in csv.DictReader(f) if r['Glottocode'] in inside}
 docs={False:{},True:{}}
 with (ROOT/'data/sources/asjp_forms.csv').open() as f:
  for r in csv.DictReader(f):
   doc=r['Language_ID'];i=dv.CORE_INDEX.get(r['Parameter_ID'])
   if doc not in gc_of or i is None:continue
   form=dv.clean_asjp(r.get('Form') or '')
   if not form:continue
   for retain in [False,True]:
    if not retain and r.get('Loan')=='true':continue
    docs[retain].setdefault(doc,[[] for _ in range(dv.K)])[i].append(form)
 def select(retain,minimum):
  best={}
  for doc,words in docs[retain].items():
   n=sum(bool(x) for x in words);x=gc_of[doc]
   if n>=minimum and (x not in best or (-n,doc)<(-best[x][0],best[x][1])):best[x]=(n,doc)
  return {x:doc for x,(_,doc) in best.items()}
 base_docs=select(False,20);assert {x:docs[False][d] for x,d in base_docs.items()}==base
 fixed_results=json.loads((P/'lexical_sensitivity/results.json').read_text())
 assert len(fixed_results['completed_conditions'])==8
 sources=['data/sources/asjp_languages.csv','data/sources/asjp_forms.csv','src/glottogenera/pmi.py','src/glottogenera/divergence.py','src/glottogenera/data/glottolog.v5.3-cldf-g072ca0d041.tsv']
 hashes={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in sources}
 versions={n:importlib.metadata.version(n) for n in ['numpy','scikit-learn','asymcat','freqprob']}
 training_settings={'seed':pmi.SEED,'language_pairs':pmi.LANGUAGE_PAIRS,'iterations':pmi.ITERATIONS,'gap':pmi.GAP,'select':pmi.SELECT,'smoothing':pmi.SMOOTHING}
 groups=[('language15',15,False,False,[('language15',20),('joint15',15)]),('language25',25,False,False,[('language25',20)]),('loans_fixed_doculects',20,True,True,[('loans_fixed_doculects',20)]),('loans_reselected',20,True,False,[('loans_reselected',20)])]
 results=[];completed=[];training_records=[];original_min=dv.MIN_CONCEPTS
 try:
  for group,minimum,retain,fixed,conditions in groups:
   group_start=time.monotonic();selected=base_docs if fixed else select(retain,minimum)
   lists={x:docs[retain][d] for x,d in selected.items()};common=sorted(set(base)&set(lists))
   wordlist_hash=hashlib.sha256(json.dumps(lists,sort_keys=True,separators=(',',':')).encode()).hexdigest()
   path=out/f'{group}_scorer.json'
   identity={'input_sha256':hashes,'wordlists_sha256':wordlist_hash,'training_settings':training_settings,'versions':versions}
   if path.exists():
    trained=json.loads(path.read_text());assert trained['identity']==identity,'Stale trained scorer cache'
    scorer=pmi.Scorer({(a,b):v for a,b,v in trained['scores']});training=trained['training'];training_seconds=trained['training_seconds']
    print('Reusing verified scorer',group,flush=True)
   else:
    print('Training scorer',group,'on',len(lists),'languages',flush=True);t=time.monotonic()
    scorer,training=pmi.train(lists,g);training_seconds=time.monotonic()-t
    trained={'identity':identity,'training':training,'training_seconds':training_seconds,'scores':[[a,b,v] for (a,b),v in sorted(scorer.table.items())]}
    path.write_text(json.dumps(trained,indent=2)+'\n')
   training_records.append({'group':group,'wordlists_sha256':wordlist_hash,'languages':len(lists),'training_seconds':training_seconds,'metadata':training})
   print(group,'training seconds',round(training_seconds,1),'scoring crowns',flush=True);t=time.monotonic()
   dv.MIN_CONCEPTS=min(overlap for _,overlap in conditions)
   crowns=dv.Crowns(g,lists,scorer);scoring_seconds=time.monotonic()-t
   print(group,'crown scoring seconds',round(scoring_seconds,1),flush=True)
   for condition,overlap in conditions:
    dv.MIN_CONCEPTS=overlap
    measured={n:{**v,'D':round(v['D'],dv.DECIMALS)} for n,v in crowns.divergence().items()}
    (out/f'{condition}_nodes.json').write_text(json.dumps(measured)+'\n')
    fixed_nodes=json.loads((P/f'lexical_sensitivity/{condition}_nodes.json').read_text())
    changed_measurements=sum(n not in fixed_nodes or v!=fixed_nodes[n] for n,v in measured.items())+sum(n not in measured for n in fixed_nodes)
    for rule in ['own','max']:
     env=dv.envelope(g,measured,rule);delta=dv.Calibration(g,env,wl).delta()[0]
     fenv=dv.envelope(g,fixed_nodes,rule)
     for threshold,d in [('fixed_0.75',0.75),('fixed_0.81',0.81),('recalibrated',delta)]:
      part,method=dv.divergence_genera(g,env,d);sets=classes(part);exact={frozenset(s) for s in sets.values()}
      counterpart=next(x for x in fixed_results['results'] if x['condition']==condition and x['rule']==rule and x['threshold']==threshold)
      fpart=dv.divergence_genera(g,fenv,counterpart['delta'])[0];fsets=classes(fpart)
      change={x:frozenset(sets[part[x]])!=frozenset(refsets[ref[x]]) for x in ref}
      train_change={x:frozenset(sets[part[x]])!=frozenset(fsets[fpart[x]]) for x in ref}
      inversions=set()
      for n,v in measured.items():
       if v['D']>d:inversions.update(a for a in g.ancestors(n) if a in sets)
      results.append({'condition':condition,'training_group':group,'minimum_language_concepts':minimum,'minimum_shared_concepts':overlap,'retain_flagged_loans':retain,'fixed_doculect_ids':fixed,'languages_with_wordlists':len(lists),'changed_selected_doculects':sum(selected[x]!=base_docs[x] for x in common),'measured_nodes':len(measured),'node_measurements_changed_from_fixed_scorer':changed_measurements,'rule':rule,'threshold':threshold,'delta':d,'genera':len(sets),'mean_family_ari':float(np.mean([adjusted_rand_score([wl[x] for x in ls],[part[x] for x in ls]) for ls in families.values()])),'pooled_ari_2233':float(adjusted_rand_score([wl[x] for x in wlangs],[part[x] for x in wlangs])),'ari_with_release':float(adjusted_rand_score([ref[x] for x in sorted(ref)],[part[x] for x in sorted(ref)])),'membership_change_fraction':sum(change.values())/len(ref),'membership_change_fraction_common_coverage':sum(change[x] for x in common)/len(common),'genus_id_change_fraction':sum(part[x]!=ref[x] for x in ref)/len(ref),'membership_change_fraction_vs_fixed_scorer':sum(train_change.values())/len(ref),'fixed_scorer_delta':counterpart['delta'],'fixed_scorer_genera':counterpart['genera'],'exact_multi_genus_survival_fraction':sum(frozenset(s) in exact for s in refsets.values() if len(s)>1)/sum(len(s)>1 for s in refsets.values()),'above_threshold_descendant_genera':len(inversions),'genus_method_counts':dict(Counter(method[next(iter(s))] for s in sets.values())),'training_seconds':training_seconds,'crown_scoring_seconds':scoring_seconds})
    completed.append(condition)
    payload={'completed_conditions':completed,'training_records':training_records,'results':results,'elapsed_seconds':time.monotonic()-started,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'training_settings':training_settings,'versions':versions,'input_sha256':hashes,'caution':'Single deterministic training realization per changed input. Recalibrated comparisons against fixed-scorer counterparts combine changed scores and changed threshold.'}
    (out/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
    own=next(x for x in results if x['condition']==condition and x['rule']=='own' and x['threshold']=='recalibrated')
    print('Completed',condition,'own delta',own['delta'],'genera',own['genera'],'membership change',round(own['membership_change_fraction']*100,2),'%',flush=True)
   del crowns,scorer,trained;gc.collect()
   print('Completed training group',group,'in',round(time.monotonic()-group_start,1),'seconds',flush=True)
 finally:dv.MIN_CONCEPTS=original_min
 with (out/'summary.csv').open('w',newline='') as f:
  fields=[k for k,v in results[0].items() if not isinstance(v,dict)]
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(results)
 print('Completed all retraining conditions in',round(time.monotonic()-started,1),'seconds',flush=True)
if __name__=='__main__':main()
