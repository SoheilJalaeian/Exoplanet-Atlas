# Source register

[Project status](../PROJECT_STATUS.md) · [Data dictionary](DATA_DICTIONARY.md) · [Roadmap evidence plan](../ROADMAP.md#3-assemble-the-evidence)

## Evidence used on 2026-12-19

The [snapshot manifest](../data/reference/sources.json) records exact request URLs, UTC download completion times from local file timestamps, SHA-256 hashes and attribution. Raw files stay local. The [planet extract](../data/reference/planets.csv) and [strain review](../data/reference/growth.csv) support offline checks. The second file is a manual literature extraction linked to metadata by assembly and exact strain name.

- **NASA Exoplanet Archive** — [PSCompPars](https://doi.org/10.26133/NEA13), 6,488 rows from the [query](../config/pscomppars.sql). All seven rows for TRAPPIST-1 have clear controversy and limit flags. Radii cite [Agol et al.](https://ui.adsabs.harvard.edu/abs/2021PSJ.....2....1A/abstract). Temperatures and uncertainties agree with [Ducrot et al., Table 4](https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8), which assumes zero Bond albedo. Caltech operates the NASA Exoplanet Archive for NASA's Exoplanet Exploration Program. See [archive acknowledgment guidance](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html) and [Christiansen et al.](https://doi.org/10.3847/PSJ/ade3c2).
- **Safari et al.** — [Zenodo v1.0.0](https://zenodo.org/records/17148767), 693 metadata rows. The downloaded TSV matches the repository MD5. The [linkage audit](../reports/linkage.csv) reconciles all 598 temperature labels, 186 pH labels and 91 shared assemblies. Each row identifies an assembly. Distinct strain counts across the full archive remain unverified. Zenodo reports open access but its record lacks an explicit license field. Do not assume permission to redistribute the source files.
- **Temperature evidence** — The papers below provide the numerical ranges. The Zenodo label determines grouping. Conflicts with the published class criteria are excluded pending review. No temperature is inferred from a label, sampling site or genome. The review is a convenience sample selected for traceable identifiers and accessible reports. Different studies have different environmental conditions. The analysis compares temperature alone.

| Strain | Reported growth range (°C) | Evidence and decision |
|---|---:|---|
| Psychrobacter arcticus 273-4 | −10 to 28 | [Strain study, introduction](https://doi.org/10.1128/JB.01377-08) summarizes a confirmed experimental range. |
| Psychromonas ingrahamii 37 | −12 to 10 | [Auman et al., abstract](https://pubmed.ncbi.nlm.nih.gov/16627645/) reports this growth range for strain 37. |
| Methanococcoides burtonii DSM 6242 | Upper bound 29.5 | [Species description](https://www.sciencedirect.com/science/article/pii/S0723202011801177) gives a theoretical minimum and an optimum of 23.4 °C, above the psychrophile threshold. Exclude this row. |
| Thermococcus kodakarensis KOD1 | 60 to 100 | [Species description](https://doi.org/10.1155/2004/204953) uses the previous spelling *kodakaraensis*. [LPSN](https://lpsn.dsmz.de/species/thermococcus-kodakarensis) links the corrected name to KOD1. |
| Thermococcus gammatolerans EJ3 | 55 to 95 | [Jolivet et al., abstract](https://pubmed.ncbi.nlm.nih.gov/12807211/) reports both growth bounds for EJ3. |
| Pyrolobus fumarii 1A | 90 to 113 | [Blöchl et al., abstract](https://pubmed.ncbi.nlm.nih.gov/9680332/) identifies the type strain and both growth bounds. |
| Nitrososphaera viennensis EN76 | 28 to 47 | [Stieglmeier et al., species description](https://pmc.ncbi.nlm.nih.gov/articles/PMC4129164/) reports the interval and a 42 °C optimum. |
| Halapricum salinum strain CBA1105 | 30 to 45 | [Song et al., abstract](https://pubmed.ncbi.nlm.nih.gov/24677144/) gives both bounds and a 37 °C optimum. |
| Halorhabdus utahensis DSM 12940 | 17 to 55 | [Wainø et al., pp. 186 and 189](https://www.bio.davidson.edu/courses/Bio343/papers/Hutahensis.pdf#page=4) identifies AX-2 as DSM 12940. The 50 °C optimum conflicts with the mesophile label. Exclude pending review. |
| Marinobacter santoriniensis NKSG1 | Unknown | [Handley et al., abstract](https://pubmed.ncbi.nlm.nih.gov/19329625/) describes an optimum interval only. Exclude until the limits are verified. |
| Rubrobacter indicoceani SCSIO 08198 | Unknown | [Chen et al., abstract](https://www.microbiologyresearch.org/content/journal/ijsem/10.1099/ijsem.0.003018) describes one observation. Exclude until the limits are verified. |

**Class check.** [Safari et al., temperature dataset](https://doi.org/10.1093/nargab/lqaf189) group organisms by optimal growth temperature. Their categories in °C are below 20 for psychrophiles, 20–45 for mesophiles, 45–80 for thermophiles and above 80 for hyperthermophiles. A point optimum of 45 falls at a shared boundary, so the mapper withholds automatic acceptance. The source label remains intact for conflicts. A missing point optimum does not invalidate paired bounds on its own. Strain 37 has a published upper limit of 10 °C, consistent with the psychrophile label.

These are published ranges under study conditions. They do not establish absolute biological limits. The original sources remain authoritative. Full reuse review is pending before redistribution.

## Source inventory

| Source ID | Locator | Intended use | First review check |
|---|---|---|---|
| `nasa` | [TAP](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html), [columns](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html), [calculations](https://exoplanetarchive.ipac.caltech.edu/docs/pscp_calc.html) | Planet candidates and climate inputs | The [query](../config/pscomppars.sql) ran successfully. All rows screened in the [cohort audit](../reports/AUDIT.md). Individual paper checks remain open. |
| `safari` | [Safari et al., Zenodo v1.0.0](https://zenodo.org/records/17148767) | Class labels from `Extremophiles_metadata.tsv` | Eleven exact links reviewed. Seven eligible, four excluded. Resolve aliases before counting independent strains. |
| `tempura` | [TEMPURA](https://doi.org/10.1264/jsme2.ME20074) | Candidate growth temperature limits | Check access and distinguish paired bounds from optima. Verify strain identity. |
| `bactotraits` | [BactoTraits](https://doi.org/10.24396/ORDAR-182), [methods](https://www.nature.com/articles/s41597-026-06652-2) | Temperature, pH and salt traits | Trace summaries to original observations. A range width alone is insufficient. |
| `bacdive` | [BacDive](https://bacdive.dsmz.de/) | Strain-level evidence and aliases | Check access terms and whether recorded points establish actual limits. |
| `madin` | [Madin et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7275036/) | Taxonomy and coverage checks | Separate preferred conditions from measured limits. |
| `merino` | [Merino et al.](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2019.00780/full) | Find original studies for sparse traits | Verify endpoints in primary reports. |
| `multiple_extremes` | [Review of multiple extremes](https://www.sciencedirect.com/science/article/pii/S0966842X13000206) | Find joint measurements | Check which conditions were tested together and deduplicate studies. |
| `nasa_planets` | [JPL planetary physical parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html) | Solar System gravity checks | [Three equatorial reference rows](../tests/fixtures/jpl_gravity.csv) transcribed with masses in 10²⁴ kg, radii in km and gravity in m/s². |
| `nasa_temperatures` | [Solar System temperatures](https://science.nasa.gov/resource/solar-system-temperatures/) | Temperature sanity checks | Distinguish surface measurements from equilibrium estimates. |

## Record each review and import

1. For each review, append a dated entry below with source ID, exact version, sample inspected, field gaps, terms URL, attribution, reuse decision and unresolved issues. Distinguish the license for data from the license for an article.
2. For each permitted download, copy [the JSON template](../config/source_manifest.template.json) beside the original under `data/raw/<source_id>/<snapshot_id>/`. Fill in the exact URL or DOI, version, UTC retrieval timestamp, query or retrieval recipe, filename and SHA-256 digest of the original bytes. Record the license, terms URL, required credit, redistribution decision and conditions. Never store credentials in a recipe.
3. Use `true` or `false` for a verified redistribution decision and `null` for unresolved terms. Withhold redistribution while unresolved. Where sharing is restricted, provide permitted retrieval instructions and traceable citations. Link run manifests to the source version and digest.
4. Keep review decisions here so they remain visible even when raw files are ignored. Update the [snapshot](../PROJECT_STATUS.md) when a decision changes the pilot scope.

## Review history

| Date | Source ID | Evidence and decision | Open issue |
|---|---|---|---|
| 2026-12-19 | All candidates | Registered roadmap references only | Inspect samples and establish permissions before use |
| 2026-12-19 | nasa | Downloaded the full query result and verified TRAPPIST-1 temperatures against the paper. | Review full-cohort provenance and reuse terms. |
| 2026-12-19 | safari | Verified the metadata checksum and six strain identities. Five usable intervals from the literature. | Confirm reuse terms and expand strain review. |
| 2026-12-19 | tempura | [Landing page](https://togodb.org/db/tempura) references a CC BY-NC 3.0 download agreement. No TEMPURA data used. | Review terms before any bulk import. |
| 2026-12-19 | safari | Checked the v1.0.0 labels against the [paper](https://doi.org/10.1093/nargab/lqaf189). Added five mesophile reviews with two eligible intervals. The [deposit](https://zenodo.org/records/17148767) and saved metadata give no explicit dataset license. | Keep raw data and full ledgers local. Review conflicting labels and co-conditions. |
| 2026-12-19 | nasa | Screened the frozen PSCompPars query using [column definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html) and [archive calculations](https://exoplanetarchive.ipac.caltech.edu/docs/pscp_calc.html). [Acknowledgment guidance](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html) identifies attribution requirements. | Redistribution remains unresolved. Check individual radii and temperature assumptions. |
| 2026-12-19 | nasa_planets | Used the NASA/JPL Solar System Dynamics [physical parameters table](https://ssd.jpl.nasa.gov/planets/phys_par.html) as displayed for Earth, Mars and Venus. All three checks agree within 0.02 m/s². | No bulk table imported. Review reuse terms before release. |

## v1 extension · 19 December 2026

The [additional review](../data/reference/extension.csv) is joined to the original pilot before validation. Four new labels match the frozen Safari accessions, NCBI strain names and temperature classes exactly. The reported species names are used as binomial labels. Repository taxonomic clusters are not independent strain IDs.

| Strain | Reported growth in °C | Primary location and decision |
|---|---:|---|
| Methanolobus psychrophilus R15 | 0–25 | [Zhang et al., Fig. 2 and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC2565969/) describe the methanol-medium observation. Optimum 18 °C. |
| Methanoculleus horonobensis T10 | 25–45 | [Species description, abstract](https://pubmed.ncbi.nlm.nih.gov/23832970/) identifies the anaerobic type strain. The optimum interval 37–42 °C is within the mesophile class. The point field stays blank. |
| Caldicellulosiruptor obsidiansis OB47 | 55–85 | [Species description, abstract](https://pubmed.ncbi.nlm.nih.gov/20023107/) gives optimum 78 °C and type deposit ATCC BAA-2073. |
| Metallosphaera cuprina Ar-4 | 55–75 | [Species description, abstract](https://pubmed.ncbi.nlm.nih.gov/21057050/) gives optimum 65 °C. The extra acidophile label is retained in the raw link ledger. |

The [context table](../data/reference/context.csv) inherits the study URL through each assembly key. T10, OB47 and Ar-4 use the studies above. Re-reading [CBA1105](https://pubmed.ncbi.nlm.nih.gov/24677144/), [1A](https://pubmed.ncbi.nlm.nih.gov/9680332/) and [EJ3](https://pubmed.ncbi.nlm.nih.gov/12807211/) found **zero disagreements in three repeated temperature checks** against the pilot. This was a repeat extraction, without an independent reviewer. The 1A pressure observation supplies a single point. The gamma dose was delivered to enrichments before isolation, so it cannot be coded as a timed EJ3 survival label. Media, duration, joint measurements and salt definitions are incomplete. No nonthermal record enters a score.

The [catalog case check](../reports/RESEARCH.md) compares Kepler-186 f with [Torres et al., Table 8](https://arxiv.org/pdf/1501.01101#page=18) and the [KOI temperature definition](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html). This confirms the reason to separate the common-reference subset from broader comparisons. The [NASA acknowledgment guidance](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html) and [Zenodo record](https://zenodo.org/records/17148767) do not supply an affirmative redistribution decision in this register. Full mirrors and ledgers stay local. Only transcribed observations and citations were added. No new bulk dataset was imported.
