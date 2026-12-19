# Growth-range overlap across rocky exoplanet candidates

19 December 2026 · v1.0.0 · catalog-1.0.0-54bf2ac28471

**39 of 1,066 candidates have at least one match at the nominal equilibrium temperature.** Across the four temperature assumptions, 62 planets change overlap in at least one class. A match means the reference temperature is inside a published terrestrial interval. Neither the existence of that environment nor the survival of an organism there was observed.

[![TRAPPIST-1 temperature scenarios](scenarios.svg)](scenarios.svg)

## Sample and selection

The [catalog audit](AUDIT.md) partitions 6,488 records using [NASA PSCompPars](https://doi.org/10.26133/NEA13). At 1.6 Earth radii, 1,066 provisional candidates represent 874 hosts. Tightening the radius limit to 1.4 leaves 743. Relaxing it to 1.8 adds 286 to the default. At the default, 273 radii have reported errors crossing the cutoff and 105 lack usable errors. A further 51 inferred radii with usable temperatures are kept separate. Including the wider screen and 67 inferred cases at 1.8 gives 1,419 unique objects and 22,704 planet × class × scenario rows. [Cohort counts](cohort.csv)

The seven TRAPPIST-1 planets remain the common-reference subset. The wider survey admits literature-linked radii as provisional measurement proxies. For example, [Torres et al., Table 8, KOI-0571.05](https://arxiv.org/pdf/1501.01101#page=18) give a transit-based radius of 1.17 Earth radii for Kepler-186 f. Its 177 K catalog estimate comes from the KOI table. [Kepler's temperature definition](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html) assumes a Bond albedo of 0.3 and uniform heat redistribution. [Ducrot et al.](https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8) assume zero albedo for TRAPPIST-1. The wider survey mixes references. The other individual papers have not all been checked.

[JPL gravity checks](AUDIT.md#physical-check) agree within 0.02 m/s² for three Solar System examples. [NASA mean temperatures](https://science.nasa.gov/resource/solar-system-temperatures/) are 15 °C for Earth, −65 °C for Mars and 464 °C for Venus. The dense atmosphere of Venus illustrates why equilibrium values alone cannot establish surface temperature. Gravity and insolation are never proxies for pressure and radiation dose.

## What changed across scenarios

The entries below count distinct planets with one or more matches within each class. A planet can contribute to multiple classes. Offsets carry no assigned likelihood. All 1,066 candidates and the same 11 strains are used in each row.

| Offset | Psychrophiles | Mesophiles | Thermophiles | Hyperthermophiles | Any class |
|---|---:|---:|---:|---:|---:|
| −20 K | 9 | 8 | 13 | 34 | 50 |
| 0 K | 8 | 5 | 13 | 26 | 39 |
| +20 K | 5 | 4 | 8 | 18 | 27 |
| +40 K | 4 | 4 | 5 | 16 | 24 |

- **Planet c** has a reference temperature of 339.7 K, or 66.55 °C. KOD1 and EJ3 include it and 1A does not. The hyperthermophile result is 2/3. At −20 K it becomes 0/3. Both eligible thermophiles include the nominal value.
- **Planet d** at 13.05 °C overlaps 273-4 and R15, giving 2/3 psychrophiles. R15 is new since the original 1/2 pilot result. At +20 K the same planet has 0/3 psychrophiles and 3/3 mesophiles.
- **Planet e** has no nominal match. At +20 K its −3.45 °C scenario overlaps two psychrophile intervals. These changes illustrate sensitivity to assumptions. None establishes a defensible ordering of c, d and e.

Only 256 default candidates have a usable two-sided temperature error span. Over all four scenarios, 152 of their 4,096 class comparisons have different minimum and maximum scores within that span. The calculation includes every interval boundary and intervening segment. No distribution is justified, so no random draws or confidence levels are assigned. With only two or three studies per class, sampling intervals would be unstable.

## What the evidence supports

[Expanded linkage](linkage-v1.csv) reconciles all 693 assemblies. Of 598 temperature labels, 583 remain unreviewed. Fifteen exact links yielded 11 included strains, 11 distinct binomial labels and 11 source URLs. Identity and study independence are provisional. The [source register](../docs/SOURCE_REGISTER.md) records the exclusions and repeated checks. This convenience sample cannot estimate whole-class prevalence.

| Group | Eligible / reviewed | Distinct eligible species | Reviewed coverage |
|---|---:|---:|---:|
| Psychrophiles | 3 / 4 | 3 | 75% |
| Mesophiles | 3 / 6 | 3 | 50% |
| Thermophiles | 2 / 2 | 2 | 100% |
| Hyperthermophiles | 3 / 3 | 3 | 100% |

The ranking rule requires ten strains, three species and 50% reviewed coverage. Even reducing the strain floor to five leaves no supported class. At three, three groups would pass using only three observations each. This would disproportionately reward sparse reviews. No rankings, rank changes or top-ten metrics are released.

The [five-stressor audit](coverage.csv) includes five pH intervals and four salt intervals. The pressure observation has one positive point. The gamma exposure concerns an enrichment and lacks a comparable timed strain outcome. Aqueous phase, compatible media, joint conditions, shielding and exposure histories are unresolved. Scenarios C and D remain descriptive. The evidence inventory contains zero comparable, time-defined strain survival successes or failures for a common endpoint. No survival classifier was fitted.

## Reproduction and cost

The [model card](MODEL_CARD.md) and [measurements](benchmark.json) document the grouped evaluation. The full analysis and benchmark took 8.744 s with a 231.34 MiB process peak on the test machine. The dashboard's default ten-planet JSON response took a median 27.5 ms per request across five batches of ten in-process calls. This excludes network, browser rendering and startup. Follow the [rebuild instructions](../README.md) to regenerate the local ledgers and [reference results](reference-v1.csv).
