# Dating-source and pinned-input audit

All 90 local Phlorest inputs (three files for each of 30 studies) match the GitHub blob hashes at the archived pinned commits. This verifies file identity, not correctness of every language mapping or historical calibration. The age assessment was rerun without changing its numerical ages, intervals or eligibility decisions.

Fourteen studies contribute usable projections. Their units and method-specific time conventions are recorded below and in `dating_sources.json`. Explicit calendar origins were found for five publications; nine remain unestablished at the calendar-origin level. An observed zero-height tip establishes a tree-relative zero, not a universal calendar epoch. No dates were shifted or relabelled as calibrated radiocarbon ages.

| Study | Tree unit → years | Publication origin | Usable own records |
|---|---:|---|---:|
| birchall_et_al2016 | years × 1 | 2010 | 1 |
| bouckaert_et_al2012 | years × 1 | not established | 11 |
| bouckaert_et_al2018 | years × 1 | not established | 6 |
| chang_et_al2015 | years × 1 | 2000 | 4 |
| greenhill_et_al2023 | years × 1 | not established | 8 |
| grollemund_et_al2015 | years × 1 | not established | 1 |
| honkola_et_al2013 | centuries × 100 | not established | 3 |
| hruschka_et_al2015 | years × 1 | not established | 1 |
| kitchen_et_al2009 | years × 1 | 2000 | 1 |
| kolipakam_et_al2018 | years × 1 | 2000 | 1 |
| lee2015 | years × 1 | not established | 1 |
| lee_and_hasegawa2013 | years × 1 | not established | 1 |
| sagart_et_al2019 | millennia × 1000 | not established | 6 |
| zhang_et_al2019 | years × 1 | 1950 | 14 |

## Interpretation and remaining limits

The annotations used for all 59 usable own-rule projections provide median heights and 95% HPDs. These are conditional summary-tree quantities, not necessarily the headline mean or median quoted for an entire posterior sample. The Bantu paper explicitly describes its consensus-tree ages as separately estimated. The older distance screen instead used maximum root-to-tip length minus node depth. Reproducing that extraction does not make it the preferred estimator on noncontemporaneous trees.

This audit supports reporting ages in years before each tree’s own time zero, with explicit source conventions where established. It does not establish synchronized calendar ages, independently validate all calibration priors, rerun Bayesian inference, or remove the nonrepresentative sampling and shared development evidence. Differences in dating model, topology, partial coverage and posterior support remain the dominant interpretive limitations.

The Greenhill methods were inspected in the public author preprint. Correction checked on 2026-11-23: the earlier audit mistook DOI 10.1353/lan.2023.0011 for the article DOI; it identifies supplementary material. Crossref registers the existing bibliography DOI 10.1353/lan.0.0276 for the article, while Cambridge lists article DOI 10.1353/lan.2023.0006. Retain the manuscript bibliography DOI; no bibliography correction is needed. See ../claude_review/doi_verification.json for the checked records.

## birchall_et_al2016

§5.2.1, p. 275 (PDF page 21). Historical node priors and collection-date tip priors; the paper explicitly uses 2010 as present and rounds dates to the nearest decade.

