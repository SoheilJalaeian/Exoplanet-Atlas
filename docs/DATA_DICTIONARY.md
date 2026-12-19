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

## Result fields

Each row covers one planet and one reviewed group. The only active scenario is thermal reference A, endpoint growth. The [Kelvin conversion](https://www.nist.gov/si-redefinition/kelvin/kelvin-history) leaves the size of the temperature uncertainty unchanged.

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
