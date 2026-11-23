"""Descriptive check of the distance screen before/after Kogan exclusion.

Optional historical exports must be supplied separately; no source lacking
established redistribution permission or its pair rows is redistributed.
"""
import argparse,csv,gzip,hashlib,json,os
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GLOTTOGENERA',P.parents[2]))
MEASURES=['asjp:pmi-asymcat-smoothed','asjp:pmi','asjp:ldnd (released)']

def calculate(path,exclude):
    grouped=defaultdict(list)
    with gzip.open(path,'rt',newline='') as f:
        for row in csv.DictReader(f):
            if row['evidence']=='cognates' and not(exclude and row['dataset_or_node']=='kogansemitic'):
                grouped[row['dataset_or_node']].append(row)
    results=[]
    for measure in MEASURES:
        values=[]
        for name,rows in grouped.items():
            pairs=[(float(r['cognate_distance']),float(r[measure+' normalized'])) for r in rows if r[measure+' normalized']]
            if len(pairs)>=30:values.append({'dataset':name,'pairs':len(pairs),'rho':float(spearmanr(*zip(*pairs)).statistic)})
        results.append({'measure':measure,'mean_within_dataset_spearman':float(np.mean([x['rho'] for x in values])),'qualifying_datasets':len(values),'per_dataset':values})
    return results

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--historical-export',type=Path)
    args=parser.parse_args()
    current=ROOT/'research/divergence/results/screen_pairs.csv.gz'
    output={'without_kogan':calculate(current,True),'redistributed_export_sha256':hashlib.sha256(current.read_bytes()).hexdigest(),'precision':'Calculated from archived six-significant-digit pair values; descriptive sensitivity, not a new training experiment or estimator-isolation test.'}
    if args.historical_export:
        output['historical_full']=calculate(args.historical_export,False)
        assert calculate(args.historical_export,True)==output['without_kogan']
    (P/'screen_exclusion_results.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({key:[{'measure':r['measure'],'rho':r['mean_within_dataset_spearman'],'datasets':r['qualifying_datasets']} for r in output[key]] for key in ['without_kogan','historical_full'] if key in output},indent=2))
