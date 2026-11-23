# Revision validation for glottogenera 1.4.0

These scripts and derived outputs reproduce the additional checks reported in the revised Data Descriptor and Supplementary Information S1. They were completed before the final submission pass. They do not replace the reference partition or the historical v1.3.0 screen. Method choices and numerical outputs are preserved.

## Contents

- comparison/: own versus descendant-maximum rules and calibration alternatives.
- lexical_profile/, lexical_sensitivity/, lexical_retraining/: eligibility, overlap, loans and scorer sensitivity, with saved scorer/node values and settings.
- tree_resolution/: controlled tree contractions, including saved trees/node values and per-family summaries.
- sparse_descendants/: the 27 flagged genera, supporting pair counts and 1,147 affected languages.
- review_followup/: fair within-rule comparisons and saved-fold calibration checks.
- age_assessment/: projected genus ages, tip mapping, eligibility, posterior support and historical extraction reproduction.
- source_audit/: primary-reference locators, dated-study conventions, pinned input verification and licensing/exclusion evidence.

The source files originally lived in the manuscript repository’s revision2 directory. source_manifest.json records their copied hashes; these are historical provenance hashes, not a claim that raw fetched caches are redistributed. Historical report statements such as “the manuscript remains unchanged” describe the analysis checkpoint when that report was produced.

## Reproduction

From an absolute dataset checkout path, create/install its virtual environment with the documented research dependencies. Set GLOTTOGENERA to that checkout before running any script. Obtain ASJP/WALS at the pinned versions with `python -m glottogenera fetch`. For dated analyses, fetch the exact Phlorest files using:

```sh
export GLOTTOGENERA="$(pwd)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python research/divergence/fetch_phlorest.py /path/to/phlorest research/divergence/results/phlorest_manifest.json
export PHLOREST=/path/to/phlorest
```

Use the project Python for the existing entry points:

```sh
python research/revision2/compare_rules.py
python research/revision2/profile_lexical.py
python research/revision2/run_lexical_sensitivity.py
python research/revision2/retrain_lexical_sensitivity.py
python research/revision2/tree_resolution.py
python research/revision2/sparse_descendants.py
python research/revision2/post_review_checks.py
python research/revision2/assess_genus_ages.py
python research/revision2/source_audit/check_screen_exclusion.py
```

The scripts write their outputs beside themselves. The read-only checks and saved results can be inspected without rerunning these analyses. The tests test_age_validation.py and test_membership_comparison.py check age parsing and complete-member-set comparisons.

No raw lexical caches, full papers, historical pickles or Kogan cognate input are included. Source trees are fetched from the pinned upstream commits. The historical full screen needs a separately obtained lawful Kogan input; reproducing core genus production does not. The exclusion script defaults to the sanitized current export and accepts a separately supplied historical export only for comparison.

## Licences

Code is MIT, with the repository’s documented vendored-code exceptions. Derived genus/revision tables are CC BY 4.0 with upstream attribution in the source metadata and manuscript references. The original Bantu cognate input and both pair-level screen exports retain the explicit CC BY-NC 4.0 exceptions documented in ../divergence/. No omitted Kogan pair-level evidence is included here.
