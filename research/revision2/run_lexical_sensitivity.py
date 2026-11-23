"""Fixed-scorer sensitivity with separate coverage and overlap requirements.

Reproduce the baseline with the original Crowns implementation first. Reuse
pair values only when both exact wordlists and language IDs are unchanged.
No release files are written and no library configuration persists on exit.
"""
import csv,hashlib,json,os,resource,sys,time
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

def read(name):
 with (ROOT/'data'/name).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def classes(part):
 result=defaultdict(set)
 for gc,node in part.items():result[node].add(gc)
 return result

def main():
 started=time.monotonic();out=P/'lexical_sensitivity';out.mkdir(exist_ok=True)
 g=Glottolog.load();inside={r['glottocode'] for r in g.in_scope_languages()}
 ref={r['glottocode']:r['genus_id'] for r in read('genera.tsv')};refsets=classes(ref)
 nodes={r['node']:{'D':float(r['crown_divergence']),'n_pairs':int(r['crown_pairs'])} for r in read('nodes.tsv')}
 wl=dv.genealogical_wals(wals_eval_set(g,load_wals(ROOT/'data/sources')))
 families=dv.calibration_families(g,wl);wlangs=sorted(wl)
 saved=json.loads((P/'lexical_profile/baseline_scorer.json').read_text())
 for name,digest in saved['input_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
 scorer=pmi.Scorer({(a,b):v for a,b,v in saved['scores']})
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
 def selection(retain,minimum):
  best={}
  for doc,words in docs[retain].items():
   n=sum(bool(x) for x in words);gc=gc_of[doc]
   if n>=minimum and (gc not in best or (-n,doc)<(-best[gc][0],best[gc][1])):best[gc]=(n,doc)
  return {gc:doc for gc,(_,doc) in best.items()}
 base_docs=selection(False,20);base={gc:docs[False][d] for gc,d in base_docs.items()}
 assert base==dv.load_wordlists(ROOT/'data',g)
 print('Recomputing baseline crowns using published implementation',flush=True);t=time.monotonic()
 crowns=dv.Crowns(g,base,scorer)
 baseline={n:{**v,'D':round(v['D'],dv.DECIMALS)} for n,v in crowns.divergence().items()}
 assert baseline==nodes,'Baseline crown divergences or pair counts differ from release'
 baseline_seconds=time.monotonic()-t
 print(f'Baseline reproduced exactly: {len(baseline)} nodes, {crowns.n_pairs} pairs, {baseline_seconds:.1f} seconds',flush=True)
 def fingerprints(lists):return {gc:hashlib.sha256(json.dumps(words,separators=(',',':')).encode()).hexdigest() for gc,words in lists.items()}
 fp=fingerprints(base);cache={}
 def key(a,b,hashes):return (a,hashes[a],b,hashes[b])
 baseline_pairs=dv.crown_pairs(g,base);unique=sorted({pair for ps in baseline_pairs.values() for pair in ps})
 kept=[(a,b) for a,b in unique if sum(bool(x) and bool(y) for x,y in zip(base[a],base[b]))>=20]
 values=crowns.components.values();assert len(kept)==len(values)
 for (a,b),v in zip(kept,values):cache[key(a,b,fp)]=None if np.isnan(v) else float(v)
 del crowns
 base_pair_sets={n:set(ps) for n,ps in baseline_pairs.items()}
 condition_specs=[('reference',20,20,False,False),('language15',15,20,False,False),('language25',25,20,False,False),('overlap15',20,15,False,False),('overlap25',20,25,False,False),('joint15',15,15,False,False),('loans_fixed_doculects',20,20,True,True),('loans_reselected',20,20,True,False)]
 results=[]
 original_min=dv.MIN_CONCEPTS
 try:
  # Score at the lowest planned overlap, then enforce each condition explicitly.
  dv.MIN_CONCEPTS=15
  for label,minimum,overlap,retain,fixed in condition_specs:
   t=time.monotonic();selected=base_docs if fixed else selection(retain,minimum)
   lists={gc:docs[retain][d] for gc,d in selected.items()};hashes=fingerprints(lists)
   pairs=dv.crown_pairs(g,lists);unique=sorted({pair for ps in pairs.values() for pair in ps})
   distances={};hits=0;new=0
   for a,b in unique:
    if sum(bool(x) and bool(y) for x,y in zip(lists[a],lists[b]))<overlap:continue
    k=key(a,b,hashes)
    if k in cache:hits+=1
    else:
     cache[k]=dv.distance(lists[a],lists[b],scorer,f'{a}|{b}');new+=1
    if cache[k] is not None:distances[(a,b)]=cache[k]
   measured={}
   for n,ps in pairs.items():
    v=[distances[pair] for pair in ps if pair in distances]
    if v:measured[n]={'D':round(float(np.mean(v)),dv.DECIMALS),'n_pairs':len(v)}
   if label=='reference':assert measured==nodes
   changed_nodes=sum(n not in nodes or measured[n]!=nodes[n] for n in measured)+sum(n not in measured for n in nodes)
   common=sorted(set(base)&set(lists))
   base_changed=sum(set(ps)!=base_pair_sets.get(n,set()) for n,ps in pairs.items())+sum(n not in pairs for n in baseline_pairs)
   (out/f'{label}_nodes.json').write_text(json.dumps(measured)+'\n')
   condition={'condition':label,'min_language_concepts':minimum,'min_shared_concepts':overlap,'retain_flagged_loans':retain,'fixed_doculect_ids':fixed,'languages_with_wordlists':len(lists),'changed_selected_doculects':sum(base_docs[x]!=selected[x] for x in common),'candidate_unique_pairs':len(unique),'defined_unique_pairs':len(distances),'measured_nodes':len(measured),'changed_node_measurements':changed_nodes,'nodes_with_changed_candidate_pair_sample':base_changed,'cache_hits':hits,'new_pair_scores':new}
   print(f'{label}: {len(measured)} measured nodes, {new} newly scored pairs; calibrating',flush=True)
   for rule in ['own','max']:
    env=dv.envelope(g,measured,rule);cal=dv.Calibration(g,env,wl);delta=cal.delta()[0]
    for threshold_label,d in [('fixed_0.75',0.75),('fixed_0.81',0.81),('recalibrated',delta)]:
     part,method=dv.divergence_genera(g,env,d);groups=classes(part);exact={frozenset(s) for s in groups.values()}
     changed={x:frozenset(groups[part[x]])!=frozenset(refsets[ref[x]]) for x in ref}
     inversions=set()
     for n,v in measured.items():
      if v['D']>d:inversions.update(a for a in g.ancestors(n) if a in groups)
     result={**condition,'rule':rule,'threshold':threshold_label,'delta':d,'genera':len(groups),'mean_family_ari':float(np.mean([adjusted_rand_score([wl[x] for x in ls],[part[x] for x in ls]) for ls in families.values()])),'pooled_ari_2233':float(adjusted_rand_score([wl[x] for x in wlangs],[part[x] for x in wlangs])),'ari_with_release':float(adjusted_rand_score([ref[x] for x in sorted(ref)],[part[x] for x in sorted(ref)])),'membership_change_fraction':sum(changed.values())/len(ref),'membership_change_fraction_common_coverage':sum(changed[x] for x in common)/len(common),'genus_id_change_fraction':sum(part[x]!=ref[x] for x in ref)/len(ref),'exact_multi_genus_survival_fraction':sum(frozenset(s) in exact for s in refsets.values() if len(s)>1)/sum(len(s)>1 for s in refsets.values()),'above_threshold_descendant_genera':len(inversions),'genus_method_counts':dict(Counter(method[next(iter(s))] for s in groups.values()))}
     if label=='reference' and rule=='own' and threshold_label=='recalibrated':
      assert d==0.81 and part==ref and round(result['mean_family_ari'],4)==0.6541
     results.append(result)
   condition_seconds=time.monotonic()-t
   for r in results:
    if r['condition']==label:r['condition_seconds']=condition_seconds
   payload={'baseline_exactly_reproduced':True,'baseline_seconds':baseline_seconds,'elapsed_seconds':time.monotonic()-started,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'results':results,'completed_conditions':[s[0] for s in condition_specs[:1+next(i for i,s in enumerate(condition_specs) if s[0]==label)]],'scorer':'fixed published baseline scorer','input_sha256':saved['input_sha256']}
   (out/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
   print(f'Completed {label} in {condition_seconds:.1f} seconds; own delta {next(r["delta"] for r in results if r["condition"]==label and r["rule"]=="own" and r["threshold"]=="recalibrated")}',flush=True)
 finally:dv.MIN_CONCEPTS=original_min
 with (out/'summary.csv').open('w',newline='') as f:
  fields=[k for k,v in results[0].items() if not isinstance(v,dict)]
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(results)
 print(f'Completed all conditions in {time.monotonic()-started:.1f} seconds',flush=True)
if __name__=='__main__':main()
