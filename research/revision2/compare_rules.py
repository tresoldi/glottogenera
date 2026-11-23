"""Compare rule and calibration choices without modifying release artifacts.

Run with the dataset checkout's Python. Outputs live beside this script.
"""
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from collections import Counter, defaultdict

import numpy as np
from sklearn.metrics import adjusted_rand_score

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('GLOTTOGENERA', HERE.parents[2] / 'chl/glottogenera'))
sys.path.insert(0, str(ROOT / 'src'))
from glottogenera import divergence as dv
from glottogenera.glottolog import Glottolog
from glottogenera.wals import load_wals, wals_eval_set

def read(name):
    with (ROOT / 'data' / name).open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

def ari(reference, partition, leaves):
    return float(adjusted_rand_score([reference[x] for x in leaves], [partition[x] for x in leaves]))

def choose_two(x):
    x = np.asarray(x, dtype=np.float64)
    return np.sum(x * (x - 1) / 2)

def pooled_without_families(reference, partition, leaves, family_names, family_of):
    """Exact pooled ARI for all leaves and after removing each requested family.

    Use contingency sufficient statistics rather than recomputing sklearn ARI
    for every fold. Handles labels shared across Glottolog families.
    """
    a = {v:i for i,v in enumerate(sorted({reference[x] for x in leaves}))}
    b = {v:i for i,v in enumerate(sorted({partition[x] for x in leaves}))}
    ai = np.array([a[reference[x]] for x in leaves])
    bi = np.array([b[partition[x]] for x in leaves])
    shape = (len(a),len(b))
    full = np.bincount(ai * shape[1] + bi, minlength=shape[0]*shape[1]).reshape(shape)
    family = np.array([family_of(x) for x in leaves])
    def score(c):
        n = c.sum()
        total = n * (n-1) / 2
        if not total:
            return 1.0
        cells, rows, cols = choose_two(c), choose_two(c.sum(axis=1)), choose_two(c.sum(axis=0))
        expected = rows * cols / total
        denom = (rows+cols)/2 - expected
        return 1.0 if denom == 0 else float((cells-expected)/denom)
    out = [score(full)]
    for f in family_names:
        sel = family == f
        removed = np.bincount(ai[sel]*shape[1]+bi[sel],minlength=shape[0]*shape[1]).reshape(shape)
        out.append(score(full-removed))
    return np.array(out)

