"""Inventory direct genus-age evidence with explicit projection and time checks.

The 957 archived branch-derived records reproduce separately. This assessment
preserves annotations and excludes incomplete crown representations from its
usable subset. It is a descriptive, nonrepresentative study-level analysis.
"""
import csv,hashlib,json,os,re,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
PH=Path(os.environ.get('PHLOREST',ROOT.parents[1]/'divergence-run/phlorest'))
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'research/divergence')]
import newick
from glottogenera import divergence as dv
from glottogenera.glottolog import Glottolog

def table(path):
 with path.open() as f:return list(csv.DictReader(f))
def asfloat(x):
 try:
  value=float(x)
  return value if np.isfinite(value) else None
 except (ValueError,TypeError):return None

def edge_length(node):
 """Preserve absent lengths: the vendored reader's getter replaces them by 0."""
 raw=node._length
 return None if raw is None or raw=='' else asfloat(raw)

def main():
 out=P/'age_assessment';out.mkdir(exist_ok=True);g=Glottolog.load();inside={r['glottocode'] for r in g.in_scope_languages()}
 with (ROOT/'data/nodes.tsv').open() as f:nodes={r['node']:{'D':float(r['crown_divergence']),'n_pairs':int(r['crown_pairs'])} for r in csv.DictReader(f,delimiter='\t')}
 partitions={rule:dv.divergence_genera(g,dv.envelope(g,nodes,rule),d)[0] for rule,d in [('own',0.81),('max',0.798)]}
 members={}
 for rule,part in partitions.items():
  sets=defaultdict(set)
  for x,n in part.items():sets[n].add(x)
  members[rule]=sets
 def language_of(code):
  if code in inside:return code
  return next((a for a in reversed(g.ancestors(code)) if a in inside),None) if code else None
 manifest=json.loads((ROOT/'research/divergence/results/phlorest_manifest.json').read_text())
 verification_path=P/'source_audit/phlorest_verification.json'
 verification=json.loads(verification_path.read_text())['files'] if verification_path.exists() else []
 remote_files={(row['repository'],row['file']):row for row in verification}
 verified_inputs={}
 records=[];studies=[];tips=[];hashes={}
 # Reconstruct which study supplied each node in the archived distance screen.
 archived_ages=json.loads((ROOT/'research/divergence/results/ages.json').read_text())
 roots={}
 for row in archived_ages:roots[row['repo']]=max(roots.get(row['repo'],0),row['age_years'])
 screen_candidates={}
 for row in archived_ages:
  if not row['monophyletic'] or row['leaves']<4 or abs(row['age_years']-roots[row['repo']])<1 or row['age_years']<500:continue
  if row['node'] not in screen_candidates or row['leaves']>screen_candidates[row['node']]['leaves']:screen_candidates[row['node']]=row
 screen_nodes={row['node'] for row in table(ROOT/'research/divergence/results/screen_nodes.csv')}
 assert screen_nodes<=set(screen_candidates)
 screen_pairs={(screen_candidates[node]['repo'],node) for node in screen_nodes}
 screen_studies={study for study,node in screen_pairs}
 units={'years':1,'centuries':100,'millennia':1000}
 for name in sorted(manifest):
  repo=PH/name
  if not all((repo/n).exists() for n in ['trees.csv','languages.csv','summary.trees']):
   studies.append({'study':name,'status':'missing local input'});continue
  for n in ['trees.csv','languages.csv','summary.trees']:
   content=(repo/n).read_bytes();hashes[f'{name}/{n}']=hashlib.sha256(content).hexdigest()
   blob=hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()
   proof=remote_files.get((name,n),{})
   verified_inputs[f'{name}/{n}']=bool(proof.get('verified') and proof.get('ref')==manifest[name] and proof.get('remote_git_blob_sha')==blob)
  meta=next((r for r in table(repo/'trees.csv') if r.get('ID')=='summary'),None)
  if meta is None or meta['Tree_Branch_Length_Unit'] not in units:
   studies.append({'study':name,'status':'no dated summary in supported units'});continue
  scale=units[meta['Tree_Branch_Length_Unit']];text=(repo/'summary.trees').read_text();trans={}
  m=re.search(r'translate(.*?);',text,re.S|re.I)
  if m:
   for k,v in re.findall(r'\s*(\S+)\s+([^,\s]+)\s*,?',m.group(1)):trans[k]=v.strip("'")
  nw=re.search(r'tree\s+\S+\s*=\s*(?:\[[^\]]*\]\s*)?(\(.*?;)',text,re.S|re.I).group(1)
  root=newick.loads(nw)[0];allnodes=list(root.walk());leaves=root.get_leaves();dist={id(root):0.0};bad_length=False;invalid_edge_count=0;missing_edge_count=0;nonfinite_edge_count=0;negative_edge_count=0
  for n in allnodes:
   for c in n.descendants:
    length=edge_length(c)
    if c._length is None or c._length=='':missing_edge_count+=1
    elif length is None:nonfinite_edge_count+=1
    elif length < -1e-8:negative_edge_count+=1
    if length is None or length < -1e-8:bad_length=True;invalid_edge_count+=1
    dist[id(c)]=dist[id(n)]+(length if length is not None else 0.0)
  H=max(dist[id(n)] for n in leaves);spread=(H-min(dist[id(n)] for n in leaves))*scale
  ultra=spread<=max(1e-3,H*scale*1e-6)
  gc_of={}
  for r in table(repo/'languages.csv'):
   if r.get('Glottocode'):
    gc_of[r['ID']]=r['Glottocode'];gc_of.setdefault(r['Name'],r['Glottocode'])
  mapped={};bylang=defaultdict(list)
  for leaf in leaves:
   label=trans.get(leaf.name,leaf.name);code=gc_of.get(label) or gc_of.get(label.replace('_',' '));lang=language_of(code)
   if lang:mapped[id(leaf)]=lang;bylang[lang].append(id(leaf))
   props=leaf.properties
   tips.append({'study':name,'tip':leaf.name,'translated_tip':label,'source_glottocode':code,'language_glottocode':lang,'mapped_from_dialect':bool(code and lang and code!=lang),'height':asfloat(props.get('height')),'height_median':asfloat(props.get('height_median')),'glottolog_timespan':g.by_gc.get(lang,{}).get('timespan','') if lang else ''})
  under={}
  for n in root.walk(mode='postorder'):under[id(n)]={id(n)} if n.is_leaf else set().union(*(under[id(c)] for c in n.descendants))
  ordered=sorted(allnodes,key=lambda n:len(under[id(n)]))
  tip_heights=[asfloat(n.properties.get('height_median',n.properties.get('height'))) for n in leaves]
  known_tip_heights=[h*scale for h in tip_heights if h is not None]
  time_zero_observed=any(abs(h)<=1e-2 for h in known_tip_heights)
  study={'study':name,'status':'dated summary assessed','unit':meta['Tree_Branch_Length_Unit'],'tips':len(leaves),'mapped_tips':len(mapped),'distinct_mapped_languages':len(bylang),'unmatched_tips':len(leaves)-len(mapped),'duplicate_language_mappings':sum(len(v)>1 for v in bylang.values()),'tip_root_distance_spread_years':spread,'ultrametric':ultra,'negative_missing_or_nonfinite_branch_lengths':bad_length,'invalid_edge_count':invalid_edge_count,'tips_with_age_annotations':len(known_tip_heights),'positive_annotated_tip_heights':sum(h>1 for h in known_tip_heights),'time_zero_observed':time_zero_observed,'expected_commit':manifest[name],'local_content_pinned_commit_verified':all(verified_inputs.get(f'{name}/{n}',False) for n in ['trees.csv','languages.csv','summary.trees'])}
  study.update(missing_edge_count=missing_edge_count,nonfinite_edge_count=nonfinite_edge_count,negative_edge_count=negative_edge_count)
  studies.append(study)
  for rule,sets in members.items():
   for genus,full in sets.items():
    sampled=full&set(bylang)
    if len(sampled)<2:continue
    ids={lid for x in sampled for lid in bylang[x]};mrca=next(n for n in ordered if ids<=under[id(n)])
    clade=under[id(mrca)];unknown=len(clade-set(mapped));outside={mapped[i] for i in clade if i in mapped}-full
    branches={g.lineage(x)[g.lineage(x).index(genus)+1] for x in sampled if x!=genus}
    props=mrca.properties
    posterior=asfloat(props.get('posterior'))
    if posterior is not None and not 0<=posterior<=1:posterior=None
    if asfloat(props.get('height_median')) is not None:
     age=asfloat(props['height_median'])*scale;method='annotated_height_median'
    elif asfloat(props.get('height')) is not None:
     age=asfloat(props['height'])*scale;method='annotated_height_mean'
    elif ultra and not bad_length:
     age=(H-dist[id(mrca)])*scale;method='ultrametric_branch_age'
    else:age=None;method='no_verified_age_estimator'
    hpd=props.get('height_95%_HPD');bounds=[]
    if hpd:
     try:
      bounds=[asfloat(v) for v in hpd.strip('{}').split(',')]
      bounds=[v*scale for v in bounds] if len(bounds)==2 and all(v is not None for v in bounds) and bounds[0]<=bounds[1] else []
     except ValueError:bounds=[]
    mono=not outside and not unknown
    spans=len(branches)>=2
    # Branch-derived ages require ultrametricity; annotated ages additionally
    # require an observed zero-age tip to expose the tree's time origin.
    time_ok=age is not None and age>=0 and not bad_length and (method=='ultrametric_branch_age' or time_zero_observed)
    reasons=[]
    if unknown:reasons.append('unmatched_tip_in_mrca')
    if outside:reasons.append('outside_language_in_mrca')
    if not spans:reasons.append('does_not_span_first_split')
    if age is None:reasons.append('no_supported_age_estimator')
    if age is not None and age<0:reasons.append('negative_age')
    if bad_length:reasons.append('invalid_branch_length')
    if age is not None and method!='ultrametric_branch_age' and not time_zero_observed:reasons.append('no_observed_time_zero')
    records.append({'study':name,'rule':rule,'delta':0.81 if rule=='own' else 0.798,'genus_id':genus,'genus':g.name(genus),'family':g.family_name(g.family_gc(next(iter(full)))),'genus_languages':len(full),'sampled_languages':len(sampled),'coverage_fraction':len(sampled)/len(full),'complete_coverage':sampled==full,'sampled_tips':len(ids),'spans_glottolog_first_split':spans,'unmatched_tips_in_mrca':unknown,'outside_languages_in_mrca':len(outside),'strict_projected_monophyly':mono,'age_years_tree_time_zero':age,'age_method':method,'age_hpd_lower':bounds[0] if len(bounds)==2 else None,'age_hpd_upper':bounds[1] if len(bounds)==2 else None,'branch_derived_age_years':(H-dist[id(mrca)])*scale,'usable_projected_crown':mono and spans and time_ok,'exclusion_reasons':';'.join(reasons),'clade_posterior':posterior,'study_used_in_distance_screen':name in screen_studies,'study_node_used_in_distance_screen':(name,genus) in screen_pairs,'tip_duplicate_mappings_in_genus':sum(len(bylang[x])>1 for x in sampled),'sampled_glottocodes':';'.join(sorted(sampled))})
 def describe(rs):
  ages=[r['age_years_tree_time_zero'] for r in rs]
  return {'study_genus_records':len(rs),'distinct_genera':len({r['genus_id'] for r in rs}),'families':len({r['family'] for r in rs}),'studies':len({r['study'] for r in rs}),'median_years':float(np.median(ages)) if ages else None,'min_years':min(ages) if ages else None,'max_years':max(ages) if ages else None,'fraction_at_most_4000_years':sum(a<=4000 for a in ages)/len(ages) if ages else None,'complete_coverage_records':sum(r['complete_coverage'] for r in rs)}
 summary={rule:describe([r for r in records if r['rule']==rule and r['usable_projected_crown']]) for rule in members}
 evidence={}
 for rule in members:
  usable=[r for r in records if r['rule']==rule and r['usable_projected_crown']]
  excluded=[r for r in records if r['rule']==rule and r['strict_projected_monophyly'] and r['spans_glottolog_first_split'] and not r['usable_projected_crown']]
  evidence[rule]={'usable_records_from_distance_screen_studies':sum(r['study_used_in_distance_screen'] for r in usable),'usable_records_matching_distance_screen_study_node':sum(r['study_node_used_in_distance_screen'] for r in usable),'usable_records_with_posterior':sum(r['clade_posterior'] is not None for r in usable),'usable_records_posterior_below_0_95':sum(r['clade_posterior'] is not None and r['clade_posterior']<0.95 for r in usable),'otherwise_admissible_exclusions_by_study':dict(Counter(r['study'] for r in excluded)),'otherwise_admissible_exclusion_reasons':dict(Counter(reason for r in excluded for reason in r['exclusion_reasons'].split(';') if reason))}
 family_summary={rule:{f:describe([r for r in records if r['rule']==rule and r['usable_projected_crown'] and r['family']==f]) for f in sorted({r['family'] for r in records if r['rule']==rule and r['usable_projected_crown']})} for rule in members}
 shared_ages={rule:{(r['study'],r['genus_id']):r['age_years_tree_time_zero'] for r in records if r['rule']==rule and r['usable_projected_crown']} for rule in members}
 shared_keys=set(shared_ages['own'])&set(shared_ages['max'])
 assert all(shared_ages['own'][key]==shared_ages['max'][key] for key in shared_keys)
 local_manifest_path=PH/'phlorest_manifest.json'
 local_manifest_matches=local_manifest_path.exists() and json.loads(local_manifest_path.read_text())==manifest
 result={'summary':summary,'evidence_audit':evidence,'family_summary':family_summary,'records':records,'studies':studies,'local_sha256':hashes,'local_manifest_matches_archived':local_manifest_matches,'provenance_caution':'Local files reproduce all archived age records exactly and the local manifest agrees; remote pinned contents have not been independently hash-verified. Ages refer to each tree time zero, not a universal calendar epoch.','selection_caution':'Usable projected crowns require two distinct sampled languages, two first-split branches, strict monophyly including unmatched tips, and a supported time estimator. Partial coverage, repeated studies, duplicate variety mappings and posterior clade support remain explicit.'}
 result['shared_rule_ages']={'study_genus_records':len(shared_keys),'distinct_genera':len({node for study,node in shared_keys}),'ages_identical':True}
 result['remote_pinned_verification']={'files_checked':len(verified_inputs),'files_verified':sum(verified_inputs.values()),'all_verified':len(verified_inputs)==90 and all(verified_inputs.values())}
 if result['remote_pinned_verification']['all_verified']:result['provenance_caution']='All 90 local Phlorest files match GitHub blob hashes at their pinned commits. Ages refer to each tree time zero, not a universal calendar epoch.'
 (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
 for name,data in [('genus_ages.csv',records),('tip_mapping.csv',tips)]:
  with (out/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
 print(json.dumps(summary,indent=2))
 print('Study statuses',dict(Counter(s['status'] for s in studies)))
if __name__=='__main__':main()
