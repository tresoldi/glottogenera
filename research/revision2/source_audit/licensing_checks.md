# Validation-source distribution audit

The author selected retention of licensed material under explicit exceptions and omission of the Semitic input unless permission is established. The locally prepared 1.4.0 distribution implements that decision; no Zenodo record has been edited or published.

## Bantu exception

The pinned [Grollemund Bantu v1.1 metadata](https://github.com/lexibank/grollemundbantu/blob/v1.1/metadata.json) and [licence](https://github.com/lexibank/grollemundbantu/blob/v1.1/LICENSE) explicitly specify CC BY-NC 4.0. Both were read, and their Git blob hashes are recorded in licensing_checks.json. The full licence text is copied to cognates/LICENSE-grollemundbantu, with upstream attribution retained.

Both pair-level screen exports contain Bantu-derived cognate distances. They now have an explicit CC BY-NC 4.0 exception for the whole files and a copy of the licence in results/LICENSE-screen-pairs. The core genus tables remain CC BY 4.0. Root licensing, source documentation and prepared archive description distinguish these assets.

## Semitic input and derivatives

The stated pinned upstream repository files and the possible Lexibank mirror’s licence/metadata files returned 404. This establishes a retrieval failure, not that the work lacks copyright or that no permission could exist. No affirmative redistribution permission was established during this audit.

The next distribution omits kogansemitic.csv (928 rows) and 66 Kogan-labelled rows from each of screen_pairs.csv.gz and screen_pairs_all.csv.gz. Each export retains 12,958 of its previous 13,024 rows. The default exporter excludes these rows even when reading historical local analysis caches. An explicit private-reproduction option requires separately obtained inputs and does not establish permission to distribute them. The independent Kitchen dated Semitic phylogeny is retained.

## Historical results versus current distribution

The historical sixteen-source aggregate JSON summaries and statistical test reports have not been silently replaced. They are documented as v1.3.0 evidence, whereas fifteen source inputs are redistributed. The primary crown estimates, WALS calibration and genus assignments use Glottolog, ASJP and WALS and are unchanged.

A separate descriptive check recalculates within-dataset Spearman correlations from the six-significant-digit exported pair values, requiring at least 30 usable pairs per source. Without Kogan, 12 datasets qualify, compared with 13 in the historical full export:

| Measure | Historical full | Without Kogan |
|---|---:|---:|
| Released ASJP PMI scorer | 0.682947 | 0.674581 |
| Own-PMI variant | 0.684674 | 0.676400 |
| Released ASJP LDND | 0.651571 | 0.641423 |

These are descriptive exclusion results, not independent distance selection or an estimator-isolation experiment. The small PMI difference does not establish superiority or equivalence; the variants also differ in training-pair sampling. No restricted lexical forms or Kogan pair-level evidence are included in the audit output.

The omission does not remove files from historical Git commits or the existing v1.3.0 Zenodo archive. Any correction of that archived record is a separate publication action. The newly prepared files and metadata can be reviewed locally before release.

## Reproduction

Run check_screen_exclusion.py using the dataset virtual environment. It uses the sanitized current export by default. An optional --historical-export points to a separately obtained historical file; it adds only aggregate results and checks that removing Kogan reproduces the current result. distribution_changes.json records removed counts and the omitted input’s hash; screen_exclusion_results.json records correlations and the sanitized export hash. The two input copies and historical exports used for this comparison remain in a private cache outside both repositories.
