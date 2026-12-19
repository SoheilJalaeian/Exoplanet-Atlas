"""Produce versioned local map bundles from the frozen catalog or offline extract."""

import argparse
import hashlib
import json
import os
import platform
import time

from .audit import audit_links, linkage_summary, write_table
from .cohort import audit_planets, cohort_summary
from .reference import RAW, REFERENCE, ROOT, rows, verify_raw
from .survey import candidates, compare, configuration, coverage, evidence

OUTPUT = ROOT / "outputs"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(full):
    paths = [
        *REFERENCE.glob("*.csv"),
        REFERENCE / "sources.json",
        ROOT / "config/release.toml",
        ROOT / "config/pilot.toml",
        ROOT / "requirements-analysis.txt",
        *sorted((ROOT / "src/mapper").glob("*.py")),
    ]
    if full:
        paths.extend([RAW / "nasa.csv", RAW / "safari.tsv"])
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def resources():
    import psutil

    info = psutil.Process().memory_info()
    return {
        "cpu": platform.processor() or platform.machine(),
        "logical_cpus": psutil.cpu_count(),
        "ram_gib": round(psutil.virtual_memory().total / 2**30, 2),
        "memory_mib": round(getattr(info, "peak_wset", info.rss) / 2**20, 2),
        "measurement": "peak working set"
        if hasattr(info, "peak_wset")
        else "current RSS",
        "python": platform.python_version(),
        "platform": platform.system(),
    }


def build(full=False, output=OUTPUT):
    start = time.perf_counter()
    import pandas as pd

    config = configuration()
    records, observations = evidence()
    ledger = None
    tables = {}
    if full:
        verify_raw()
        ledger = list(audit_planets(rows(RAW / "nasa.csv")))
        links = list(audit_links(rows(RAW / "safari.tsv", "\t"), records))
        tables.update(
            ledger=ledger,
            links=links,
            linkage=list(linkage_summary(links)),
            cohort=list(cohort_summary(ledger)),
        )
    stamps = inputs(full)
    prefix = "catalog" if full else "reference"
    token = hashlib.sha256(json.dumps(stamps, sort_keys=True).encode()).hexdigest()[:12]
    run_id = f"{prefix}-{config['version']}-{token}"
    directory = output / run_id
    directory.mkdir(parents=True, exist_ok=True)
    planets = list(candidates(ledger))
    results = list(compare(planets, records, config, run_id))
    tables.update(
        planets=planets,
        records=records,
        observations=observations,
        coverage=list(coverage(records, observations)),
        scores=results,
    )
    for key, table in tables.items():
        write_table(directory / f"{key}.csv", table)
    scores = pd.DataFrame(results)
    if scores.duplicated(["planet", "scenario", "group", "endpoint", "axes"]).any():
        raise ValueError("Duplicate comparisons")
    scores.to_parquet(directory / "scores.parquet", index=False)
    pd.DataFrame(planets).to_parquet(directory / "planets.parquet", index=False)
    summary = (
        scores.groupby(["planet", "group", "cohort"], sort=False)
        .sample_overlap_pct.agg(["min", "max"])
        .reset_index()
    )
    summary["spread_pp"] = (summary["max"] - summary["min"]).round(2)
    summary.to_csv(directory / "sensitivity.csv", index=False)
    manifest = {
        "run_id": run_id,
        "scope": prefix,
        "configuration": config,
        "inputs": stamps,
        "sources": json.loads((REFERENCE / "sources.json").read_text(encoding="utf-8")),
        "counts": {key: len(table) for key, table in tables.items()},
        "files": {
            p.name: digest(p)
            for p in sorted(directory.iterdir())
            if p.suffix in (".csv", ".parquet")
        },
        "machine": resources(),
        "elapsed_seconds": round(time.perf_counter() - start, 3),
    }
    (directory / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return directory


def check(directory):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    for name, value in manifest["files"].items():
        if digest(directory / name) != value:
            raise ValueError(f"Changed output {name}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog", action="store_true", help="Require the frozen snapshots"
    )
    parser.add_argument(
        "--benchmark", action="store_true", help="Evaluate on disjoint catalog hosts"
    )
    args = parser.parse_args()
    if args.benchmark and not args.catalog:
        parser.error(
            "The single reference host cannot support grouped evaluation. Use --catalog."
        )
    start = time.perf_counter()
    path = build(args.catalog)
    print(path, flush=True)
    print(check(path)["counts"], flush=True)
    if args.benchmark:
        os.environ["OMP_NUM_THREADS"] = "1"
        from .benchmark import evaluate

        evaluate(path, start)


if __name__ == "__main__":
    main()
