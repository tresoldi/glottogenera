# Coverage and loan sensitivity experiments

The input inventory reproduces the release's selected wordlists exactly. The next experiments will first use a baseline scorer trained with the published settings, then retrain for conditions that change the training inputs. Keep the language-coverage threshold separate from the pair-overlap threshold; the release currently uses one constant for both.

## Initial conditions with a fixed scorer

| Condition | Minimum language concepts | Minimum shared concepts | Flagged loans | Selected doculects |
|---|---:|---:|---|---|
| Reference | 20 | 20 | Removed | Published selection |
| Relax language eligibility | 15 | 20 | Removed | Standard deterministic selection |
| Tighten language eligibility | 25 | 20 | Removed | Standard deterministic selection |
| Relax pair overlap | 20 | 15 | Removed | Published selection |
| Tighten pair overlap | 20 | 25 | Removed | Published selection |
| Joint relaxation | 15 | 15 | Removed | Standard deterministic selection |
| Retain loans with fixed doculects | 20 | 20 | Retained | Published selection IDs |
| Retain loans with reselection | 20 | 20 | Retained | Standard deterministic selection |

All remain on the same in-scope Glottolog leaf set, with coverage affecting lexical evidence rather than which languages receive genera. Use deterministic seeds, the published concept normalization, the same scorer, and the same per-node pair-sampling rule. Compare both cut rules at fixed thresholds and under the original equal-family calibration. Keep the at-least-ten calibration as a candidate for a focused follow-up rather than multiplying every initial condition by every objective.

## Pair sampling caveat

Candidate cross-child language pairs are sampled before minimum overlap is checked. Admitting 15-concept wordlists while retaining 20 shared concepts cannot create valid distances involving those newly admitted short lists, but can displace other pairs in the 200-pair sample and can change training when retraining is allowed. Record candidate pairs, valid scored pairs, measured nodes and changes to sampled pairs. Do not interpret a fixed-scorer effect of this condition solely as extra usable lexical evidence.

The pair-overlap threshold is checked in both pair_components and Components.values. A runner that varies it must keep those checks consistent without silently changing language eligibility. Prefer explicit experiment-local parameters or scoped configuration restoration; avoid leaking a mutable global setting between conditions.

## Retraining and validation

After fixed-scorer results, retrain for the 15-concept and 25-concept language-eligibility conditions, joint relaxation, and loan retention with reselection. The pair-overlap-only conditions use the same training wordlists as the reference, so retraining with the same seed would repeat the baseline. Loan retention with fixed doculect IDs can also be retrained if the direct versus selection/training decomposition requires it.

First reproduce baseline crown values and partition assignments before reporting sensitivity results. Save scorer coefficients in JSON with input hashes, training metadata and settings; keep them in the exploratory directory. Baseline training metadata should match the release before full scoring. Profile scoring on a deterministic sample before scheduling complete conditions. Report runtime estimates as estimates until measured.

Results must distinguish changed genus identifiers from changed complete membership, and report both all-language and common-coverage comparisons. List languages newly covered or losing coverage, selected-doculect changes, affected measured nodes, threshold, genus counts, family and pooled agreement, fallback categories and above-threshold descendants. Do not attach a causal interpretation to a combined condition when training, doculect selection and pair sampling all change.
