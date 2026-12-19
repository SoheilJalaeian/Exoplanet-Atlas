# Temperature pilot evidence audit

This historical pilot is frozen. See the [v1 research report](RESEARCH.md) for the expanded sample and catalog scores.

**19 December 2026 · audit-v1** · [Source versions](../data/reference/sources.json) · [Cohort flow](cohort.csv) · [Linkage counts](linkage.csv) · [Comparison](trappist1.csv)

The catalog screen yields **1,066 candidates** across 874 hosts. The scored pilot remains the seven planets with the shared [Ducrot et al. temperature reference](https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8). The larger pool mixes temperature sources and assumptions. None of the three reviewed groups meets the roadmap's minimum sample size for rankings.

[![TRAPPIST-1 comparison by planet and strain, including exclusions](trappist1.svg)](trappist1.svg)

Open the [standalone figure](trappist1.svg) and select a strain to read its source. For planet c, 66.55 °C falls inside the intervals for KOD1 and EJ3 and below the interval for 1A. For d, 13.05 °C is above the upper bound for strain 37. DSM 6242 has no accepted lower bound, so its result stays unknown and contributes to neither count. All comparisons use nominal equilibrium temperatures. Surface environments and survival remain unknown.

## From 6,488 planets to the provisional pool

The [screen](../src/mapper/cohort.py) assigns one decision per row at each inclusive radius cutoff. It first sets aside 59 controversial rows, 44 missing radii and four radius limits. The remaining 6,381 rows split as follows.

| Radius cutoff in Earth radii | Above cutoff | Inferred radius | Uncertain radius source | No usable temperature after radius checks | Candidates | With provisional gravity |
|---:|---:|---:|---:|---:|---:|---:|
| 1.4 | 5,536 | 48 | 16 | 38 | 743 | 54 |
| 1.6 | 5,176 | 63 | 24 | 52 | 1,066 | 96 |
| 1.8 | 4,852 | 84 | 31 | 62 | 1,352 | 127 |

Gravity is a subset of the candidate count. Tightening the default cutoff removes 323 candidates. Relaxing it adds 286. At 1.6, 273 candidates have radius errors that extend above the cutoff and 105 lack usable radius errors. Another 51 planets with inferred radii have usable temperatures and remain separate.

- **Provenance.** A reference to a paper serves as a provisional proxy for a measured radius. Individual measurement methods still need confirmation. [Archive estimates](https://exoplanetarchive.ipac.caltech.edu/docs/pscp_calc.html) and radii linked only to ExoFOP or KOI tables stay outside the pool. Radius alone cannot establish composition.
- **Temperature.** Among the 1,066 candidates, 245 temperatures link to papers, 794 to catalog entries and 27 to archive calculations. Temperature errors are missing for 810 candidates and stellar types for 871. No missing values were imputed.
- **Gravity.** Of the same 1,066, 917 lack a usable literature-linked mass under the stated rules. A further 53 fail the provisional precision check. For example, Kepler-415 b has a catalog mass of 119.9 Earth masses with errors of +102.1 and −87.4. Its gravity stays blank. No temperature comparison requires gravity.

### Physical check

Using [JPL equatorial radii and masses](https://ssd.jpl.nasa.gov/planets/phys_par.html) in Earth units, the roadmap approximation gives 9.810 for Earth, 3.718 for Mars and 8.881 for Venus in m/s². The tabulated equatorial values are 9.80, 3.71 and 8.87 respectively. The [test](../tests/test_audit.py) allows 0.02 m/s² for the approximate Earth normalization. This checks units and arithmetic only.

## From 693 assemblies to seven scored strains

| Source label | Assemblies | No review link | Reviewed | Excluded | Eligible | Distinct eligible species labels / study URLs |
|---|---:|---:|---:|---:|---:|---:|
| Psychrophiles | 148 | 145 | 3 | 1 | 2 | 2 / 2 |
| Mesophiles | 190 | 185 | 5 | 3 | 2 | 2 / 2 |
| Thermophiles | 183 | 183 | 0 | 0 | 0 | 0 / 0 |
| Hyperthermophiles | 77 | 74 | 3 | 0 | 3 | 3 / 3 |
| No temperature label | 95 | 95 | 0 | 0 | 0 | 0 / 0 |

The [metadata](https://zenodo.org/records/17148767) contain 598 temperature labels and 186 pH labels, with 91 assemblies in both sets. Among the 693 unique accessions, 82 rows share an NCBI name with another row. There are 645 distinct names. The audit flags repeats for review and never merges by name alone. The 587 temperature-labeled assemblies without a review link have unknown eligibility. Distinct labels and URLs cannot establish independent biological strains or studies.

**Pilot decision.** Include EN76 and CBA1105 as an exploratory mesophile reference. Retain the two label conflicts and two incomplete abstracts in the [review log](../docs/SOURCE_REGISTER.md). The absence of matches for these two mesophiles says little about the full class. Leave thermophiles unscored until paired evidence is reviewed.

## Rebuild

Run the [README commands](../README.md#run-the-calculation). The local `outputs/audit-v1/` folder contains all planet decisions in `planets.csv`, all assembly decisions in `links.csv`, both summaries and a SHA-256 manifest. The summaries here are checked against those calculations. The full ledgers retain source fields and stay local while redistribution terms are unresolved.
