"""Render fixed-scorer lexical sensitivity results without editing manuscript."""
import json
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from review_report_sections import within_rule_section
r=json.loads((P/'results.json').read_text())
rows=r['results']
assert len(r['completed_conditions'])==8 and len(rows)==48
labels={'reference':'Reference','language15':'Language minimum 15','language25':'Language minimum 25','overlap15':'Shared minimum 15','overlap25':'Shared minimum 25','joint15':'Both minima 15','loans_fixed_doculects':'Loans retained, fixed doculects','loans_reselected':'Loans retained, doculects reselected'}
lines=['# Fixed scorer coverage and loan sensitivity','',
'The baseline reproduces all 3,609 released rounded crown divergences and pair counts exactly, and reproduces the published genus assignments and calibrated delta 0.81. Eight conditions have been evaluated with the same baseline correspondence scorer, under both cut rules at fixed delta 0.75, fixed delta 0.81 and a separately recalibrated threshold. This is a sensitivity analysis of lexical inputs and pair sampling; it does not yet include scorer retraining.','',
'With the published rule, all calibrated thresholds remain 0.81 except the joint 15-concept condition, which selects 0.809. Changing either minimum alone changes complete membership for 0.47–2.81% of languages; relaxing both changes 7.26% after recalibration (6.50% at fixed 0.81). Retaining flagged loans changes membership for 0.68%, with identical genus partitions under fixed or reselected doculects for the published rule at delta 0.81 and after recalibration. This equality does not extend to every threshold or rule: at delta 0.75, 75 languages have different genus identifiers between the two loan conditions; recalibrated max also differs for 15 languages. The 69 doculect changes therefore have a threshold-dependent effect.','',
'## Published rule with recalibration','',
'All-language membership changes are relative to the released v1.3.0 genera, including changes to other members of a language\'s genus even if its own evidence is unchanged. Mean family ARI uses the original 49 families; pooled ARI uses 2,233 WALS-labelled languages.','',
'| Condition | Lists | Shared minimum | Delta | Genera | Mean family ARI | Pooled ARI | Languages changing membership |',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for x in rows:
 if x['rule']=='own' and x['threshold']=='recalibrated':
  lines.append(f"| {labels[x['condition']]} | {x['languages_with_wordlists']:,} | {x['min_shared_concepts']} | {x['delta']:.3f} | {x['genera']:,} | {x['mean_family_ari']:.4f} | {x['pooled_ari_2233']:.4f} | {100*x['membership_change_fraction']:.2f}% |")
lines+=['','## Holding the threshold fixed at 0.81','',
'| Condition | Genera with own rule | Changed membership with own rule | Genera with max rule | Changed membership with max rule |',
'|---|---:|---:|---:|---:|']
for name in r['completed_conditions']:
 a=next(x for x in rows if x['condition']==name and x['rule']=='own' and x['threshold']=='fixed_0.81')
 b=next(x for x in rows if x['condition']==name and x['rule']=='max' and x['threshold']=='fixed_0.81')
 lines.append(f"| {labels[name]} | {a['genera']:,} | {100*a['membership_change_fraction']:.2f}% | {b['genera']:,} | {100*b['membership_change_fraction']:.2f}% |")
lines+=['','The max columns are also compared with the original own-rule release, so their membership differences include the effect of changing the rule. They must not be read as within-max sensitivity effects. Conditions at delta 0.75 and recalibrated max results are retained in the machine-readable outputs.','',
'## Interpretation and remaining work','',
'Language eligibility and pair overlap affect different parts of the measurement. Adding lists with 15–19 concepts cannot produce a valid distance involving those lists when overlap remains 20, but it can change sampled candidate pairs. Candidate sampling occurs before the overlap requirement is applied. The language-minimum-15 condition therefore isolates a sampling consequence with a fixed scorer, not a gain of defined distances from short lists.','',
'The loan conditions distinguish adding explicitly flagged forms to the published selected doculects from allowing selection to change. They do not test unflagged borrowing. Training the scorer on the changed inputs remains a separate experiment. Changes after joint doculect reselection and retraining should not be attributed solely to loan forms.','',
'Membership comparisons use all 7,674 in-scope languages; the leaf set remains fixed when wordlist coverage changes. The common-coverage fraction in results.json restricts the counted languages to those with usable wordlists in both conditions, while still comparing their complete all-language genus memberships. It is not a partition comparison after pruning both genera to the common subset.','',
'No sampling interval or independent validation claim is attached to changes in WALS agreement. The 20-concept threshold was not selected by these experiments. Assess the retrained results before deciding whether to retain it or amend the recommendation.','',
'## Computation and provenance','',
f"The complete run took {r['elapsed_seconds']:.1f} seconds, including {r['baseline_seconds']:.1f} seconds to reproduce baseline crowns. Peak process resident memory was approximately {r['peak_rss_kib']/1024:.0f} MiB. Pair values were reused only when both language identifiers and both exact cleaned wordlists matched. The language-pair seed is unchanged. The pair-overlap setting was changed only within the experiment process and restored afterwards.",'',
'Run ../run_lexical_sensitivity.py with the dataset virtual environment and one numerical-library thread, then run this report writer. Each condition has a node-measurement JSON file. results.json contains all 48 results, condition counts, provenance and timing; summary.csv contains scalar fields. The manuscript and released artifacts remain unchanged.','']
lines += within_rule_section('lexical_sensitivity')
(P/'report.md').write_text('\n'.join(lines))
