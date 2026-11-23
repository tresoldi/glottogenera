"""Render the comparison report from the saved numerical results."""
import json
from pathlib import Path
P = Path(__file__).resolve().parent
payload=json.loads((P/'results.json').read_text())
rows=payload['results']
labels={'equal_family':'Equal family weights','families_at_least_10_languages':'At least 10 WALS languages','language_weighted_family':'Language-weighted families','pooled_all_wals':'Pooled WALS ARI','fixed_0.75':'Fixed 0.75','fixed_0.81':'Fixed 0.81'}
lines=['# Rule and calibration comparison','',
'The published partition and archived alternative thresholds reproduce. The descendant-maximum rule removes internal threshold exceptions at a substantial cost in agreement with WALS. Restricting calibration to families with at least ten WALS languages is not a demonstrated replacement: the follow-up saved-node comparisons show that its held-out ranking reverses across tested lexical conditions. No release or manuscript change has been made.','',
'## Calibrated candidates','',
'Family ARI is averaged over the same 49 families for every row. Pooled ARI uses all 2,233 genealogical WALS-labelled languages. Held-out ARI averages the omitted-family scores across 49 folds; it does not use the pooled evaluation sample.','',
'| Rule | Calibration | Delta | Genera | Mean family ARI | Held-out family ARI | Pooled ARI | Languages with changed membership |',
'|---|---|---:|---:|---:|---:|---:|---:|']
for r in rows:
 if r['held_out_mean_family_ari'] is not None:
  lines.append(f"| {r['rule']} | {labels[r['criterion']]} | {r['delta']:.3f} | {r['genera']:,} | {r['mean_family_ari']:.4f} | {r['held_out_mean_family_ari']:.4f} | {r['pooled_ari_2233']:.4f} | {100*r['membership_change_fraction']:.2f}% |")
lines += ['',
'Own evaluates measured nodes by their own value and assigns an unmeasured node the maximum immediate-child cut value. A measured child can mask a larger measurement farther below it, so this immediate-child maximum is not generally the maximum of every measured descendant. Max uses the largest measured value anywhere in a node\'s subtree. Each calibrated row chooses its own threshold with the published smoothing window. The threshold optimizes smoothed agreement, so recalibration need not maximize the unsmoothed score in this table.','',
'## Common thresholds','',
'| Rule | Delta | Genera | Mean family ARI | Pooled ARI | Genera with above-threshold descendants |',
'|---|---:|---:|---:|---:|---:|']
for r in rows:
 if r['criterion'].startswith('fixed_'):
  lines.append(f"| {r['rule']} | {r['delta']:.2f} | {r['genera']:,} | {r['mean_family_ari']:.4f} | {r['pooled_ari_2233']:.4f} | {r['above_threshold_descendant_genera']} |")
lines += ['',
'At the same delta 0.81, max creates 192 additional genera and changes membership for 14.95% of languages. After its equal-family recalibration to 0.798, it creates 261 additional genera and changes membership for 20.63%. It has no above-threshold measured descendant under any condition, by construction. That guarantee does not imply equal age, structural homogeneity or completeness of lexical evidence.','',
'## Interpretation for the revision','',
'The current rule has the best in-sample mean family ARI among these calibrated candidates. The at-least-ten calibration has the highest held-out mean family ARI, 0.6399 against 0.6337, while changing membership for 7.15% of all in-scope languages. It uses 29 families for calibration but is evaluated on all 49. For the 20 smaller families, holding the family out removes no eligible training family; explain this when reporting the held-out aggregate. Its thresholds over the 49 folds range from 0.818 to 0.825. The published equal-family criterion ranges from 0.808 to 0.817.','',
'The max equal-family candidate gives lower family agreement both in sample and under family holdout. The largest family-level declines from the published partition occur in Algic, Mande, Iroquoian, Atlantic-Congo and Afro-Asiatic. These examples motivate checking whether sparse descendant measurements drive its splits before choosing the stricter rule. A WALS disagreement is a disagreement with the reference, not proof of historical error.','',
'Optimizing pooled ARI does not solve the tradeoff. With own, it selects delta 0.864 and pooled ARI 0.5634, while mean family ARI falls to 0.4822. With max, it selects delta 0.972 and pooled ARI 0.4113, while mean family ARI falls to 0.0748. These are optima of the specified smoothed objective on the specified grid, not unrestricted global optima. The fixed-depth pooled baselines remain higher than these divergence partitions.','',
'The separate complete-membership and identifier-change metrics coincide numerically for all twelve conditions here. That equality was computed rather than assumed and need not hold for arbitrary future partitions. Exact genus survival in results.json uses all 1,190 reference genera as its denominator; it should not be confused with the manuscript\'s survival measure restricted to 714 multi-language genera.','',
'## Validation and limits','',
'The own equal-family result matches delta 0.81, 1,190 genera, mean family ARI 0.6541, pooled ARI 0.5129 and held-out mean family ARI 0.6337. The own alternative criteria and max equal-family results match archived artifacts to reported precision. A custom pooled-ARI calculation was checked against scikit-learn at every changed grid partition for the full sample and one omitted-family sample, and in 200 randomized or degenerate checks. Every calibrated candidate has 49 saved fold results. Input hashes accompany the output.','',
'This is a descriptive comparison of candidates on evidence already used for development. No uncertainty interval or significance claim is attached to the small difference between 0.6337 and 0.6399. Out-of-fold predictions remove families from threshold selection, but do not constitute independent validation of the choice among these candidate methods or of the lexical-distance selection screen.','',
'All candidates reuse the same measured node values and expert tree. These experiments isolate the cut rule and calibration; they do not yet address lexical coverage, loans, scorer retraining, tree resolution or genus ages. Keep both rules under consideration until the targeted sensitivity work is assessed.','',
'## Follow-up after independent review','',
'The fair within-rule lexical comparisons and the calibration sensitivity across all saved lexical conditions are in ../review_followup/report.md. These show that neither cut rule is uniformly more stable and that the small held-out advantage of the at-least-ten criterion is conditional on the inputs. They qualify method selection without changing the numerical results in the tables above.','',
'## Reproduction and outputs','',
'Run compare_rules.py with the dataset virtual environment and one numerical-library thread. The completed run took '+f"{payload['seconds']:.1f}"+' seconds. Render this report with write_report.py. summary.csv contains scalar results; results.json also contains assignment categories, size histograms, exact survival and provenance. per_family.csv contains in-sample family scores; held_out_families.csv contains fold-specific thresholds and scores; curves.json contains calibration curves. The out-of-fold pooled metric in the machine-readable results uses the 1,704 eligible-family languages, not all 2,233 WALS-labelled languages.','']
(P/'report.md').write_text('\n'.join(lines))