[Primary publication](https://doi.org/10.1086/687383); [inspected primary copy](https://pure.mpg.de/rest/items/item_2332314/component/file_2332312/content).

## bouckaert_et_al2012

Main text, analysis of ancient and contemporary languages; Fig. 2. Ancient and contemporary tips are jointly analysed. The main text supports the dated-tree interpretation but does not establish a calendar origin in the inspected text. A full independent calibration-prior audit of the supplementary XML was not completed.

[Primary publication](https://doi.org/10.1126/science.1219669); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4112997/).

## bouckaert_et_al2018

Methods: dating, PDF page 6; results, PDF page 2. Sampling times and an archaeological Wati/Western Desert age prior inform dating. The paper warns that times scale approximately with this calibration; no numerical calendar origin was established in the inspected text.

[Primary publication](https://doi.org/10.1038/s41559-018-0489-3); [inspected primary copy](https://langev.com/pdf/442ac40068c1d8a67a561d0d7f0fcd95c429c265.pdf).

## chang_et_al2015

Table 8 caption, p. 213; earlier-tip dates in Table 7. The caption equates 1950–2000 CE with 50–0 BP and fixes English at 2000 CE = 0 BP. Other contemporary lists are allowed mid-twentieth-century sampling dates. Ancestry constraints and ancient-tip constraints are distinct.

[Primary publication](https://doi.org/10.1353/lan.2015.0005); [inspected primary copy](https://www.ling.upenn.edu/courses/Fall_2019/ling001/LanguageIE_Phylogeny2015.pdf).

## greenhill_et_al2023

Author preprint §2.3, manuscript pp. 8–10 (PDF pages 9–11). Five node priors and one Classical Nahuatl tip prior calibrate the trees. The preprint gives the 1571 dictionary a 445-year tip date; this suggests a modern reference year but does not explicitly define a universal epoch. The public preprint is not silently treated as the final typeset methods.

[Primary publication](https://doi.org/10.1353/lan.0.0276); [inspected primary copy](https://osf.io/download/am68h/).

## grollemund_et_al2015

Fig. 1 caption; SI Materials and Methods: Final MCMC Runs and Calibration Ranges. Four archaeological node calibrations are specified. The authors explicitly distinguish separately estimated ages on the consensus topology from posterior-sample age summaries. Consequently a headline posterior root average need not equal the archived summary-tree root. A numerical calendar origin was not established.

[Primary publication](https://doi.org/10.1073/pnas.1503793112); [inspected primary copy](https://www.pnas.org/content/pnas/112/43/13296.full.pdf).

## honkola_et_al2013

Methods: calibration priors; Fig. 2. Three calibrated nodes use archaeological and linguistic evidence; the figure reports years BP. Phlorest stores centuries, so multiplication by 100 is required. The inspected text does not explicitly identify a calendar origin; BP is not automatically interpreted as 1950.

[Primary publication](https://doi.org/10.1111/jeb.12107); [inspected primary copy](https://bedlan.net/wp-content/uploads/2019/05/honkola_et_al_2013_cultural_and_climatic.pdf).

## hruschka_et_al2015

Methods: the Phylogenetic Model; dated-tree figure. Dictionary dates and a historical Oghuz split calibration inform the clock, with results also expressed as calendar dates. The calendar-to-zero conversion of the archived annotated tree was not independently established; positive tip heights alone are not proof of extinct languages.

[Primary publication](https://doi.org/10.1016/j.cub.2014.10.064); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4291143/).

## kitchen_et_al2009

Methods dating section; Fig. 2 dual BP/CE scale. Five extinct/ancient-language tip dates and historical node constraints calibrate dating. The figure explicitly aligns 0 YBP with 2000 CE. This phylogeny is independent of the Kogan cognate input omitted from redistribution.

[Primary publication](https://doi.org/10.1098/rspb.2009.0408); [inspected primary copy](https://www.researchgate.net/publication/24378389_Bayesian_phylogenetic_analysis_of_Semitic_languages_identifies_an_Early_Bronze_Age_origin_of_Semitic_in_the_Near_East).

## kolipakam_et_al2018

Methods: Subgrouping and dating; Fig. 2. The methods explicitly define present as 2000. Historical calibrations and monophyly constraints are distinguished; uncertainty in family-root dating remains substantial.

[Primary publication](https://doi.org/10.1098/rsos.171504); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC5882685/).

## lee2015

Methods: middle-Korean tip prior; Fig. 1 caption. The Middle Korean tip has a date prior centred on 500 years; the figure explicitly scales node heights to posterior medians. The inspected text does not explicitly establish a numerical calendar zero.

[Primary publication](https://doi.org/10.1371/journal.pone.0128448); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4449120/).

## lee_and_hasegawa2013

Methods: Sakhalin expansion calibration; Fig. 1 caption; Results. A dated Sakhalin expansion informs the clock and the figure uses posterior median heights. The headline posterior root median need not match a particular archived summary-tree annotation. The 1950s vocabulary collection date is not evidence that all BP values use a 1950 origin.

[Primary publication](https://doi.org/10.1371/journal.pone.0062243); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC3637396/).

## sagart_et_al2019

Methods: calibration priors; SI Appendix §4 referenced there. Old Chinese, Old Burmese, Old Tibetan and Tangut have dated-tip calibrations. Phlorest stores millennia, so multiplication by 1000 is required. A numerical common calendar zero was not established from the inspected main text.

[Primary publication](https://doi.org/10.1073/pnas.1817972116); [inspected primary copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC6534992/).

## zhang_et_al2019

Abstract BP definition; Supplementary Discussion §2.4; Supplementary Table 2 (PDF page 17). The article explicitly defines BP relative to AD 1950. Supplementary Table 2 lists dated-tip and internal-node constraints; this verifies the published BP convention, rather than assuming that BP means the same thing across studies.

[Primary publication](https://doi.org/10.1038/s41586-019-1153-z); [inspected primary copy](https://www.nature.com/articles/s41586-019-1153-z).

## Reproduction and evidence

`phlorest_verification.json` stores the 90 pinned Git blob comparisons. `dating_sources.json` stores source locators, units, stated origins, private evidence hashes where a file was obtained, and counts from the rerun assessment. Primary PDFs and full text remain in a private cache outside both repositories. The manuscript and references.bib remain unchanged.
