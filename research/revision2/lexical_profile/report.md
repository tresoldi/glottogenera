# Lexical sensitivity input audit and runtime profile

The experimental loader reproduces the release wordlists exactly. Baseline scorer training reproduces all archived training counts: 960,399 candidate word pairs, 82,855 probable cognates in the final iteration and 41 symbols. These checks validate the inputs and training summary; full crown-divergence reproduction is the next gate.

## Coverage and loan inventory

| Language concept requirement | Loans removed | Flagged loans retained |
|---|---:|---:|
| 15 | 5,893 | 5,893 |
| 20 | 5,791 | 5,791 |
| 25 | 5,592 | 5,595 |

Relative to the published 20-concept condition, lowering the cutoff adds 102 languages and raising it removes 199 with loans excluded. Retaining flagged loans at cutoff 20 admits no additional language but changes the selected doculect for 69 already covered languages. At cutoff 25, retaining loans admits three more languages than removing loans.

Across all mapped in-scope doculects, there are 2,169 cleaned core-concept forms explicitly flagged as loans, affecting 822 doculects and 547 languages. These are counts before selecting one doculect per language; they are not the count of loan forms added to the released selected lists. No assertion is made about unflagged loans.

## Measured runtime

Baseline training took 24.1 seconds using one numerical-library thread. Constructing candidate crown pairs took 0.23 seconds. Of 65,528 unique sampled candidate pairs, a deterministic pilot selected 200; 195 had defined distances under the published overlap requirement. Scoring the pilot took 0.33 seconds, extrapolating to approximately 109 seconds for pair scoring alone. Peak process resident memory was approximately 652 MiB.

The pair-scoring estimate excludes calibration, summaries, file I/O and bootstrap. Variation in word length, synonym counts and cache reuse can affect runtime; it is not a measured full-condition runtime. Full sensitivity conditions should run sequentially initially, with actual elapsed time and peak memory recorded. No bootstrap is proposed for the initial screen.

## Next run

Reproduce baseline rounded crown divergences and assignments before computing sensitivity partitions. Then run the eight fixed-scorer conditions in experiment_design.md, followed by targeted retraining. The experiment design records the interaction between language eligibility and pair sampling: admitting short lists can alter the sampled pair pool even if their distances fail the overlap requirement.

The scorer is saved as baseline_scorer.json for exploratory reuse. profile.json and inventory.json contain machine-readable counts and timing; selected_doculects.csv records every selection under the six language-coverage and loan conditions. The baseline scorer is not a new released model, and no manuscript text or release artifact was edited.
