"""Inventory sensitivity inputs and profile baseline training and pair scoring.

Writes only revision2/lexical_profile; does not run the release pipeline.
"""
import csv,hashlib,json,os,random,resource,sys,time
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera import divergence as dv,pmi
from glottogenera.glottolog import Glottolog

def main():
 out=P/'lexical_profile';out.mkdir(exist_ok=True)
 started=time.monotonic();g=Glottolog.load();inside={r['glottocode'] for r in g.in_scope_languages()}
 with (ROOT/'data/sources/asjp_languages.csv').open() as f:
  gc_of={r['ID']:r['Glottocode'] for r in csv.DictReader(f) if r['Glottocode'] in inside}
 docs={False:{},True:{}};loan_forms=0;loan_docs=set();loan_languages=set()
 with (ROOT/'data/sources/asjp_forms.csv').open() as f:
  for r in csv.DictReader(f):
   doc=r['Language_ID'];i=dv.CORE_INDEX.get(r['Parameter_ID'])
   if doc not in gc_of or i is None:continue
   form=dv.clean_asjp(r.get('Form') or '')
   if not form:continue
   loan=r.get('Loan')=='true'
   if loan:loan_forms+=1;loan_docs.add(doc);loan_languages.add(gc_of[doc])
   for retain in [False,True]:
    if loan and not retain:continue
    docs[retain].setdefault(doc,[[] for _ in range(dv.K)])[i].append(form)
 def select(retain,minimum):
  best={}
  for doc,words in docs[retain].items():
   n=sum(bool(x) for x in words);gc=gc_of[doc]
   if n>=minimum and (gc not in best or (-n,doc)<(-best[gc][0],best[gc][1])):best[gc]=(n,doc)
  return best
 choices={}
 for retain in [False,True]:
  for minimum in [15,20,25]:
   choices[(retain,minimum)]=select(retain,minimum)
 base=choices[(False,20)];lists={gc:docs[False][doc] for gc,(_,doc) in base.items()}
 assert lists==dv.load_wordlists(ROOT/'data',g)
 condition_rows=[]
 for (retain,minimum),selection in choices.items():
  common=set(base)&set(selection)
  condition_rows.append({'retain_flagged_loans':retain,'minimum_language_concepts':minimum,'languages':len(selection),'new_languages':len(set(selection)-set(base)),'lost_languages':len(set(base)-set(selection)),'changed_doculects_on_common_languages':sum(base[x][1]!=selection[x][1] for x in common)})
 profile={'input_inventory_seconds':time.monotonic()-started,'loan_inventory':{'clean_flagged_core_forms_in_scope_all_doculects':loan_forms,'affected_doculects':len(loan_docs),'affected_languages':len(loan_languages)},'language_coverage_conditions':condition_rows,'baseline_languages':len(lists)}
 (out/'inventory.json').write_text(json.dumps(profile,indent=2)+'\n')
 with (out/'selected_doculects.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['retain_flagged_loans','minimum_language_concepts','glottocode','doculect','core_concepts'])
  for (retain,minimum),selection in choices.items():
   for gc,(n,doc) in sorted(selection.items()):w.writerow([retain,minimum,gc,doc,n])
 print(json.dumps(profile,indent=2),flush=True)
 hashes={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['data/sources/asjp_languages.csv','data/sources/asjp_forms.csv','src/glottogenera/pmi.py']}
 scorer_path=out/'baseline_scorer.json'
 if scorer_path.exists():
  saved=json.loads(scorer_path.read_text());assert saved['input_sha256']==hashes
  scorer=pmi.Scorer({(a,b):v for a,b,v in saved['scores']});training=saved['training_metadata'];training_seconds=saved['training_seconds']
  print('Reusing verified locally trained baseline scorer',flush=True)
 else:
  print('Training baseline scorer with published settings',flush=True);t=time.monotonic()
  scorer,training=pmi.train(lists,g);training_seconds=time.monotonic()-t
  saved={'input_sha256':hashes,'training_seconds':training_seconds,'training_metadata':training,'scores':[[a,b,v] for (a,b),v in sorted(scorer.table.items())]}
  scorer_path.write_text(json.dumps(saved,indent=2)+'\n')
 print('Baseline training seconds',training_seconds,flush=True)
 t=time.monotonic();pairs=dv.crown_pairs(g,lists);unique=sorted({pair for ps in pairs.values() for pair in ps});pair_selection_seconds=time.monotonic()-t
 sample=sorted(random.Random(20261120).sample(unique,min(200,len(unique))))
 t=time.monotonic();values=[dv.distance(lists[a],lists[b],scorer,f'{a}|{b}') for a,b in sample];sample_seconds=time.monotonic()-t
 profile.update({'training_seconds':training_seconds,'training_metadata':training,'pair_selection_seconds':pair_selection_seconds,'candidate_unique_pairs':len(unique),'sample_pairs':len(sample),'sample_defined_pairs':sum(v is not None for v in values),'sample_pair_scoring_seconds':sample_seconds,'rough_full_pair_seconds':sample_seconds*len(unique)/len(sample),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'input_sha256':hashes,'caution':'Pair timing is an extrapolation from 200 sampled pairs, not a complete pipeline runtime. No sensitivity partition is computed in this profile.'})
 (out/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
 print(json.dumps(profile,indent=2),flush=True)
if __name__=='__main__':main()
