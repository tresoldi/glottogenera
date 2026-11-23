"""Render retrained and fixed-scorer comparisons for author review."""
import json
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from review_report_sections import within_rule_section
r=json.loads((P/'results.json').read_text());rows=r['results']
assert len(r['completed_conditions'])==5 and len(rows)==30 and len(r['training_records'])==4
fixed=json.loads((P.parent/'lexical_sensitivity/results.json').read_text())['results']
labels={'language15':'Language minimum 15','language25':'Language minimum 25','joint15':'Both minima 15','loans_fixed_doculects':'Loans retained, fixed doculects','loans_reselected':'Loans retained, doculects reselected'}
lines=['# Lexical sensitivity with retrained correspondence scores','',
'Five changed-input conditions were evaluated with retrained scorers under the published training settings. Four distinct wordlist inputs require four scorers: language minimum 15 and joint minimum 15 share training wordlists and therefore share one scorer. Each condition was cut under both rules at delta 0.75, delta 0.81 and its recalibrated threshold. The unchanged reference had already reproduced exactly before these experiments.','',
'Across these five deterministic conditions, the published rule recalibrates within delta 0.809–0.811. Lowering language eligibility to 15 concepts changes membership for 3.05% of languages after retraining; raising it to 25 changes 5.39%. Relaxing both language coverage and pair overlap to 15 changes 6.72%. Retaining flagged loans changes 0.68% with fixed doculects and 0.87% when doculects are reselected. These results supplement rather than supersede the much larger sensitivity found in some archived random-doculect runs.','',
'## Published rule after recalibration','',
'Membership changes are relative to the original v1.3.0 all-language genera. Mean family ARI uses the same 49 eligible families; pooled ARI uses all 2,233 genealogical WALS-labelled languages.','',
'| Condition | Fixed scorer delta | Retrained delta | Retrained genera | Mean family ARI | Pooled ARI | Membership changed from release | Membership changed from fixed scorer |',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for x in rows:
 if x['rule']=='own' and x['threshold']=='recalibrated':
  lines.append(f"| {labels[x['condition']]} | {x['fixed_scorer_delta']:.3f} | {x['delta']:.3f} | {x['genera']:,} | {x['mean_family_ari']:.4f} | {x['pooled_ari_2233']:.4f} | {100*x['membership_change_fraction']:.2f}% | {100*x['membership_change_fraction_vs_fixed_scorer']:.2f}% |")
lines+=['',
'The last column compares each retrained condition with the same changed lexical input scored by the baseline scorer. For recalibrated rows, each side uses its own recalibrated threshold. It therefore includes threshold changes as well as the direct change in correspondence scores.','',
'## Published rule with delta fixed at 0.81','',
'| Condition | Genera | Membership changed from release | Membership changed from fixed scorer |',
'|---|---:|---:|---:|']
for x in rows:
 if x['rule']=='own' and x['threshold']=='fixed_0.81':
  lines.append(f"| {labels[x['condition']]} | {x['genera']:,} | {100*x['membership_change_fraction']:.2f}% | {100*x['membership_change_fraction_vs_fixed_scorer']:.2f}% |")
lines+=['','## Descendant maximum rule after recalibration','',
'These comparisons remain relative to the original own-rule release, so they include the effect of changing the cut rule. The last column isolates the retraining comparison within the max rule and lexical condition, allowing separate recalibration on each side.','',
'| Condition | Delta | Genera | Mean family ARI | Membership changed from release | Membership changed from fixed scorer |',
'|---|---:|---:|---:|---:|---:|']
for x in rows:
 if x['rule']=='max' and x['threshold']=='recalibrated':
  lines.append(f"| {labels[x['condition']]} | {x['delta']:.3f} | {x['genera']:,} | {x['mean_family_ari']:.4f} | {100*x['membership_change_fraction']:.2f}% | {100*x['membership_change_fraction_vs_fixed_scorer']:.2f}% |")
lines+=['','## Training and computation','',
'| Training input | Languages | Candidate word pairs | Final probable cognates | Symbols | Training seconds |',
'|---|---:|---:|---:|---:|---:|']
for t in r['training_records']:
 m=t['metadata'];lines.append(f"| {labels[t['group']]} | {t['languages']:,} | {m['candidate_pairs']:,} | {m['probable_cognates']:,} | {m['symbols']} | {t['training_seconds']:.1f} |")
lines+=['',
f"Total elapsed time was {r['elapsed_seconds']:.1f} seconds; peak resident memory was approximately {r['peak_rss_kib']/1024:.0f} MiB. The sampling seed, training-pair count, iteration count, alignment settings and smoothing estimator match the published scorer. Scorer JSON files include wordlist and source hashes, settings and library versions. Pair scores are recomputed for each retrained scorer; values from another scorer are not reused.",'',
'## Interpretation limits and next decisions','',
'These are deterministic input-sensitivity experiments, with one training realization per distinct input. They do not estimate the distribution of threshold choices under repeated training or doculect sampling; the archived eight-run experiments address different sources of variation. A fixed training seed keeps settings controlled, but changing eligible wordlists can change which sampled language pairs are selected.','',
'The experiment separately evaluates explicit loan flags, doculect selection and correspondence training. It cannot detect unflagged borrowing or establish that retained forms reflect inheritance. The joint 15-concept condition combines broader coverage and weaker pair overlap; its effect should not be assigned to either component alone. Candidate-pair sampling still precedes overlap filtering.','',
'The language-minimum-15 and joint-minimum-15 conditions have higher in-sample mean family agreement than the reference (0.6694 and 0.6688 versus 0.6541), but these settings were not assessed here with an independent selection test. This is not sufficient evidence to lower the minimum concept requirements.','',
'No new threshold or rule is selected here. Review these results with the existing doculect sensitivity, calibration comparisons, tree-resolution experiments and genus-age evidence before recommending the revised reference partition. No claim of improved independent accuracy follows from better fit to WALS in any condition.','',
'The manuscript and release files remain unchanged. Run ../retrain_lexical_sensitivity.py with one numerical-library thread, then run this writer. summary.csv contains scalar results; results.json contains all 30 comparisons and provenance. Each condition also has rounded node measurements and each training input has a scorer JSON.','']
lines += within_rule_section('lexical_retraining')
(P/'report.md').write_text('\n'.join(lines))
