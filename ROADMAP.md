# Extremophile Survival Probability Mapper for Rocky Exoplanets

**Original delivery plan · v1.0**

See the [local release status](PROJECT_STATUS.md) and [research report](reports/RESEARCH.md) for implemented scope, evidence limits and deviations.

[Delivery plan](#2-delivery-plan) · [Data sources](#3-assemble-the-evidence) · [Scenarios and scoring](#4-turn-planetary-properties-into-explicit-scenarios) · [Models](#5-train-and-evaluate-the-models) · [Laptop workflow](#6-build-the-laptop-workflow) · [Release checklist](#7-release-checklist)

## 1. What the mapper will answer

**For a given rocky-planet candidate, which microbial classes have reported growth ranges that overlap a specified environment, and how much does the answer change when we vary the assumptions?**

The first release will produce a planet-by-class heatmap. Select a cell to see the environmental scenario, contributing records, factors that ruled out matches, and factors that remain unknown. Compare the same planet across scenarios or the same class across planets.

The central constraint is that the proposed sources contain planetary properties and terrestrial microbial observations, with no measured exoplanet survival outcomes. **The primary score will be the percentage of evaluated organism–environment pairs inside reported ranges.** Overlap cannot establish a probability of survival, the presence of liquid water, or the existence of life. A separate prediction track will address survival only if comparable, time-defined observations are available.

Prior work includes an [exoplanet index for rock-dependent extremophiles](https://www.mdpi.com/2075-1729/10/2/10). This project will make the comparison specific to multiple microbial classes and let readers trace each result to individual measurements and assumptions. The most informative result may be a ranking that reverses when one assumption changes.

### Release scope

| Milestone | What the user gets | Evidence required |
|---|---|---|
| **v0.1 · Week 4** | Temperature overlap for a pilot of up to 50 planets, with a cool-adapted class, a heat-adapted class and a mesophile reference | Verified class membership and paired growth bounds |
| **v0.2 · Week 6** | Scenario comparisons, a coverage report for all five stressors and additional classes where supported | Compatible measurements for each displayed combination |
| **v1.0 · Week 10** | Full eligible catalog, interactive map, downloadable results, reproducible pipeline and multi-output model benchmark | Validation report, documented exclusions and resource measurements |
| **Research extension** | Conditional survival estimates for a defined duration and endpoint in a terrestrial test domain | Independent positive and negative outcomes, external evaluation and calibration |

## 2. Delivery plan

Budget **8–12 hours per week** as a planning estimate. Build the first complete path through the data before expanding the number of organisms or training models.

| Week | Work | Deliverable and exit check |
|---|---|---|
| 1 | Define endpoints, class rules, exclusions and reuse permissions. Inspect sample records from each source. | Data dictionary, source register and a hand-calculated example. Each field has units and a missing-data policy. |
| 2 | Retrieve NASA data, flag inferred values, derive gravity and select candidates. | Versioned planet table and counts after every filter. Check gravity against Solar System references. |
| 3 | Link microbial metadata to growth intervals. Start the literature review for sparse traits. | Audited strain table, unresolved matches and counts by class, stressor and endpoint. Verify ten links by hand or all if fewer. |
| 4 | Implement the temperature screen and a small comparison plot. | Reproduce the hand calculation. Trace one match, one exclusion and one unknown from plot to source. |
| 5 | Add pH, salinity, pressure and radiation evidence. Define separate environment scenarios. | Versioned configurations and overlap counts. Decide which combinations can be scored and which remain descriptive. |
| 6 | Compute class scores, uncertainty summaries and ranking sensitivity. | v0.2 heatmap and a report showing how assumptions affect at least two candidate planets, including ties or inconclusive cases. |
| 7 | Freeze evaluation groups and fit simple baselines plus XGBoost. | Out-of-fold predictions, per-class errors and an initial runtime comparison with direct scoring. |
| 8 | Stress-test assumptions, review large errors and run the locked evaluation once. | Model card, data limitations and a written decision on which method powers the map. |
| 9 | Build the interactive views and export workflow. | A reader can inspect any displayed score, reproduce its denominator and export the same filtered results. |
| 10 | Run the full eligible catalog, reproduce from a clean environment and package the release. | Tagged release with tests, frozen inputs or retrieval instructions, results, benchmark and short research report. |

**Schedule fallback.** If evidence is sparse at week 5, complete the temperature map and separate evidence panels on schedule. Keep the five-stressor coverage audit. Publish an explicit reason for each unavailable result.

## 3. Assemble the evidence

### Source register

| Source | Use | Important limitation |
|---|---|---|
| [NASA Exoplanet Archive TAP](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) and [column definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html) | Query `pscomppars` for one composite row per planet. Inspect `ps` for individual published solutions when a value is disputed. | A composite row may combine different publications and [archive calculations](https://exoplanetarchive.ipac.caltech.edu/docs/pscp_calc.html). |
| [Safari et al., Zenodo v1.0.0](https://zenodo.org/records/17148767) | Start with `Extremophiles_metadata.tsv`. The collection covers 693 genomes with temperature and/or pH classes. | Class labels and isolation sites alone cannot supply numerical tolerance bounds. Genome assemblies are unnecessary for v1. |
| [TEMPURA](https://doi.org/10.1264/jsme2.ME20074) | Look up minimum, optimum and maximum growth temperatures. Check strain identities before merging. | An optimum alone cannot define a range. Verify current access and reuse terms during week 1. |
| [BactoTraits data](https://doi.org/10.24396/ORDAR-182), [methods](https://www.nature.com/articles/s41597-026-06652-2) and [BacDive](https://bacdive.dsmz.de/) | Locate strain-level temperature, pH and salt observations. Trace summaries back to reported endpoints. | A range width, preference category or collection of positive points cannot establish two measured limits. |
| [Madin et al. trait synthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7275036/) | Cross-check taxonomy, preferred conditions and gaps in coverage. | Retain the distinction between categorical salinity, optimum pH and quantitative limits. |
| [Merino et al. review](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2019.00780/full) and [review of multiple extremes](https://www.sciencedirect.com/science/article/pii/S0966842X13000206) | Follow references to original reports, especially for pressure, radiation and combined stresses. | Verify the endpoint and context in the primary source before scoring. Avoid counting the same study twice. |
| [NASA planetary fact sheets](https://nssdc.gsfc.nasa.gov/planetary/factsheet/) and [Solar System temperatures](https://science.nasa.gov/resource/solar-system-temperatures/) | Check units, gravity and the distinction between equilibrium and surface conditions using Earth, Mars and Venus. | These comparisons test physical reasoning. They cannot validate biological predictions on exoplanets. |

For every imported file record the URL or DOI, version, retrieval time in UTC, query, checksum, license, attribution and permitted redistribution. Preserve an immutable local copy where allowed. When redistribution is restricted, provide a permitted retrieval recipe and cite the original source.

### Planet selection and transformations

Submit the following starting query to [NASA TAP sync](https://exoplanetarchive.ipac.caltech.edu/TAP/sync) with `format=csv` and the SQL as the URL-encoded `query` parameter. Check the live schema before retrieval and retain the unfiltered snapshot for auditing.

```sql
SELECT pl_name, hostname, pl_controv_flag,
       pl_rade, pl_radeerr1, pl_radeerr2, pl_radelim, pl_rade_reflink,
       pl_bmasse, pl_bmasseerr1, pl_bmasseerr2, pl_bmasselim,
       pl_bmassprov, pl_bmasse_reflink,
       pl_eqt, pl_eqterr1, pl_eqterr2, pl_eqtlim, pl_eqt_reflink,
       pl_insol, pl_insolerr1, pl_insolerr2, pl_insollim, pl_insol_reflink,
       st_spectype, st_teff
FROM pscomppars
ORDER BY pl_name
```

1. **Define the cohort.** Start with uncontested planets with a positive, measured radius up to 1.6 Earth radii. Treat this as a candidate screen motivated by [Rogers (2015)](https://arxiv.org/abs/1407.4457). Radius alone cannot prove composition. Repeat at 1.4 and 1.8 Earth radii and report membership changes.
2. **Audit provenance.** Separate inferred radii, minimum masses, limits, uncertain provenance and controversial entries. Inspect references as well as flags. Keep an exclusion log and a separate exploratory cohort for inferred radii. Flag candidates whose reported errors cross the cutoff.
3. **Derive surface gravity.** With reliable mass and radius in Earth units, use `g = 9.81 × M / R²` in m/s². Leave gravity unknown if mass is missing, inferred from radius alone or only a minimum. Retain the planet for temperature comparisons.
4. **Prepare climate inputs.** Preserve equilibrium temperature in kelvin and insolation in Earth flux units. Convert to °C only at the comparison boundary. Use stellar type and effective temperature for stratified reporting. Flag missing types. Never substitute broadband insolation for a radiation dose or gravity for pressure.
5. **Track missingness.** Require usable equilibrium temperature for the default thermal map. List excluded planets and reasons. Reserve a separately labeled flux-based calculation for a sensitivity analysis with explicit albedo and heat redistribution assumptions.

### Microbial evidence and quality control

Use one row per reported observation. Preserve the original value, units, strain or collection ID, taxon ID, source locator, endpoint, observation duration, co-conditions, bounds, censoring and review status. Keep **growth**, **post-exposure viability** and **dormancy** separate.

| Stressor | Comparable representation | Rule for accepting evidence |
|---|---|---|
| Temperature | °C, minimum, optimum and maximum in separate fields | Use verified growth bounds for the thermal screen. Preserve one-sided observations separately. |
| pH | Reported pH interval and medium context | Require comparable aqueous conditions. Do not infer pH from stellar type. |
| Salinity | Salt identity, concentration and basis, such as g/L NaCl | Keep mass fraction, mass per volume and total dissolved salts distinct unless a supported conversion exists. |
| Pressure | Absolute pressure in MPa with exposure context | Distinguish hydrostatic and atmospheric settings. Record whether a reported maximum was simply the highest pressure tested. |
| Radiation | Ionizing absorbed dose in Gy or UV fluence in J/m², plus exposure duration, type, spectrum where relevant and endpoint | Compare like exposures only. Keep acute viability observations out of growth scores. |

- Link with stable strain identifiers and documented aliases. Review ambiguous matches manually. Use species-only matches in a separate sensitivity analysis.
- Keep a many-to-many class table. Start with psychrophiles, mesophiles, thermophiles and hyperthermophiles, then add acidophiles, alkaliphiles, halophiles, piezophiles and radiation-tolerant groups where documented. Preserve overlapping memberships.
- Record each class definition and its source. Reject inverted bounds, quarantine contradictory records and keep a decision log. Never combine unrelated extrema into a hypothetical strain.
- Count distinct strains, species and original studies for each class and combination of stressors. Review a sample twice and report disagreements. A missing value stays unknown.

## 4. Turn planetary properties into explicit scenarios

Keep the catalog values, model assumptions and resulting habitat conditions in separate tables. A planet can have many scenarios. A scenario can be applied to many planets.

| Scenario | Inputs and calculation | Interpretation |
|---|---|---|
| A. Thermal reference | Compare `pl_eqt − 273.15` with growth intervals. | A common reference for comparing planets. Equilibrium temperature is a blackbody estimate. |
| B. Temperature sensitivity | Repeat A with configurable offsets, initially −20, 0, +20 and +40 K. Keep each result separate. | A hypothetical sweep that reveals ranking reversals. The offsets have no assigned likelihood. |
| C. Hypothetical aqueous habitat | Select a temperature case and a documented set of assumed pH, salt composition and pressure values. Check phase consistency using a cited physical model where applicable. | Conditional chemical and thermal overlap. Suppress physically inconsistent cases and flag unevaluated phase conditions. |
| D. Pressure or radiation exposure | Use a separately sourced pressure regime or radiation exposure scenario with comparable endpoints. Record the assumed shielding and duration for radiation. | A separate evidence panel unless all inputs, biological endpoints and exposure contexts align. |

Each configuration must declare its required axes, units, sources, assumptions, validity checks and scenario ID. Hold the assumptions fixed across planets in a comparison. Without a supported climate model, leave local conditions unknown outside the declared scenario. A subsurface habitat, atmosphere, liquid reservoir, energy source and nutrient supply all require evidence or explicit assumptions.

### Score definition

For one planet, class, scenario and endpoint, fix the required axes before scoring. Use one reviewed interval per eligible strain and axis under comparable conditions. Each strain gets equal weight in the primary analysis.

1. Keep only strains with complete, compatible evidence for the required axes. Report the eligible count over the full class count. Exclude invalid environment draws and report their count separately.
2. For each eligible strain and valid environment draw, assign 1 when **all** required values fall within the corresponding inclusive bounds and 0 otherwise. Marginal ranges measured separately give a screening approximation. Label combinations tested together distinctly.
3. Compute `overlap (%) = 100 × matching pairs / (eligible strains × valid draws)`. Use one draw for a fixed environment. With no eligible strains or valid draws, return **insufficient data** and a reason.
4. Record the fraction of comparisons outside each axis. A pair can fail on multiple axes, so these percentages can sum to more than 100%. Keep different sets of required axes in separate rankings.

**Reference calculation using published data.** [Ducrot et al., Table 4](https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8) report 339.7 ± 3.3 K for TRAPPIST-1 c under a zero Bond albedo assumption. The nominal conversion is 339.7 − 273.15 = 66.55 °C. Of the three reviewed hyperthermophile strains, this falls within the reported ranges of KOD1 and EJ3 and below the minimum for 1A. The resulting 2/3 overlap describes only this reviewed sample. See the [study locators](data/reference/growth.csv) and [complete comparison](reports/trappist1.csv). No survival outcome was observed.

### Uncertainty and evidence thresholds

- **Measurement uncertainty.** Start with nominal values. Use reported upper and lower errors for sensitivity bounds. Where a distribution is justified, generate 256 seeded draws per planet for the pilot and compare against 1,024 draws. Reuse draws across classes and preserve known dependencies. Missing errors mean uncertainty is unquantified.
- **Sampling uncertainty.** Resample by species or study to assess overrepresented lineages and duplicated sources. Show the 5th–95th percentiles of repeated aggregate scores with a label identifying what varied. Avoid interval estimates when independent groups are too few.
- **Assumption sensitivity.** Display the score range and rank changes across scenarios separately from sampling uncertainty. Compare each extended screen with a temperature-only calculation on the same strains to reveal selection effects.
- **Proposed publication rule.** Flag cells with fewer than 10 eligible strains, fewer than three species or less than 50% strain coverage as exploratory. Exclude flagged cells from ranked summaries. Test alternative thresholds and document how these reporting choices affect rankings.

## 5. Train and evaluate the models

### Track A · Multi-output regression for the map

The direct interval calculation is the reference method. Train a model to estimate its outputs for new planetary systems and benchmark whether the approximation has practical value.

| Component | Implementation |
|---|---|
| Training unit | One planet and scenario configuration per row. Train separate model families for different endpoints and required axes. |
| Inputs | Equilibrium temperature, insolation, available gravity, stellar type, stellar effective temperature and explicit scenario variables. Include missingness flags. Exclude identifiers, references, score components and class rankings. |
| Targets | A vector of class overlap fractions in [0, 1]. Mask unavailable targets per class. Never turn unknowns into zeros or normalize classes to sum to one. |
| Baselines | Training-fold class mean, a temperature-only model and the exact calculation for runtime and fidelity comparisons. |
| First learned model | Fit one CPU XGBoost regressor per class with shallow trees and early stopping. Combine outputs into a vector. Tune a small grid inside the training folds. |
| Optional neural model | Try a small shared network with per-class outputs and masked loss only after learning curves show enough independent host systems. Compare on identical splits and compute budgets. |
| Evaluation | Report mean absolute error in percentage points by class, macro-average error, rank correlation and top-10 overlap where enough candidates exist. Include sample counts and ties. |

**Prevent leakage.** Reserve approximately 20% of host stars for a final test when the cohort allows. Use grouped cross-validation on the remainder. Keep every planet, scenario and uncertainty draw from a host together. Fit encoders and any imputers inside training folds. For a small cohort, report grouped cross-validation alone and disclose the absence of an independent test.

**Challenge the model.** Compare temperature-only and full-feature runs. Hold out a stellar-type group and a scenario family as separate extrapolation tests. Flag unsupported inputs in the interface and fall back to direct calculation where possible. Investigate high errors at sharp interval boundaries.

**Proposed promotion criteria.** Use direct scoring by default. Consider the learned approximation for interactive use only if it beats the simple learned baselines, achieves macro error at most 5 percentage points with no supported class above 10 points, and reduces measured latency by at least 2×. Freeze these targets before evaluation. Even perfect agreement establishes only that the model reproduces the reference calculation.

### Track B · Conditional survival classification

1. Inventory published terrestrial observations for a shared biological endpoint, time horizon, organism state and environmental context. Count independent studies, strains and explicitly observed successes and failures. An unreported outcome is unknown.
2. If comparable observations exist, predefine a binary endpoint or a measured viable fraction. Train on the environmental conditions actually recorded in those studies. The planetary scenario layer must supply comparable inputs before applying the model.
3. Compare a prevalence baseline and logistic regression with class-specific XGBoost classifiers. Keep related strains and observations from the same study out of opposite splits. Reserve independent studies for external evaluation and use separate development data for calibration.
4. Report Brier score, calibration plots, precision–recall area, prevalence and uncertainty by class. Abstain outside the observed domain. If independent evaluation is infeasible, publish the evidence audit and retain the overlap map.

Any validated probability remains conditional on the terrestrial endpoint and assumed environment. Applying it to a planet adds uncertainty about whether that environment exists there.

## 6. Build the laptop workflow

Use Python, pandas or Polars, Parquet, scikit-learn, XGBoost, Plotly, Streamlit and pytest. Pin a tested environment. Keep raw data outside version control and store compact, versioned results for the dashboard.

```text
config/                 Cohort rules, classes, scenarios and random seeds
data/raw/               Source snapshots and manifests
data/processed/         Planets, observations, class links and scenario tables
src/mapper/             Ingestion, validation, scoring, modeling and export
tests/fixtures/         Published reference values for regression tests
app/                    Interactive map and evidence views
reports/                Coverage audit, benchmarks, model card and figures
outputs/                Versioned scores, exclusions and run manifest
```

**Proposed run sequence** — `fetch → validate → curate → scenarios → score → train → evaluate → export`. Provide an offline mode using cited records and a separate command to launch the dashboard. Cache downloads, vectorize comparisons and process planets in batches. Aggregate counts as each batch completes instead of storing every strain–draw pair.

**Performance budget.** Aim for a pilot tree-model fit under five minutes and peak memory below 4 GB on the reference laptop. Record CPU, RAM, thread count, dataset sizes, training time, end-to-end time and dashboard latency. If the budget is exceeded, profile first, then reduce the tuning grid or batch size. Keep the evaluation set unchanged.

### Interface and exports

- **Overview.** Rows are planets, columns are organism classes. Use a colorblind-friendly sequential scale from 0 to 100%, gray for unknowns and a visible marker for low coverage. Filter by host type, radius, scenario, endpoint and evidence quality.
- **Cell details.** Show the numerator, denominator, eligible strains, species count, uncertainty, failed axes, excluded evidence and citations. Visually distinguish catalog values, derived quantities and assumptions.
- **Scenario comparison.** Place two maps side by side with the same scale and candidate order. Highlight rank reversals and changes in evidence coverage.
- **Download.** Export tidy CSV and Parquet tables with one row per planet, class, scenario, endpoint and axis set. Include the score, method, counts, interval type and bounds, status, exclusion reason and run ID. Link the run ID to source and configuration versions.

## 7. Release checklist

- [ ] **Data integrity** — Check keys, units, duplicates, provenance, licenses and bounds. Reconcile the number of candidates included and excluded against the source snapshot. Keys, bounds and counts passed. Individual provenance and redistribution review remain open.
- [x] **Physical checks** — Earth inputs yield about 9.81 m/s². Compare Earth, Mars and Venus with NASA references and explain why equilibrium and surface temperatures can diverge.
- [x] **Scoring tests** — Reproduce the worked example. Test inclusive boundaries, no matches, all matches, missing axes, duplicate records and no valid draws. With a fixed cohort and draws, adding a required constraint cannot increase overlap.
- [x] **Model audit** — Verify disjoint host groups, reproduce evaluation metrics and document the decision to use the exact calculation or approximation. Report the status of the survival evidence separately.
- [x] **Reproducibility** — From a clean checkout, run the offline reference calculation and rebuild a published result from pinned inputs. Check that dashboard values match downloaded rows.
- [x] **Research report** — Publish the cohort flow, evidence gaps, scenario comparisons, sensitivity to filtering, model errors, runtime and limitations. Include one well-supported example and one case where no ranking is justified.

See the [current checklist](PROJECT_STATUS.md). The local package follows the sparse-evidence fallback and uses a Python server with a JavaScript interface. The release is local. No public tag was pushed.
