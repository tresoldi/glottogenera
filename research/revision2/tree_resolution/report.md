# Sensitivity to tree resolution

Six controlled perturbations contract 10% or 25% of eligible nonroot branching node IDs, using three deterministic seeds per level. All languages and family boundaries remain fixed. Unary nodes themselves are excluded, but four eligible branching nodes have unary parents; contracting one can preserve its descendant leaf set at that parent. Node removals therefore slightly exceed distinct clades lost. Every changed child-branch configuration has crown divergence recomputed from lexical distances; original node divergences are not copied onto changed branch configurations.

## Recalibrated partitions

Changed membership is relative to the uncontracted partition under the same rule, with each independently recalibrated. This avoids treating the baseline difference between own and max as an effect of contraction. Mean family ARI uses the original 49 families.

| Removed branching nodes | Seed | Rule | Delta | Genera | Mean family ARI | Languages changing membership |
|---|---:|---|---:|---:|---:|---:|
| 10% | 20261120 | own | 0.803 | 1,305 | 0.6142 | 13.04% |
| 10% | 20261120 | max | 0.798 | 1,526 | 0.5912 | 8.78% |
| 10% | 20261121 | own | 0.814 | 1,222 | 0.6321 | 9.28% |
| 10% | 20261121 | max | 0.808 | 1,467 | 0.5809 | 11.87% |
| 10% | 20261122 | own | 0.814 | 1,218 | 0.6469 | 9.85% |
| 10% | 20261122 | max | 0.808 | 1,430 | 0.5992 | 13.55% |
| 25% | 20261120 | own | 0.746 | 1,882 | 0.5830 | 40.27% |
| 25% | 20261120 | max | 0.779 | 1,841 | 0.5439 | 26.04% |
| 25% | 20261121 | own | 0.808 | 1,442 | 0.5308 | 24.73% |
| 25% | 20261121 | max | 0.776 | 1,922 | 0.5048 | 32.85% |
| 25% | 20261122 | own | 0.810 | 1,383 | 0.6104 | 19.55% |
| 25% | 20261122 | max | 0.808 | 1,557 | 0.5694 | 25.94% |

The eligible set contains 4,395 nodes. Each 10% perturbation removes 440, and each 25% perturbation removes 1,099. The baseline crown values reproduce exactly before perturbation. Leaf identities, roots and the restriction of each ancestral path to retained nodes are asserted for every contracted tree.

## Nodes removed and distinct clades lost

| Condition | Node IDs removed | Distinct nontrivial clades lost |
|---|---:|---:|
| contract_10_20261120 | 440 | 439 |
| contract_10_20261121 | 440 | 438 |
| contract_10_20261122 | 440 | 440 |
| contract_25_20261120 | 1099 | 1098 |
| contract_25_20261121 | 1099 | 1097 |
| contract_25_20261122 | 1099 | 1098 |

## Interpretation

Under own, contracting 10% of branching nodes changes membership for 9.28–13.04% of languages after recalibration; contracting 25% changes 19.55–40.27%. The most pronounced case selects delta 0.746, illustrating that topology changes can move calibration to the lower part of the plateau. Both rules are sensitive, and the small set of random contractions does not identify a consistently superior rule.

This supports explicitly describing the release as a combination of expert tree structure and lexical cutting. The perturbations remove possible clades and also change the cross-branch pairs defining crown divergence. Consequently, these changes reflect both the available grouping units and their measurements. They are not a test of whether the contracted trees are historically correct or a realistic posterior distribution over genealogies.

Only three seeds were used at each contraction level. The observed ranges are descriptive, not confidence intervals. Random contraction across all eligible nodes gives large resolved families more opportunities for contraction; it does not recreate a controlled documentation process.

## Family coverage and resolution

all_family_contractions.csv records language coverage, eligible and removed nodes, original and contracted mean leaf depth, and membership changes for every family. own_recalibrated_strata.csv gives descriptive summaries among families with at least one eligible node, split at 75% lexical coverage and at median original family mean depth 2.615. These strata were added for diagnosis, not used to choose a rule or threshold. They are descriptive and potentially confounded by family size and classification structure.

## Computation

The run took 137.7 seconds with peak resident memory approximately 783 MiB. Pair distances are cached only within this fixed-wordlist, fixed-scorer experiment. summary.csv and results.json also retain fixed delta 0.75 and 0.81 results. Each contracted parent table and its rounded crown measurements are saved for reproduction. Run ../tree_resolution.py, then this summarizer. The manuscript and release remain unchanged.
