# Fixed scorer coverage and loan sensitivity

The baseline reproduces all 3,609 released rounded crown divergences and pair counts exactly, and reproduces the published genus assignments and calibrated delta 0.81. Eight conditions have been evaluated with the same baseline correspondence scorer, under both cut rules at fixed delta 0.75, fixed delta 0.81 and a separately recalibrated threshold. This is a sensitivity analysis of lexical inputs and pair sampling; it does not yet include scorer retraining.

With the published rule, all calibrated thresholds remain 0.81 except the joint 15-concept condition, which selects 0.809. Changing either minimum alone changes complete membership for 0.47–2.81% of languages; relaxing both changes 7.26% after recalibration (6.50% at fixed 0.81). Retaining flagged loans changes membership for 0.68%, with identical genus partitions under fixed or reselected doculects for the published rule at delta 0.81 and after recalibration. This equality does not extend to every threshold or rule: at delta 0.75, 75 languages have different genus identifiers between the two loan conditions; recalibrated max also differs for 15 languages. The 69 doculect changes therefore have a threshold-dependent effect.

## Published rule with recalibration

All-language membership changes are relative to the released v1.3.0 genera, including changes to other members of a language's genus even if its own evidence is unchanged. Mean family ARI uses the original 49 families; pooled ARI uses 2,233 WALS-labelled languages.

| Condition | Lists | Shared minimum | Delta | Genera | Mean family ARI | Pooled ARI | Languages changing membership |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reference | 5,791 | 20 | 0.810 | 1,190 | 0.6541 | 0.5129 | 0.00% |
| Language minimum 15 | 5,893 | 20 | 0.810 | 1,195 | 0.6527 | 0.4885 | 2.81% |
| Language minimum 25 | 5,592 | 20 | 0.810 | 1,194 | 0.6507 | 0.5128 | 1.71% |
| Shared minimum 15 | 5,791 | 15 | 0.810 | 1,188 | 0.6533 | 0.5129 | 0.47% |
| Shared minimum 25 | 5,791 | 25 | 0.810 | 1,186 | 0.6506 | 0.5132 | 2.27% |
| Both minima 15 | 5,893 | 15 | 0.809 | 1,199 | 0.6511 | 0.4906 | 7.26% |
| Loans retained, fixed doculects | 5,791 | 20 | 0.810 | 1,187 | 0.6542 | 0.5140 | 0.68% |
| Loans retained, doculects reselected | 5,791 | 20 | 0.810 | 1,187 | 0.6542 | 0.5140 | 0.68% |

## Holding the threshold fixed at 0.81

| Condition | Genera with own rule | Changed membership with own rule | Genera with max rule | Changed membership with max rule |
|---|---:|---:|---:|---:|
| Reference | 1,190 | 0.00% | 1,382 | 14.95% |
| Language minimum 15 | 1,195 | 2.81% | 1,382 | 14.95% |
| Language minimum 25 | 1,194 | 1.71% | 1,399 | 16.54% |
| Shared minimum 15 | 1,188 | 0.47% | 1,379 | 15.25% |
| Shared minimum 25 | 1,186 | 2.27% | 1,385 | 17.23% |
| Both minima 15 | 1,193 | 6.50% | 1,397 | 19.34% |
| Loans retained, fixed doculects | 1,187 | 0.68% | 1,388 | 15.21% |
| Loans retained, doculects reselected | 1,187 | 0.68% | 1,388 | 15.21% |

The max columns are also compared with the original own-rule release, so their membership differences include the effect of changing the rule. They must not be read as within-max sensitivity effects. Conditions at delta 0.75 and recalibrated max results are retained in the machine-readable outputs.

## Interpretation and remaining work

Language eligibility and pair overlap affect different parts of the measurement. Adding lists with 15–19 concepts cannot produce a valid distance involving those lists when overlap remains 20, but it can change sampled candidate pairs. Candidate sampling occurs before the overlap requirement is applied. The language-minimum-15 condition therefore isolates a sampling consequence with a fixed scorer, not a gain of defined distances from short lists.

The loan conditions distinguish adding explicitly flagged forms to the published selected doculects from allowing selection to change. They do not test unflagged borrowing. Training the scorer on the changed inputs remains a separate experiment. Changes after joint doculect reselection and retraining should not be attributed solely to loan forms.

Membership comparisons use all 7,674 in-scope languages; the leaf set remains fixed when wordlist coverage changes. The common-coverage fraction in results.json restricts the counted languages to those with usable wordlists in both conditions, while still comparing their complete all-language genus memberships. It is not a partition comparison after pruning both genera to the common subset.

No sampling interval or independent validation claim is attached to changes in WALS agreement. The 20-concept threshold was not selected by these experiments. Assess the retrained results before deciding whether to retain it or amend the recommendation.

## Computation and provenance

The complete run took 156.5 seconds, including 75.8 seconds to reproduce baseline crowns. Peak process resident memory was approximately 847 MiB. Pair values were reused only when both language identifiers and both exact cleaned wordlists matched. The language-pair seed is unchanged. The pair-overlap setting was changed only within the experiment process and restored afterwards.

Run ../run_lexical_sensitivity.py with the dataset virtual environment and one numerical-library thread, then run this report writer. Each condition has a node-measurement JSON file. results.json contains all 48 results, condition counts, provenance and timing; summary.csv contains scalar fields. The manuscript and released artifacts remain unchanged.


## Sensitivity against each rule baseline

Each perturbed partition is compared with the unperturbed partition under the same rule. Both sides use their separately recalibrated equal-family thresholds: the baseline is own at 0.81 or max at 0.798. This comparison separates lexical sensitivity from the migration cost of replacing own by max.

| Condition | Own changed membership | Max changed membership |
|---|---:|---:|
| reference | 0.00% | 0.00% |
| language15 | 2.81% | 0.00% |
| language25 | 1.71% | 2.36% |
| overlap15 | 0.47% | 1.29% |
| overlap25 | 2.27% | 2.71% |
| joint15 | 7.26% | 6.15% |
| loans_fixed_doculects | 0.68% | 0.29% |
| loans_reselected | 0.68% | 0.09% |

The retrained conditions all show smaller within-rule changes under max; some fixed-scorer overlap and coverage conditions show smaller changes under own. The tested conditions do not establish that either rule is uniformly more stable. Sparse offending descendants alone cannot settle this comparison.

The complete 78-row table, including fixed delta 0.75 and 0.81, is in ../review_followup/within_rule_membership.csv. Calibration rankings across these same saved lexical conditions are assessed in ../review_followup/report.md; these are development-data sensitivity checks, not independent method-selection tests.
