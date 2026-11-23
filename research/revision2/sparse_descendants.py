"""Diagnose pair support of above-threshold descendants; no new cut rule."""
import csv,json,os,sys
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]/'chl/glottogenera'))
sys.path.insert(0,str(ROOT/'src'))
from glottogenera.glottolog import Glottolog
from glottogenera import divergence as dv

def read(n):
 with (ROOT/'data'/n).open() as f:return list(csv.DictReader(f,delimiter='\t'))
g=Glottolog.load(); nodes={r['node']:r for r in read('nodes.tsv')}
summary={r['genus_id']:r for r in read('genera_summary.tsv')}
above=defaultdict(list)
for n,r in nodes.items():
 if float(r['crown_divergence'])>0.81:
  for a in g.ancestors(n):
   if a in summary:above[a].append(r)
rows=[]
for genus,offending in above.items():
 driver=max(offending,key=lambda r:float(r['crown_divergence']))
 rows.append({'genus_id':genus,'genus':summary[genus]['genus_name'],'family':summary[genus]['family'],'languages':int(summary[genus]['n_languages']),'own_divergence':summary[genus]['crown_divergence'],'own_pairs':summary[genus]['crown_pairs'],'offending_nodes':len(offending),'maximum_offending_pairs':max(int(r['crown_pairs']) for r in offending),'maximum_descendant_divergence':float(driver['crown_divergence']),'driver_node':driver['node'],'driver_pairs':int(driver['crown_pairs']),'offending_node_ids':';'.join(sorted(r['node'] for r in offending))})
rows.sort(key=lambda r:-r['languages'])
assert len(rows)==27 and sum(r['languages'] for r in rows)==1147
cutoffs={str(k):{'genera_with_all_offending_nodes_at_most_k_pairs':sum(r['maximum_offending_pairs']<=k for r in rows),'languages_in_those_genera':sum(r['languages'] for r in rows if r['maximum_offending_pairs']<=k)} for k in [1,2,5,10,20,50,100,200]}
result={'threshold':0.81,'genera':27,'languages':1147,'cutoff_diagnostics':cutoffs,'rows':rows,'interpretation':'Pair counts describe measurement support, not statistical significance. Screening sparse descendants is a diagnostic; it does not validate a modified rule or identify noisy estimates.'}
out=P/'sparse_descendants';out.mkdir(exist_ok=True)
(out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
with (out/'genera.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
print(json.dumps({'genera':27,'languages':1147,'cutoffs':cutoffs},indent=2))
