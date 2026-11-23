"""Write resolution summaries and family coverage strata from saved trees."""
import csv,json,os,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[3]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera import tree,divergence as dv
from glottogenera.glottolog import Glottolog
r=json.loads((P/'results.json').read_text());assert r['completed_conditions']==6 and len(r['results'])==36
g=Glottolog.load();original=g.tree();wl=dv.load_wordlists(ROOT/'data',g)
with (ROOT/'data/genera.tsv').open() as f:reference={x['glottocode']:x['genus_id'] for x in csv.DictReader(f,delimiter='\t')}
def groups(part):
 out=defaultdict(set)
 for x,n in part.items():out[n].add(x)
 return out
refsets=groups(reference);families=defaultdict(list)
for x in reference:families[g.family_gc(x)].append(x)
eligible={n for n in original.parent if original.parent[n] is not None and len(original.children.get(n,[]))>=2 and n not in reference}
active=[f for f,ls in families.items() if any(original.root(n)==f for n in eligible)]
depths={f:float(np.mean([len(original.lineage(x))-1 for x in ls])) for f,ls in families.items()}
cut=float(np.median([depths[f] for f in active]));family_rows=[];strata=[];losses=[]
original_clades={frozenset(ls) for ls in original.leaves_below().values() if len(ls)>1}
for c in r['contractions']:
 name=c['condition'];removed=set(c['removed_nodes']);t=tree.Tree(json.loads((P/f'{name}_parent.json').read_text()),original.leaves);nodes=json.loads((P/f'{name}_nodes.json').read_text())
 retained_clades={frozenset(ls) for ls in t.leaves_below().values() if len(ls)>1}
 losses.append({'condition':name,'fraction_of_eligible_node_ids':c['fraction'],'seed':c['seed'],'node_ids_removed':len(removed),'distinct_nontrivial_clades_lost':len(original_clades-retained_clades)})
 result=next(x for x in r['results'] if x['condition']==name and x['rule']=='own' and x['threshold']=='recalibrated')
 part=tree.genera(t,tree.cut_values(t,nodes,'own'),result['delta'])[0];sets=groups(part)
 changed={x:sets[part[x]]!=refsets[reference[x]] for x in reference}
 for f,ls in families.items():
  covered=sum(x in wl for x in ls);ef=[n for n in eligible if original.root(n)==f]
  family_rows.append({'condition':name,'family_id':f,'family':g.name(f),'languages':len(ls),'covered_languages':covered,'coverage_fraction':covered/len(ls),'eligible_nodes':len(ef),'removed_nodes':sum(n in removed for n in ef),'original_mean_leaf_depth':depths[f],'contracted_mean_leaf_depth':float(np.mean([len(t.lineage(x))-1 for x in ls])),'languages_changing_membership':sum(changed[x] for x in ls),'membership_change_fraction':sum(changed[x] for x in ls)/len(ls)})
 for axis in ['coverage','depth']:
  for label in ['lower','higher']:
   fs=[f for f in active if (sum(x in wl for x in families[f])/len(families[f])<0.75 if axis=='coverage' else depths[f]<cut)==(label=='lower')]
   ls=[x for f in fs for x in families[f]]
   strata.append({'condition':name,'axis':axis,'stratum':label,'cutoff':0.75 if axis=='coverage' else cut,'families':len(fs),'languages':len(ls),'language_weighted_membership_change_fraction':sum(changed[x] for x in ls)/len(ls) if ls else None})
for name,data in [('all_family_contractions.csv',family_rows),('own_recalibrated_strata.csv',strata),('distinct_clade_losses.csv',losses)]:
 with (P/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
lines=['# Sensitivity to tree resolution','',
'Six controlled perturbations contract 10% or 25% of eligible nonroot branching node IDs, using three deterministic seeds per level. All languages and family boundaries remain fixed. Unary nodes themselves are excluded, but four eligible branching nodes have unary parents; contracting one can preserve its descendant leaf set at that parent. Node removals therefore slightly exceed distinct clades lost. Every changed child-branch configuration has crown divergence recomputed from lexical distances; original node divergences are not copied onto changed branch configurations.','',
'## Recalibrated partitions','',
'Changed membership is relative to the uncontracted partition under the same rule, with each independently recalibrated. This avoids treating the baseline difference between own and max as an effect of contraction. Mean family ARI uses the original 49 families.','',
'| Removed branching nodes | Seed | Rule | Delta | Genera | Mean family ARI | Languages changing membership |',
'|---|---:|---|---:|---:|---:|---:|']
for x in r['results']:
 if x['threshold']=='recalibrated':lines.append(f"| {int(x['fraction']*100)}% | {x['seed']} | {x['rule']} | {x['delta']:.3f} | {x['genera']:,} | {x['mean_family_ari']:.4f} | {100*x['membership_change_fraction_vs_same_rule_baseline']:.2f}% |")
lines+=['',
f"The eligible set contains {r['eligible_nodes']:,} nodes. Each 10% perturbation removes 440, and each 25% perturbation removes 1,099. The baseline crown values reproduce exactly before perturbation. Leaf identities, roots and the restriction of each ancestral path to retained nodes are asserted for every contracted tree.",'',
'## Nodes removed and distinct clades lost','',
'| Condition | Node IDs removed | Distinct nontrivial clades lost |','|---|---:|---:|']
for row in losses:lines.append(f"| {row['condition']} | {row['node_ids_removed']} | {row['distinct_nontrivial_clades_lost']} |")
lines+=['',
'## Interpretation','',
'Under own, contracting 10% of branching nodes changes membership for 9.28–13.04% of languages after recalibration; contracting 25% changes 19.55–40.27%. The most pronounced case selects delta 0.746, illustrating that topology changes can move calibration to the lower part of the plateau. Both rules are sensitive, and the small set of random contractions does not identify a consistently superior rule.','',
'This supports explicitly describing the release as a combination of expert tree structure and lexical cutting. The perturbations remove possible clades and also change the cross-branch pairs defining crown divergence. Consequently, these changes reflect both the available grouping units and their measurements. They are not a test of whether the contracted trees are historically correct or a realistic posterior distribution over genealogies.','',
'Only three seeds were used at each contraction level. The observed ranges are descriptive, not confidence intervals. Random contraction across all eligible nodes gives large resolved families more opportunities for contraction; it does not recreate a controlled documentation process.','',
'## Family coverage and resolution','',
f"all_family_contractions.csv records language coverage, eligible and removed nodes, original and contracted mean leaf depth, and membership changes for every family. own_recalibrated_strata.csv gives descriptive summaries among families with at least one eligible node, split at 75% lexical coverage and at median original family mean depth {cut:.3f}. These strata were added for diagnosis, not used to choose a rule or threshold. They are descriptive and potentially confounded by family size and classification structure.",'',
'## Computation','',
f"The run took {r['elapsed_seconds']:.1f} seconds with peak resident memory approximately {r['peak_rss_kib']/1024:.0f} MiB. Pair distances are cached only within this fixed-wordlist, fixed-scorer experiment. summary.csv and results.json also retain fixed delta 0.75 and 0.81 results. Each contracted parent table and its rounded crown measurements are saved for reproduction. Run ../tree_resolution.py, then this summarizer. The manuscript and release remain unchanged.",'']
(P/'report.md').write_text('\n'.join(lines))
print('Verified six contractions and wrote report and family strata.')
