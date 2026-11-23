# Lexical sensitivity with retrained correspondence scores

Five changed-input conditions were evaluated with retrained scorers under the published training settings. Four distinct wordlist inputs require four scorers: language minimum 15 and joint minimum 15 share training wordlists and therefore share one scorer. Each condition was cut under both rules at delta 0.75, delta 0.81 and its recalibrated threshold. The unchanged reference had already reproduced exactly before these experiments.

Across these five deterministic conditions, the published rule recalibrates within delta 0.809–0.811. Lowering language eligibility to 15 concepts changes membership for 3.05% of languages after retraining; raising it to 25 changes 5.39%. Relaxing both language coverage and pair overlap to 15 changes 6.72%. Retaining flagged loans changes 0.68% with fixed doculects and 0.87% when doculects are reselected. These results supplement rather than supersede the much larger sensitivity found in some archived random-doculect runs.

## Published rule after recalibration

Membership changes are relative to the original v1.3.0 all-language genera. Mean family ARI uses the same 49 eligible families; pooled ARI uses all 2,233 genealogical WALS-labelled languages.

| Condition | Fixed scorer delta | Retrained delta | Retrained genera | Mean family ARI | Pooled ARI | Membership changed from release | Membership changed from fixed scorer |
|---|---:|---:|---:|---:|---:|---:|---:|
| Language minimum 15 | 0.810 | 0.811 | 1,190 | 0.6694 | 0.4887 | 3.05% | 0.23% |
| Both minima 15 | 0.809 | 0.810 | 1,184 | 0.6688 | 0.4929 | 6.72% | 1.00% |
| Language minimum 25 | 0.810 | 0.810 | 1,207 | 0.6495 | 0.4880 | 5.39% | 3.69% |
| Loans retained, fixed doculects | 0.810 | 0.810 | 1,187 | 0.6542 | 0.5140 | 0.68% | 0.00% |
| Loans retained, doculects reselected | 0.810 | 0.809 | 1,190 | 0.6512 | 0.5137 | 0.87% | 0.20% |

The last column compares each retrained condition with the same changed lexical input scored by the baseline scorer. For recalibrated rows, each side uses its own recalibrated threshold. It therefore includes threshold changes as well as the direct change in correspondence scores.

## Published rule with delta fixed at 0.81

| Condition | Genera | Membership changed from release | Membership changed from fixed scorer |
|---|---:|---:|---:|
| Language minimum 15 | 1,193 | 3.24% | 0.43% |
| Both minima 15 | 1,184 | 6.72% | 0.64% |
| Language minimum 25 | 1,207 | 5.39% | 3.69% |
| Loans retained, fixed doculects | 1,187 | 0.68% | 0.00% |
| Loans retained, doculects reselected | 1,190 | 0.87% | 0.20% |

## Descendant maximum rule after recalibration

These comparisons remain relative to the original own-rule release, so they include the effect of changing the cut rule. The last column isolates the retraining comparison within the max rule and lexical condition, allowing separate recalibration on each side.

| Condition | Delta | Genera | Mean family ARI | Membership changed from release | Membership changed from fixed scorer |
|---|---:|---:|---:|---:|---:|
| Language minimum 15 | 0.799 | 1,449 | 0.5987 | 20.15% | 0.79% |
| Both minima 15 | 0.800 | 1,456 | 0.5913 | 22.70% | 1.28% |
| Language minimum 25 | 0.800 | 1,461 | 0.6013 | 20.84% | 0.82% |
| Loans retained, fixed doculects | 0.798 | 1,453 | 0.5913 | 20.80% | 0.12% |
| Loans retained, doculects reselected | 0.798 | 1,452 | 0.5987 | 20.60% | 0.20% |

## Training and computation

| Training input | Languages | Candidate word pairs | Final probable cognates | Symbols | Training seconds |
|---|---:|---:|---:|---:|---:|
| Language minimum 15 | 5,893 | 944,571 | 80,802 | 41 | 23.6 |
| Language minimum 25 | 5,592 | 986,130 | 84,794 | 41 | 24.9 |
| Loans retained, fixed doculects | 5,791 | 966,322 | 83,125 | 41 | 24.1 |
| Loans retained, doculects reselected | 5,791 | 966,671 | 83,508 | 41 | 24.4 |

Total elapsed time was 425.2 seconds; peak resident memory was approximately 909 MiB. The sampling seed, training-pair count, iteration count, alignment settings and smoothing estimator match the published scorer. Scorer JSON files include wordlist and source hashes, settings and library versions. Pair scores are recomputed for each retrained scorer; values from another scorer are not reused.

## Interpretation limits and next decisions

These are deterministic input-sensitivity experiments, with one training realization per distinct input. They do not estimate the distribution of threshold choices under repeated training or doculect sampling; the archived eight-run experiments address different sources of variation. A fixed training seed keeps settings controlled, but changing eligible wordlists can change which sampled language pairs are selected.

The experiment separately evaluates explicit loan flags, doculect selection and correspondence training. It cannot detect unflagged borrowing or establish that retained forms reflect inheritance. The joint 15-concept condition combines broader coverage and weaker pair overlap; its effect should not be assigned to either component alone. Candidate-pair sampling still precedes overlap filtering.

The language-minimum-15 and joint-minimum-15 conditions have higher in-sample mean family agreement than the reference (0.6694 and 0.6688 versus 0.6541), but these settings were not assessed here with an independent selection test. This is not sufficient evidence to lower the minimum concept requirements.

No new threshold or rule is selected here. Review these results with the existing doculect sensitivity, calibration comparisons, tree-resolution experiments and genus-age evidence before recommending the revised reference partition. No claim of improved independent accuracy follows from better fit to WALS in any condition.

The manuscript and release files remain unchanged. Run ../retrain_lexical_sensitivity.py with one numerical-library thread, then run this writer. summary.csv contains scalar results; results.json contains all 30 comparisons and provenance. Each condition also has rounded node measurements and each training input has a scorer JSON.


## Sensitivity against each rule baseline

Each perturbed partition is compared with the unperturbed partition under the same rule. Both sides use their separately recalibrated equal-family thresholds: the baseline is own at 0.81 or max at 0.798. This comparison separates lexical sensitivity from the migration cost of replacing own by max.

| Condition | Own changed membership | Max changed membership |
|---|---:|---:|
| language15 | 3.05% | 0.79% |
| joint15 | 6.72% | 5.69% |
| language25 | 5.39% | 3.00% |
| loans_fixed_doculects | 0.68% | 0.40% |
| loans_reselected | 0.87% | 0.29% |

The retrained conditions all show smaller within-rule changes under max; some fixed-scorer overlap and coverage conditions show smaller changes under own. The tested conditions do not establish that either rule is uniformly more stable. Sparse offending descendants alone cannot settle this comparison.

The complete 78-row table, including fixed delta 0.75 and 0.81, is in ../review_followup/within_rule_membership.csv. Calibration rankings across these same saved lexical conditions are assessed in ../review_followup/report.md; these are development-data sensitivity checks, not independent method-selection tests.
