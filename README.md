# Extremophile Survival Probability Mapper for Rocky Exoplanets

**v1.0.0 · Local research dashboard**

**[Open the dashboard](http://127.0.0.1:8765/)** · [First-time setup](#fresh-setup)

On Windows, double-click `Launch Mapper.cmd` in the project folder first. It starts the local server and opens the dashboard in your browser.

Explore how four temperature scenarios change the overlap between planetary equilibrium estimates and terrestrial growth intervals. The default catalog contains **1,066 provisional rocky candidates across 874 hosts**. At the nominal temperature, 39 have at least one match. All cells are exploratory. Survival probability and surface conditions remain unknown.

[Research report](reports/RESEARCH.md) · [Model card](reports/MODEL_CARD.md) · [Five-stressor audit](reports/coverage.csv) · [Reference CSV](reports/reference-v1.csv) · [Sources](docs/SOURCE_REGISTER.md) · [Dictionary](docs/DATA_DICTIONARY.md) · [Status](PROJECT_STATUS.md)

[![TRAPPIST-1 growth-range overlap under four scenarios](reports/scenarios.svg)](reports/scenarios.svg)

## Open the mapper

Keep the launcher window open while using the map. If the browser doesn't open, visit [http://127.0.0.1:8765/](http://127.0.0.1:8765/) on the same computer. If port 8765 is busy, use the address printed in the launcher window. Press Ctrl+C there to stop the server.

Try **TRAPPIST-1 d** and choose **+20 K offset** under **Compare with**. Select a colored cell to see its numerator, denominator, cited strains, excluded evidence and error span. The psychrophile count changes from 2/3 to 0/3 while the mesophile count goes from 0/3 to 3/3. CSV and Parquet downloads include every filtered page and both selected scenarios.

### Fresh setup

Use Python 3.14 on Windows for the pinned analysis environment. Run these commands in PowerShell at the project root. An editable install keeps project data and configuration discoverable.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m app.server --open
```

Without local snapshots the server uses the seven-planet reference extract, including all four classes and offsets. Use `--reference` to request that mode explicitly, `--port 8766` to change the port or `--bundle outputs/<run-id>` to inspect a specific verified build. See [dashboard notes](app/README.md).

## Reproduce the release

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m mapper.build
& $python -m pytest -q -p no:cacheprovider
& $python tools/heatmap.py
```

The offline build produces 112 comparisons. [Published rows](reports/reference-v1.csv) are checked by the tests. Tests for raw files and saved benchmark predictions skip when those inputs are absent. The original three-class pilot is frozen separately. Rebuild its [21 rows](reports/trappist1.csv) and [linked figure](reports/trappist1.svg) with `python -m mapper --csv outputs/trappist1.csv` and `python -m mapper.figure`.

### Full catalog and benchmark

Keep all four frozen originals under [data/raw](data/raw/README.md). The [manifest](data/reference/sources.json) records URLs, the query, retrieval times and checksums. `python tools/fetch.py --download` attempts to retrieve missing files and saves only exact matches. A live archive or landing page can change. If a digest differs, restore the original snapshot or use the offline reference. The full run fails closed on mismatches.

```powershell
& $python tools/fetch.py
& $python -m mapper.build --catalog --benchmark
```

Each build prints a directory under `outputs/`. It contains the run manifest with hashes, planet and score tables in CSV and Parquet, evidence, coverage and sensitivity summaries. The catalog adds planet and assembly ledgers, filter counts and, with `--benchmark`, predictions, groups, metrics, largest errors and machine measurements. Repeating the same inputs reuses the same directory. The catalog includes radius sensitivity up to 1.8 Earth radii and a separate inferred-radius cohort.

The app uses direct inclusive interval counts. XGBoost was slower and had larger errors than a temperature-only tree. [Study limitations](reports/RESEARCH.md) explain why no rank, probability or combined-stressor result is issued. The [roadmap](ROADMAP.md) describes the design and [project status](PROJECT_STATUS.md) records the release decisions.

Run `python tools/package.py` for a versioned local ZIP of source, reviewed extracts and reports. It excludes the virtual environment, raw archives and full catalog outputs. No remote release is required.