def main():
    started = time.monotonic()
    out = HERE / 'comparison'
    out.mkdir(exist_ok=True)
    g = Glottolog.load()
    wl = dv.genealogical_wals(wals_eval_set(g, load_wals(ROOT / 'data/sources')))
    leaves = sorted(r['glottocode'] for r in read('genera.tsv'))
    release = {r['glottocode']:r['genus_id'] for r in read('genera.tsv')}
    release_sets = defaultdict(set)
    for x,n in release.items(): release_sets[n].add(x)
    release_members = {x:frozenset(release_sets[release[x]]) for x in leaves}
    measured = {r['node']:{'D':float(r['crown_divergence']),'n_pairs':int(r['crown_pairs'])} for r in read('nodes.tsv')}
    families = dv.calibration_families(g,wl)
    names = list(families)
    sizes = np.array([len(families[f]) for f in names])
    eval49 = sorted(x for ls in families.values() for x in ls)
    all_wals = sorted(wl)
    assert len(eval49)==1704 and len(all_wals)==2233
    grid = list(dv.DELTA_GRID)
    rows, folds, per_family = [], [], []
    curves = {}
    for rule in ['own','max']:
        print(f'Computing {rule} calibration curves',flush=True)
        env = dv.envelope(g,measured,rule)
        cal = dv.Calibration(g,env,wl)
        assert cal.names == names
        # Only evaluate partitions at grid points where the WALS labels change.
        last_key, last_curve = None,None
        pooled = []
        for d in grid:
            part = dv.divergence_genera(g,env,d,all_wals)[0]
            key = tuple(part[x] for x in all_wals)
            if key != last_key:
                last_curve = pooled_without_families(wl,part,all_wals,names,g.family_gc)
                # Verify the custom statistic against sklearn on all samples and one excluded family.
                assert abs(last_curve[0]-ari(wl,part,all_wals)) < 1e-10
                omitted = [x for x in all_wals if g.family_gc(x)!=names[0]]
                assert abs(last_curve[1]-ari(wl,part,omitted)) < 1e-10
                last_key = key
            pooled.append(last_curve)
        pooled = np.array(pooled).T
        objectives = {
            'equal_family':cal.objective(),
            'families_at_least_10_languages':cal.objective(np.flatnonzero(sizes>=10)),
            'language_weighted_family':cal.objective(weights=sizes),
            'pooled_all_wals':pooled[0],
        }
        curves[rule] = {'grid':grid,'family_names':names,'family_ari':cal.ari.tolist(),'objectives':{k:v.tolist() for k,v in objectives.items()}}
        criteria = ['fixed_0.75','fixed_0.81',*objectives]
        for criterion in criteria:
            held = []
            oof = {}
            if criterion.startswith('fixed_'):
                d = float(criterion.split('_')[1])
                tied = [d]
            else:
                d,tied = cal.choose(objectives[criterion],dv.SMOOTHING,grid)
                for i,f in enumerate(names):
                    idx = np.arange(len(names)); idx=idx[idx!=i]
                    if criterion=='equal_family': objective=cal.objective(idx)
                    elif criterion=='families_at_least_10_languages': objective=cal.objective(idx[sizes[idx]>=10])
                    elif criterion=='language_weighted_family': objective=cal.objective(idx,weights=sizes[idx])
                    else: objective=pooled[i+1]
                    fd,_=cal.choose(objective,dv.SMOOTHING,grid)
                    fp=dv.divergence_genera(g,env,fd,families[f])[0]
                    score=ari(wl,fp,families[f]); held.append(score)
                    oof.update(fp)
                    folds.append({'rule':rule,'criterion':criterion,'family_id':f,'family':g.name(f),'languages':len(families[f]),'delta':fd,'ari':score})
            part,method = dv.divergence_genera(g,env,d)
            sets=defaultdict(set)
            for x,n in part.items(): sets[n].add(x)
            exact={frozenset(s) for s in sets.values()}
            inversions=set()
            for n,m in measured.items():
                if m['D']>d:
                    inversions.update(a for a in g.ancestors(n) if a in sets)
            genus_methods=Counter(method[next(iter(s))] for s in sets.values())
            inherited=sum(method[next(iter(s))]=='divergence' and n not in measured for n,s in sets.items())
            result={'rule':rule,'criterion':criterion,'delta':d,'tied_deltas':tied,'genera':len(sets),
                'mean_family_ari':float(np.mean([ari(wl,part,ls) for ls in families.values()])),
                'pooled_ari_1704':ari(wl,part,eval49),'pooled_ari_2233':ari(wl,part,all_wals),
                'held_out_mean_family_ari':float(np.mean(held)) if held else None,
                'out_of_fold_pooled_ari_1704':ari(wl,oof,eval49) if held else None,
                'genus_method_counts':dict(genus_methods),'inherited_value_genera':inherited,
                'directly_measured_genera':genus_methods['divergence']-inherited,
                'above_threshold_descendant_genera':len(inversions),
                'ari_with_release':ari(release,part,leaves),
                'genus_id_change_fraction':sum(part[x]!=release[x] for x in leaves)/len(leaves),
                'membership_change_fraction':sum(frozenset(sets[part[x]])!=release_members[x] for x in leaves)/len(leaves),
                'exact_genus_survival_fraction':sum(frozenset(s) in exact for s in release_sets.values())/len(release_sets),
                'size_histogram':dict(Counter(len(s) for s in sets.values()))}
            if rule=='own' and criterion=='equal_family':
                assert d==0.81 and len(sets)==1190
                assert round(result['mean_family_ari'],4)==0.6541
                assert round(result['pooled_ari_2233'],4)==0.5129
                assert round(result['held_out_mean_family_ari'],4)==0.6337
            for f,ls in families.items(): per_family.append({'rule':rule,'criterion':criterion,'family_id':f,'family':g.name(f),'languages':len(ls),'ari':ari(wl,part,ls)})
            rows.append(result)
            print(rule,criterion,'delta',d,'genera',len(sets),'family ARI',round(result['mean_family_ari'],4),flush=True)
    payload={'results':rows,'samples':{'calibration_languages':1704,'pooled_all_languages':2233,'families':49},'seconds':time.monotonic()-started,'input_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['data/nodes.tsv','data/genera.tsv','data/sources/wals_languages.csv']}}
    (out/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
    (out/'curves.json').write_text(json.dumps(curves)+'\n')
    for name,data in [('held_out_families',folds),('per_family',per_family)]:
        with (out/f'{name}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data)
    with (out/'summary.csv').open('w',newline='') as f:
        keys=[k for k,v in rows[0].items() if not isinstance(v,(list,dict))]
        writer=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore',lineterminator='\n');writer.writeheader();writer.writerows(rows)
    print('Completed in',round(payload['seconds'],1),'seconds',flush=True)

if __name__=='__main__': main()
