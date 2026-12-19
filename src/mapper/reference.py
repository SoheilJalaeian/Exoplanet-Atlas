"""Verify the small literature review against the downloaded source records."""

import csv
import hashlib
import json
import tomllib
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "data" / "reference"
RAW = ROOT / "data" / "raw"


def rows(path, delimiter=","):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=delimiter))


def settings():
    return tomllib.loads((ROOT / "config/pilot.toml").read_text(encoding="utf-8"))


def extract_planets():
    """Select one system, requiring the audited references and unrestricted values."""
    cohort = settings()["cohort"]
    selected = []
    for row in rows(RAW / "nasa.csv"):
        if row["hostname"] != cohort["hostname"]:
            continue
        if (
            any(
                row[key] != "0"
                for key in ("pl_controv_flag", "pl_radelim", "pl_eqtlim")
            )
            or f"refstr={cohort['radius_reference']} " not in row["pl_rade_reflink"]
            or f"refstr={cohort['temperature_reference']} " not in row["pl_eqt_reflink"]
        ):
            raise ValueError(f"Review flags and sources for {row['pl_name']}")
        selected.append(
            {
                k: row[k]
                for k in ("pl_name", "pl_rade", "pl_eqt", "pl_eqterr1", "pl_eqterr2")
            }
        )
    if not selected or len({r["pl_name"] for r in selected}) != len(selected):
        raise ValueError("Missing system or duplicate planet")
    return selected


def class_check(record):
    """Check Safari et al.'s optimum categories without reassigning a label."""
    if not record["optimum_c"]:
        return "no_point_optimum"
    value = float(record["optimum_c"])
    if not isfinite(value):
        raise ValueError("Invalid temperature optimum")
    if value == 45:
        return (
            "ambiguous_boundary"
            if record["group"] in {"Mesophiles", "Thermophiles"}
            else "conflict"
        )
    if value < 20:
        expected = "Psychrophiles"
    elif value < 45:
        expected = "Mesophiles"
    elif value <= 80:
        expected = "Thermophiles"
    else:
        expected = "Hyperthermophiles"
    return "consistent" if record["group"] == expected else "conflict"


def reviewed_growth(*, expanded=False):
    """Validate the evidence once for both the comparison and the audit."""
    records = rows(REFERENCE / "growth.csv")
    if expanded:
        records += rows(REFERENCE / "extension.csv")
    for key in ("assembly", "strain_id"):
        values = {r[key] for r in records}
        if not records or "" in values or len(values) != len(records):
            raise ValueError(f"Empty or duplicate {key} in review")
    for r in records:
        if not (r["group"] and r["source"].startswith("https://") and r["locator"]):
            raise ValueError(f"Review group and citation for {r['assembly']}")
        low, high, optimum = (
            float(r[key]) if r[key] else None for key in ("min_c", "max_c", "optimum_c")
        )
        if any(v is not None and not isfinite(v) for v in (low, high, optimum)):
            raise ValueError(f"Nonfinite temperature for {r['assembly']}")
        if optimum is not None and (
            (low is not None and optimum < low) or (high is not None and optimum > high)
        ):
            raise ValueError(f"Optimum outside bounds for {r['assembly']}")
        check = class_check(r)
        paired = low is not None and high is not None and low <= high
        match r["decision"]:
            case "include":
                valid = paired and check in {"consistent", "no_point_optimum"}
            case "class_conflict":
                valid = paired and check in {"conflict", "ambiguous_boundary"}
            case "theoretical_minimum":
                valid = low is None and high is not None
            case "optimum_only" | "single_point":
                valid = low is None and high is None
            case _:
                valid = False
        if not valid:
            raise ValueError(f"Review decision and bounds for {r['assembly']}")
    return records


def verify_links(metadata, records):
    """Require a unique accession and exact agreement on name and label."""
    by_id = {r["Assembly"]: r for r in metadata}
    if "" in by_id or len(by_id) != len(metadata):
        raise ValueError("Empty or duplicate assembly in metadata")
    for record in records:
        match = by_id.get(record["assembly"])
        if (
            not match
            or match["NCBI_Species"] != record["strain_id"]
            or match["Temperature"] != record["group"]
        ):
            raise ValueError(f"Review identity and group for {record['assembly']}")


def verify_raw():
    """Verify saved files and joins without trusting a species-only match."""
    manifest = json.loads((REFERENCE / "sources.json").read_text(encoding="utf-8"))
    for source in manifest:
        path = RAW / source["filename"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
            raise ValueError(f"Snapshot changed. Review {path.name}")
    if extract_planets() != rows(REFERENCE / "planets.csv"):
        raise ValueError("Planet extract differs from NASA")
    verify_links(rows(RAW / "safari.tsv", "\t"), reviewed_growth())
