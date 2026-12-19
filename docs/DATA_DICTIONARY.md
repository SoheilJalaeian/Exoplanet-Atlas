# Data dictionary

[Source register](SOURCE_REGISTER.md) · [Comparison CSV](../reports/trappist1.csv)

## Planet records

The [planet extract](../data/reference/planets.csv) preserves the NASA PSCompPars field names. The [query](../config/pscomppars.sql) retrieves the full catalog. The [reference check](../src/mapper/reference.py) selects the configured host, checks the controversy and limit flags and requires the reviewed radius and temperature references.

| Field | Meaning | Handling |
|---|---|---|
| `pl_name` | NASA planet identifier | One record per planet. Reject duplicates in the source extraction. |
| `pl_rade` | Radius in Earth radii | Retained as context. Radius alone cannot establish composition. |
| `pl_eqt` | Published equilibrium estimate in kelvin | Require a finite positive value for this system. Never impute a missing temperature. |
| `pl_eqterr1`, `pl_eqterr2` | Signed upper and lower errors in kelvin | Preserve as given. Do not interpret a missing error as zero. |

### Full catalog audit

The local `outputs/audit-v1/planets.csv` preserves every [query](../config/pscomppars.sql) field, including references, signed errors, limits, stellar type, stellar effective temperature in K and insolation in Earth flux units. No units or missing values are changed in these columns.

| Derived field | Rule |
|---|---|
| `radius_status` | Require zero controversy flag, positive finite radius and zero limit flag. Classify archive-calculated radii as inferred. Treat links to ADS, SciXplorer or Nature as literature proxies. Other links require review. |
| `mass_status` | Require a positive finite Earth mass value, zero limit flag, provenance `Mass` and a literature reference for gravity. Keep minimum masses, mass–radius estimates, other provenance and limits separate. |
| `temperature_status`, `temperature_source` | Require a positive finite equilibrium estimate and zero limit flag. Track literature, KOI or ExoFOP catalog, archive calculation and uncertain sources separately. |
| `decision_X` | One outcome per cutoff X in Earth radii. Apply controversy, radius validity, limit, size, radius source and temperature checks in that order. All outcomes through `candidate` in [cohort.csv](../reports/cohort.csv) partition the catalog. Later columns describe subsets. |
| `crosses_X` | True when the lower radius estimate is ≤ X and the upper estimate is > X. Blank if the radius fails initial checks or either signed error is unavailable or invalid. |
| `gravity_status`, `gravity_m_s2` | For literature-linked mass and radius, require a negative lower and positive upper error for each, both magnitudes ≤ one third of the nominal value. This provisional precision filter is a project choice with no assumed confidence level. Compute 9.81 × M / R² in Earth units and round to four decimals. Leave unavailable gravity blank. |

## Strain evidence

Each [review row](../data/reference/growth.csv) represents one strain and one selected paper. Metadata joins use the Zenodo fields `Assembly`, `NCBI_Species` and `Temperature`. An assembly is a metadata key and does not automatically identify a unique biological strain across datasets.

| Field | Meaning | Handling |
|---|---|---|
| `assembly` | Versioned accession | Require a unique metadata match. |
| `strain_id` | Source name including the strain identifier | Require a strain-level match. Count each strain once. |
| `group` | Zenodo temperature category | Preserve the label. Check point optima against [published criteria](SOURCE_REGISTER.md) without relabeling. |
| `optimum_c` | Single published optimum in °C | Blank if no point optimum was extracted. Never substitute an optimum for a growth limit. |
| `min_c`, `max_c` | Published terrestrial growth interval in °C | Use both bounds from the same study. Blank means unavailable for scoring. Reject reversed or nonfinite complete intervals. |
| `decision` | Review outcome | Only `include` enters the denominator. Exclusions are `theoretical_minimum`, `class_conflict`, `optimum_only` and `single_point`. |
| `source`, `locator` | Article URL and passage | Required for each record. See the [review decisions](SOURCE_REGISTER.md). |

