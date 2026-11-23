"""Render the provisional descriptive genus-age assessment."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent;r=json.loads((P/'results.json').read_text())
usable={rule:[x for x in r['records'] if x['rule']==rule and x['usable_projected_crown']] for rule in ['own','max']}
lines=['# Direct assessment of genus crown ages','',
'The dated-tree files reproduce all 957 archived node-age records exactly. A stricter direct assessment identifies 59 usable study-genus records for 49 released genera across 14 families; only 11 records covering ten genera have complete language coverage. The evidence supports a limited descriptive check of genus ages, not a global equal-age claim. All 90 local Phlorest inputs now match their remote pinned Git blob hashes. A source audit records study-specific dating conventions and explicit limits on calendar origins; the ages remain tree-relative.','',
'## Eligibility and age measurement','',
'A projected genus needs at least two distinct sampled languages spanning at least two immediate Glottolog child branches of its genus node. Its dated-tree MRCA must contain no mapped language outside the genus and no unmatched tip. Age measurement requires nonnegative, present branch lengths and either an annotated node height with an observed zero-height tip or an ultrametric branch-derived estimator. Duplicated varieties mapped to one language are retained as a flag and do not satisfy the two-language minimum by themselves.','',
'All usable records in this assessment have annotated median node heights and 95% highest-posterior-density intervals. The point ages are those annotated medians, in years before each tree\'s own time zero. They are not assumed to refer to an identical calendar epoch across publications. Annotations are preserved rather than discarded. These values can differ from the old maximum-root-to-tip-minus-node-depth calculation used in the distance-selection screen.','',
'Partial-coverage records represent the genus crown only through sampled first-split branches; missing languages and incongruent unsampled relationships still limit the interpretation. Strict projected monophyly is stronger than the previous mapped-tip-only check, but it cannot establish monophyly of languages absent from a tree.','',
'## Descriptive summaries','',
'The table counts study-genus records, with repeated studies of a genus retained. Its medians and ranges are record-weighted summaries rather than independent genus estimates or representative global estimates. The two rules produce different partitions and different eligible samples, so differences between their summary ages cannot establish superiority.','',
'| Rule | Delta | Usable records | Distinct genera | Families | Complete-coverage records | Median years | Range years |',
'|---|---:|---:|---:|---:|---:|---:|---|']
for rule in ['own','max']:
 s=r['summary'][rule];lines.append(f"| {rule} | {0.81 if rule=='own' else 0.798:.3f} | {s['study_genus_records']} | {s['distinct_genera']} | {s['families']} | {s['complete_coverage_records']} | {s['median_years']:,.0f} | {s['min_years']:,.0f}–{s['max_years']:,.0f} |")
lines+=['',
'For the released own-rule partition, five of the 59 point estimates exceed 4,000 years. This is not a binomial validation rate: records are selected, coverage is usually partial, and studies and genera are not independent. The historical 3,500–4,000-year characterization motivates the unit but is not a demonstrated age bound of the release.','',
'## Released genera with point ages above 4000 years','',
'| Study | Genus | Sampled languages / genus languages | Median years | 95% HPD years | Clade posterior |',
'|---|---|---:|---:|---|---:|']
for x in usable['own']:
 if x['age_years_tree_time_zero']>4000:
  lines.append(f"| {x['study']} | {x['genus']} | {x['sampled_languages']} / {x['genus_languages']} | {x['age_years_tree_time_zero']:,.0f} | {x['age_hpd_lower']:,.0f}–{x['age_hpd_upper']:,.0f} | {x['clade_posterior']:.3f} |")
lines+=['',
'Intervals for some examples overlap 4,000 years. All five examples have partial language coverage. Treat them as study-specific evidence against interpreting the lexical threshold as a strict common age ceiling, with the mapping and tree assumptions retained.','',
'## Family summaries for the released partition','',
'| Family | Study-genus records | Distinct genera | Median years | Range years |',
'|---|---:|---:|---:|---|']
for family,s in r['family_summary']['own'].items():lines.append(f"| {family} | {s['study_genus_records']} | {s['distinct_genera']} | {s['median_years']:,.0f} | {s['min_years']:,.0f}–{s['max_years']:,.0f} |")
audit=r['evidence_audit']['own'];shared=r['shared_rule_ages']
lines+=['','## Reused evidence and excluded projections','',
f"Of the 59 usable own-rule records, {audit['usable_records_from_distance_screen_studies']} come from studies used in the original lexical-distance selection screen, and {audit['usable_records_matching_distance_screen_study_node']} match its exact study and Glottolog node. This is a direct descriptive assessment of genera using substantially reused development evidence, not independent validation of the selected distance or partition.",'',
f"The two rules share {shared['study_genus_records']} usable study-genus records covering {shared['distinct_genera']} genus IDs, and all their age estimates are identical. The different pooled age medians arise from which additional clades are eligible, rather than a change in the age of matched clades. They cannot rank the rules.",'',
'Otherwise branch-spanning, strictly monophyletic projections can still be excluded for lack of a supported age estimator. This is a selection limitation, not evidence that the excluded genera are younger, older or unreliable.','',
'| Study | Excluded own projections | Excluded max projections |','|---|---:|---:|']
excluded=set(r['evidence_audit']['own']['otherwise_admissible_exclusions_by_study'])|set(r['evidence_audit']['max']['otherwise_admissible_exclusions_by_study'])
for study in sorted(excluded):
 lines.append(f"| {study} | {r['evidence_audit']['own']['otherwise_admissible_exclusions_by_study'].get(study,0)} | {r['evidence_audit']['max']['otherwise_admissible_exclusions_by_study'].get(study,0)} |")
lines+=['','## Clade support and age uncertainty','',
f"All {audit['usable_records_with_posterior']} usable own records have posterior clade support, and {audit['usable_records_posterior_below_0_95']} are below 0.95. Age HPDs describe uncertainty conditional on the represented clade; they do not replace the probability that the clade exists in the inferred genealogy. The 0.95 threshold is reported descriptively, not imposed as a new eligibility rule. All five point ages above 4,000 years have clade support at least 0.961.",'',
'| Study | Genus | Clade posterior below 0.95 |','|---|---|---:|']
for x in usable['own']:
 if x['clade_posterior'] is not None and x['clade_posterior']<0.95:lines.append(f"| {x['study']} | {x['genus']} | {x['clade_posterior']:.3f} |")
lines+=['',
'Branch validation now checks raw length presence and rejects nonfinite values instead of relying on the parser getter, which converts missing lengths to zero. The 18 current dated trees have no missing or nonfinite nonroot lengths. Two pre-existing negative edges in cathcart_et_al2020 are explicitly recorded; the study remains flagged by the existing conservative validation. All previously reported point ages, intervals and eligibility decisions remain unchanged. Missing and nonfinite input behavior is covered by regression tests.','']
lines+=['','## Limitations and implications for the manuscript','',
'The dated inputs cover 18 studies with supported time units; 14 contribute usable projected crowns for each rule. They are a small and nonrandom subset of world genealogies. Small genera and well-studied families are more likely to have complete coverage. Repeated phylogenetic studies are not independent replications, and summary-tree topology conditions the available node-age annotations. Full posterior trees are not available in the local three-file study caches; the retained HPD annotations do not propagate topology uncertainty through genus assignments.','',
'Positive annotated tip heights, unknown tips, duplicate language mappings, dialect-to-language mappings and Glottolog timespans are recorded for review. Positive heights should not be identified automatically with extinct languages without checking study metadata. The assessment does not assume all tips are contemporaneous.','',
'The revision can directly report this restricted assessment, explain the variation and uncertainty, and remove any implication that agreement with dated-node distances validates equal-aged genera. It should preserve the distinction between a divergence threshold and a time-depth threshold. A formal test claiming global age comparability would exceed the coverage and design of these data.','',
'The source audit in ../source_audit/dating_sources.md records 14 contributing studies, their units and stated calendar origins where established. Five publications explicitly identify an origin; nine remain unestablished at that level, so no common calendar epoch is imposed. All 90 local input files match the remote pinned Git blob hashes. The historical branch-derived extraction is reproducible, while the direct assessment preserves the more appropriate annotated medians and intervals; the two estimators should not be conflated. Publication headline ages can also summarize a different posterior quantity than the archived annotated tree.','',
'## Reproduction','',
'Run ../assess_genus_ages.py with the dataset virtual environment; PHLOREST can select another input directory. Run this writer to regenerate the report. genus_ages.csv records every candidate projection and exclusion flag, tip_mapping.csv retains individual tip mappings and temporal metadata, and results.json includes study inventories, family summaries and local file hashes. reproduced/ages.json is the exact reconstruction of the archived extraction. The manuscript remains unchanged; this age assessment does not alter the reference partition.','']
(P/'report.md').write_text('\n'.join(lines))
print('Wrote age assessment report with explicit coverage and dating limitations.')
