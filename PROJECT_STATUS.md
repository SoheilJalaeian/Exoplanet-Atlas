# Project status · v1.0.0

[Open the mapper](README.md) · [Results](reports/RESEARCH.md) · [Model audit](reports/MODEL_CARD.md) · [Roadmap](ROADMAP.md)

## 19 December 2026 · Local release

| Area | Verified state |
|---|---|
| Catalog | 6,488 rows reconciled. 1,066 candidates at the default radius screen. 1,352 at 1.8 plus 67 inferred-radius cases kept separate. |
| Review | 15 exact assembly links, 11 eligible strains, four exclusions, 583 unreviewed temperature labels. [Expanded review](reports/linkage-v1.csv) |
| Comparison | Four thermal classes and four scenarios. 22,704 rows including sensitivity cohorts. 112 rows in the portable reference. |
| Evidence | Five stressors audited. Only temperature scorable. No class meets the publication threshold for rankings. |
| Evaluation | Five grouped folds, two challenge sets and 175 locked hosts. Exact scoring retained. [Metrics](reports/metrics.csv) |
| Interface | Search, filters, comparison, cell evidence and CSV / Parquet downloads. DOM interaction test passed. Visual browser check unavailable. |
| Release | Local source and report package. No publication, remote pushes or redistribution of the full snapshots. |

## Research limits and future work

- Review additional radius methods and climate assumptions before treating the provisional catalog as uniformly measured. Resolve ambiguous assembly aliases individually.
- Expand paired growth evidence and check co-conditions and study independence with a second reviewer. Literature spot checks and identifier validation cannot replace independent review.
- Revisit combined scenarios only with compatible environmental assumptions, phase checks and evidence. Survival modeling needs comparable timed successes and failures with an independent evaluation set.
- Check redistribution permissions before any external release of snapshots. Retain the dated pilot as a separate historical result.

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
| 2026-12-19 | v1.0.0 local release. Added four strain links, four scenarios, catalog exports, evidence panels, grouped benchmark, interactive map and reproducibility tests. | Independent review, more observations and reuse decisions remain research work. |
