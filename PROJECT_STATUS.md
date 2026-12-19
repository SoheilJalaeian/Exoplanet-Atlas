# Project snapshot and checklist

[README](README.md) · [Roadmap](ROADMAP.md) · [Source register](docs/SOURCE_REGISTER.md) · [Results](reports/trappist1.csv)

## Current snapshot · 2026-12-19

**The first catalog and linkage audits are complete.** The [exploratory temperature pilot](reports/trappist1.svg) covers one system. Source review and validation of the larger candidate pool are still in progress.

| Area | Verified state |
|---|---|
| Sources | NASA PSCompPars returned 6,488 planet rows. Zenodo v1.0.0 supplied 693 metadata rows. [Snapshot manifest](data/reference/sources.json) |
| Planet screen | [1,066 provisional candidates](reports/cohort.csv) at 1.6 Earth radii. 96 pass the additional gravity checks. Seven planets scored. |
| Reviewed scope | [Eleven exact links](reports/linkage.csv) across three temperature groups. Seven eligible strains, four exclusions and 587 temperature-labeled assemblies awaiting review. |
| Results | [21 comparisons](reports/trappist1.csv). TRAPPIST-1 c overlaps two of three reviewed hyperthermophile intervals and d overlaps one of two reviewed psychrophile intervals. No nominal estimate overlaps either eligible mesophile interval. |
| Verification | 18 local tests passed. Source hashes, class conflicts, Solar System checks, catalog totals, the comparison and the [audit summaries](reports/AUDIT.md) are covered. |
| Limits | Small selected sample. Equilibrium estimates only. No measured exoplanet survival, class-wide coverage, predictions or rankings. |
| Next action | Check radius methods and temperature assumptions for additional hosts. Expand the small mesophile and psychrophile samples and review aliases and co-conditions. Resolve reuse terms before sharing raw files. |

## Completed and active work

- [x] Create the Python package, pinned environment, project folders, commands and offline tests.
- [x] Record units, missing-data rules and source decisions in the [dictionary](docs/DATA_DICTIONARY.md) and [register](docs/SOURCE_REGISTER.md).
- [x] Save the NASA query and download the unfiltered results and Zenodo metadata. Record checksums and retrieval times.
- [x] Verify the selected system against [Ducrot et al., Table 4](tests/fixtures/ducrot_table4.csv) and trace the selected ranges to cited papers.
- [x] Exclude the theoretical lower estimate for DSM 6242 and retain the decision in the [review table](data/reference/growth.csv).
- [x] Replace the original demonstration and its tests with published records and a reproducible comparison.
- [x] Reconcile all assembly labels, log unmatched rows, check class criteria and add an exploratory mesophile reference.
- [x] Screen the full catalog at three radius cutoffs, record exclusions and compare gravity with JPL references.
- [x] Plot the seven-planet comparison with a study link for every reviewed strain and explicit exclusions.
- [ ] Verify individual radius and climate references before expanding the scored pilot.
- [ ] Review remaining sources, reuse terms, study conditions, independent observations and unresolved aliases. Repeat a sample review and record disagreements.

## Remaining milestones

| Week | Deliverable still to verify |
|---|---|
| 1–3 | Complete source and independence checks. Review uncertain provenance and duplicate names. |
| 4 | Decide whether to expand the pilot and freeze the v0.1 evidence set and figure. |
| 5–6 | Coverage audit for all five stressors and v0.2 comparisons where evidence supports them. |
| 7–8 | Grouped model evaluation, benchmarks and model card. Keep survival evidence separate. |
| 9 | Interactive dashboard and consistency checks against exported rows. |
| 10 | Clean rebuild, resource measurements, research report and [release checklist](ROADMAP.md#7-release-checklist). |

## Dated history

Refresh the snapshot and append an entry after each meaningful change. Include date, verification, limitations and next action. Keep earlier decisions visible even when superseded.

| Toronto date | Change and evidence | Next action at the time |
|---|---|---|
| 2026-12-19 14:37 | Reviewed the roadmap and defined Stage 0 as the foundation before Week 1. | Create the workspace. |
| 2026-12-19 14:38 | Created the project structure and saved the NASA query. | Check scoring. |
| 2026-12-19 14:40 | Tested the initial offline demonstration, since retired. It supplied no scientific evidence. | Review sources. |
| 2026-12-19 14:41 | Added README, register, dictionary and status tracking. | Begin data review. |
| 2026-12-19 14:44 | Retrieved NASA and Zenodo snapshots. Read the TEMPURA landing page only. | Verify strain identities and reported intervals. |
| 2026-12-19 14:47 | Ran the single-system thermal comparison and saved all rows. | Cross-check the published values. |
| 2026-12-19 14:48 | Ten tests passed on the real records. Updated the roadmap calculation, source register and data dictionary. | Expand evidence review and resolve redistribution terms. |
| 2026-12-19 15:25 | Reconciled 6,488 planets and 693 assemblies. Quarantined two class conflicts. Added two eligible mesophile intervals and verified all 14 earlier results remained unchanged. | Check the figure and export reproducibility. |
| 2026-12-19 15:29 | Rendered the linked figure and rebuilt the audit and comparison. 18 tests passed. Candidate provenance remains provisional and reuse terms remain open. | Verify additional systems and repeat evidence review before expanding. |