The local `outputs/audit-v1/links.csv` has one row per accession. It preserves both class dimensions, source species and NCBI names, metadata reference, review citation and exact name frequency across the snapshot. The decision is `unreviewed` for a labeled assembly without a link and `no_temperature_label` when only pH is labeled. The [summary](../reports/linkage.csv) counts both under `unlinked`. The `class_check` field is blank without a review. Otherwise it records `consistent`, `conflict`, `ambiguous_boundary` or `no_point_optimum`. Conflicts can coexist with a different exclusion reason. Distinct eligible species labels and study URLs are descriptive counts. No assembly count is used as a strain denominator.

## Historical pilot result fields

Each row covers one planet and one reviewed group. The pilot scenario is thermal reference A, endpoint growth. The [Kelvin conversion](https://www.nist.gov/si-redefinition/kelvin/kelvin-history) leaves the size of the temperature uncertainty unchanged.

| Field | Calculation or interpretation |
|---|---|
| `planet`, `group` | Keys from the two input tables. |
| `equilibrium_k`, `equilibrium_c` | Catalog nominal temperature and the same value minus 273.15 in °C. Extra decimal places arise from unit conversion. |
| `err_minus_k`, `err_plus_k` | Signed catalog errors. No random draws or surface corrections. |
| `reviewed`, `eligible` | Number of reviewed strains and subset with accepted paired bounds. Neither count represents full class size. |
| `matches`, `matching_strains` | Count and identities satisfying minimum ≤ nominal temperature ≤ maximum. |
| `sample_overlap_pct` | 100 × matches / eligible for this single comparison. Blank if no eligible records. Round only for export. |
| `status` | Exploratory for the reviewed sample. A reason replaces the label for insufficient evidence. |

Further work requires original study conditions, exposure duration, taxon identity, duplicate review and comparable measurements for each added axis. No pH, pressure, salinity, radiation or viability values are inferred here.

## Release v1

The [release configuration](../config/release.toml) defines four signed offsets in kelvin, one axis and the growth endpoint. Each run is identified by scope, version and a digest of input, configuration, analysis source and pin-file hashes. The catalog and reference IDs differ even for common rows.

- **planets** joins by `planet`. The candidate cohort uses literature-linked radii. The inferred cohort is always separate. Radius is in Earth radii, equilibrium and signed errors in K, gravity in m/s², insolation in Earth flux units and stellar temperature in K. The first spectral letter groups host types. Unknown values are blank or labeled Unknown. Only the full catalog supplies additional planet context. The original links and complete decision columns remain in the local ledger.
- **records** combines the pilot and extension. Each eligible strain has one closed interval. Species counts use the first two name tokens for this reviewed set, study counts use distinct URLs. **observations** stores a range or one point in original units and its endpoint and context. Missing duration or exposure details remain unknown. The narrow source key is the assembly and axis. A future second observation on the same axis requires a study-level key.
- **coverage** counts records and paired bounds within each reviewed group. Thermal pairs must pass all review checks. Other pairs are descriptive original-unit ranges. Scorable counts require a matching environmental scenario. Counts describe only the reviewed subset.
- **scores** has one row per planet, scenario, group, endpoint and required axis set. Temperature in °C equals equilibrium K + offset K − 273.15. Nonpositive shifted K invalidates the one draw. The denominator is eligible strains times valid draws. Matches use closed intervals. `temperature_outside_pct` counts failures. The score and outside percentage are blank without a denominator. `coverage_pct` is 100 × eligible / reviewed. Status records the quality or insufficient data, with a reason for the latter.
- **low_pct / high_pct** are extrema over the full signed catalog error span after the offset. Both signed errors and positive absolute temperature across the span are required. This is deterministic sensitivity, with no probability interpretation. **sensitivity** reports extrema across scenario point scores, with spread in percentage points.
- **benchmark** stores predictions in fractions. Error fields ending in `_pp` use percentage points. Fold assignments partition hosts within each split. See the [model card](../reports/MODEL_CARD.md).
