# Sparse descendants and the stricter rule

At delta 0.81, the 27 released genera with above-threshold measured descendants contain 1,147 languages. This exactly matches the languages whose genus changes when the descendant-maximum rule replaces the published rule at the same threshold. The stricter rule refines these genera; this diagnostic does not recalibrate the threshold.

| Maximum pair count among every offending descendant | Genera whose offending measurements all meet this bound | Languages in those genera |
|---|---:|---:|
| 1 | 11 | 485 |
| 2 | 16 | 571 |
| 5 | 20 | 717 |
| 10 | 22 | 744 |
| 20 | 23 | 760 |
| 50 | 25 | 997 |
| 100 | 25 | 997 |
| 200 | 27 | 1147 |

These rows are cumulative. Eleven genera containing 485 languages have only single-pair above-threshold descendants. Twenty genera containing 717 languages have no offending descendant measured from more than five pairs. Seven affected genera retain an offending descendant with more than five pairs, including cases with nearly 200 pairs. Sparse measurements account for much, but not all, of the difference.

## Largest affected genera

| Genus | Languages | Offending descendants | Largest offending pair count | Maximum descendant divergence | Pairs supporting that maximum |
|---|---:|---:|---:|---:|---:|
| East Bantu | 257 | 2 | 1 | 0.951223 | 1 |
| Central-Western Bantu | 216 | 5 | 46 | 0.938818 | 2 |
| Semitic | 96 | 1 | 197 | 0.835970 | 197 |
| Dravidian | 82 | 1 | 3 | 0.892121 | 3 |
| Kam-Tai | 76 | 1 | 1 | 0.815992 | 1 |
| Western Mande | 54 | 4 | 179 | 0.858482 | 179 |
| Algonquian | 44 | 2 | 4 | 0.861520 | 1 |
| Turkic | 43 | 1 | 1 | 0.908488 | 1 |
| Cariban | 42 | 1 | 2 | 0.811348 | 2 |
| Hmongic | 38 | 1 | 1 | 0.882926 | 1 |

East Bantu has two offending descendants, each measured from one pair. Dravidian has one, measured from three pairs. Semitic has an offending descendant measured from 197 pairs, so a blanket explanation in terms of single-pair measurements would be inaccurate.

The maximum-divergence descendant and the descendant with the most supporting pairs may be different nodes. Pair counts are not counts of independent replicates: language pairs share languages, concepts and tree structure. A small count is a reason to assess uncertainty, not evidence that the observed value is erroneous. No confidence interval or noise classification is inferred here.

## Implication for the next analysis

Preserve the own and max comparison, but investigate how lexical coverage and pair sampling affect their divergent nodes. Do not introduce an unreviewed minimum-pair rule merely to improve WALS agreement. If a reliability-aware third rule is proposed later, it needs an explicit definition and separate evaluation. The current results support explaining the tradeoff between a strict subtree-wide bound and sensitivity to sparse descendants.

Reproduce with sparse_descendants.py. Full node identifiers and per-genus support are in genera.csv and results.json.
