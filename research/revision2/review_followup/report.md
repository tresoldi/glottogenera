# Comparisons corrected after independent review

These checks use saved rounded node measurements. They add comparisons against each rule's own unperturbed partition and assess whether calibration rankings survive the tested lexical changes. They do not recompute lexical scores or select a new reference partition.

## Membership changes against the same rule baseline

Each side uses its own equal-family recalibrated threshold. The baseline is the unperturbed own partition at 0.81 or max partition at 0.798. This isolates lexical sensitivity within a rule instead of combining it with the effect of changing rules.

| Experiment | Condition | Own changed membership | Max changed membership |
|---|---|---:|---:|
| lexical_sensitivity | reference | 0.00% | 0.00% |
| lexical_sensitivity | language15 | 2.81% | 0.00% |
| lexical_sensitivity | language25 | 1.71% | 2.36% |
| lexical_sensitivity | overlap15 | 0.47% | 1.29% |
| lexical_sensitivity | overlap25 | 2.27% | 2.71% |
| lexical_sensitivity | joint15 | 7.26% | 6.15% |
| lexical_sensitivity | loans_fixed_doculects | 0.68% | 0.29% |
| lexical_sensitivity | loans_reselected | 0.68% | 0.09% |
| lexical_retraining | language15 | 3.05% | 0.79% |
| lexical_retraining | joint15 | 6.72% | 5.69% |
| lexical_retraining | language25 | 5.39% | 3.00% |
| lexical_retraining | loans_fixed_doculects | 0.68% | 0.40% |
| lexical_retraining | loans_reselected | 0.87% | 0.29% |

Max changes fewer memberships in all five retrained conditions. In the fixed-scorer language25, overlap15 and overlap25 conditions, own changes fewer. Neither rule is uniformly more stable over the tested perturbations. Sparse descendants explain some splits but do not demonstrate that max is generally noisier. The old release-relative comparisons remain valid measures of migration cost.

## Calibration sensitivity with the same 49 evaluation families

The at-least-ten criterion trains on 29 eligible families. For an omitted smaller family, its removal changes no eligible training family. All 49 are evaluated under both criteria; the distinction is retained in calibration_folds.csv.

| Experiment | Condition | Rule | Held-out equal-family ARI | Held-out at-least-ten ARI |
|---|---|---|---:|---:|
| lexical_sensitivity | reference | own | 0.6337 | 0.6399 |
| lexical_sensitivity | reference | max | 0.5987 | 0.5777 |
| lexical_sensitivity | language15 | own | 0.6323 | 0.6541 |
| lexical_sensitivity | language15 | max | 0.5987 | 0.5777 |
| lexical_sensitivity | language25 | own | 0.6303 | 0.6546 |
| lexical_sensitivity | language25 | max | 0.6029 | 0.5924 |
| lexical_sensitivity | overlap15 | own | 0.6328 | 0.6356 |
| lexical_sensitivity | overlap15 | max | 0.5972 | 0.5777 |
| lexical_sensitivity | overlap25 | own | 0.6301 | 0.6379 |
| lexical_sensitivity | overlap25 | max | 0.6024 | 0.5913 |
| lexical_sensitivity | joint15 | own | 0.6511 | 0.6541 |
| lexical_sensitivity | joint15 | max | 0.5908 | 0.5758 |
| lexical_sensitivity | loans_fixed_doculects | own | 0.6338 | 0.6415 |
| lexical_sensitivity | loans_fixed_doculects | max | 0.5913 | 0.5735 |
| lexical_sensitivity | loans_reselected | own | 0.6512 | 0.6415 |
| lexical_sensitivity | loans_reselected | max | 0.5987 | 0.5827 |
| lexical_retraining | language15 | own | 0.6694 | 0.6541 |
| lexical_retraining | language15 | max | 0.5987 | 0.5777 |
| lexical_retraining | joint15 | own | 0.6679 | 0.6531 |
| lexical_retraining | joint15 | max | 0.5913 | 0.5753 |
| lexical_retraining | language25 | own | 0.6290 | 0.6546 |
| lexical_retraining | language25 | max | 0.6013 | 0.5882 |
| lexical_retraining | loans_fixed_doculects | own | 0.6338 | 0.6415 |
| lexical_retraining | loans_fixed_doculects | max | 0.5913 | 0.5735 |
| lexical_retraining | loans_reselected | own | 0.6512 | 0.6415 |
| lexical_retraining | loans_reselected | max | 0.5974 | 0.5797 |

The ordering between equal-family and at-least-ten calibration depends on the lexical condition. Neither is established as a generally better predictive criterion. The author can choose a weighting objective, while reporting its consequences and sensitivity. Repeated use of these same development data does not constitute independent method selection.

## Scope and reproduction

within_rule_membership.csv contains all 78 saved rule/threshold combinations, including fixed delta 0.75 and 0.81. calibration_sensitivity.csv contains 52 criterion comparisons across 26 rule/input conditions; calibration_folds.csv contains 2,548 family-fold results. Run ../post_review_checks.py with the dataset virtual environment. Input node-file hashes are recorded in results.json. The manuscript and release files remain unchanged.
