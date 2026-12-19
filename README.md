# Extremophile Survival Probability Mapper for Rocky Exoplanets

**The first real-data comparison covers all seven TRAPPIST-1 planets.** It checks whether each published equilibrium temperature falls within reported terrestrial growth ranges. These comparisons do not measure surface conditions, survival probabilities or the presence of life.

[Evidence audit](reports/AUDIT.md) · [Figure with study links](reports/trappist1.svg) · [Results CSV](reports/trappist1.csv) · [Project status and checklist](PROJECT_STATUS.md) · [Sources and study links](docs/SOURCE_REGISTER.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [Roadmap](ROADMAP.md)

## What the data show

The [NASA archive](https://doi.org/10.26133/NEA13) returned 6,488 planets. I selected one system with a common temperature reference. [Ducrot et al., Table 4](https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8) gives the equilibrium estimates and uncertainties assuming zero Bond albedo. The [Zenodo metadata](https://zenodo.org/records/17148767) supply class labels for the selected strains. Their growth intervals come from separate published reports.

[![Growth ranges and exclusions by strain for seven TRAPPIST-1 planets](reports/trappist1.svg)](reports/trappist1.svg)

The [catalog audit](reports/AUDIT.md) identifies 1,066 provisional candidates at the 1.6 Earth-radius cutoff. Only TRAPPIST-1 has been scored. Its seven nominal temperatures fall outside both reviewed mesophile ranges. The [linkage summary](reports/linkage.csv) distinguishes unreviewed assemblies from reviewed exclusions.

**How to check one row.** For TRAPPIST-1 c, subtracting 273.15 from 339.7 K gives 66.55 °C. This lies inside the published intervals for [KOD1](https://doi.org/10.1155/2004/204953) and [EJ3](https://pubmed.ncbi.nlm.nih.gov/12807211/) and below the minimum for [1A](https://pubmed.ncbi.nlm.nih.gov/9680332/). The numerator is two and the denominator is three. The conversion preserves the reported uncertainty of ±3.3 °C. The counts use the nominal value only.

**Limits.** Seven of 11 reviewed strains have usable paired bounds and no known class conflict. The [review log](docs/SOURCE_REGISTER.md) explains the four exclusions. A zero means no eligible interval in this small sample contained the estimate. The evidence cannot support class-wide conclusions or rankings.

## Run the calculation

From the project root in PowerShell, create an environment and install the package in editable mode so it can locate the project data. The tested interpreter was Python 3.14.0.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
```

Reproduce the comparison and figure offline using the included [planet](data/reference/planets.csv) and [growth](data/reference/growth.csv) extracts. The commands write the CSV and SVG to [outputs/](outputs/). Four tests skip when the original snapshots are absent.

```powershell
.\.venv\Scripts\python.exe -m mapper --csv outputs/trappist1.csv
.\.venv\Scripts\python.exe -m mapper.figure
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

### Optional source verification

These commands require the original snapshots in [data/raw/](data/raw/). Git excludes those files. The [manifest](data/reference/sources.json) records their URLs and hashes. A new NASA query can return a different catalog.

```powershell
.\.venv\Scripts\python.exe -m mapper --verify-raw
.\.venv\Scripts\python.exe -m mapper.audit
```

## Project layout

- [config/](config/) contains the selected host, references, thermal scenario, original NASA query and a manifest template.
- [src/mapper/](src/mapper/) contains the calculation and source verification. [tests/](tests/) checks the records, scoring and saved report.
- [data/processed/](data/processed/) and [outputs/](outputs/) hold derived files and local runs.
- [reports/](reports/) contains the figure, reviewed results and audit summaries. [app/](app/) is reserved for a future dashboard.

Use [PROJECT_STATUS.md](PROJECT_STATUS.md) for the next action and dated history. Future analyses should preserve missing evidence and cite every numerical input.
