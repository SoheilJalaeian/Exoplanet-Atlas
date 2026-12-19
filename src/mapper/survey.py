"""Catalog comparison with separate evidence, assumptions and score records."""

import math
import re
import tomllib
from decimal import Decimal
from itertools import pairwise
from urllib.parse import urljoin

from .cohort import number
from .reference import REFERENCE, ROOT, reviewed_growth, rows, settings
from .scoring import score

GROUPS = ("Psychrophiles", "Mesophiles", "Thermophiles", "Hyperthermophiles")
GAPS = {
    "pH": "No comparable aqueous habitat or medium specified.",
    "salinity": "No habitat composition. Salt definitions and units differ.",
    "pressure": "No paired pressure limits or pressure regime.",
    "radiation": "No comparable strain endpoint, dose history or exposure duration.",
}


def configuration():
    config = tomllib.loads((ROOT / "config/release.toml").read_text(encoding="utf-8"))
    if any(
        config[k] != v
        for k, v in {
            "axis": "temperature_c",
            "endpoint": "growth",
            "unit": "K",
            "source": "pscomppars.pl_eqt",
        }.items()
    ):
        raise ValueError("Unsupported scenario definition")
    offsets = config["offsets_k"]
    if offsets.get("A") != 0 or not all(
        type(v) in (int, float) and math.isfinite(v) for v in offsets.values()
    ):
        raise ValueError("Invalid temperature offsets")
    return config


def evidence():
    by_id = {}
    for row in reviewed_growth(expanded=True):
        if row["group"] not in GROUPS:
            raise ValueError("Unknown class")
        by_id[row["assembly"]] = dict(
            row, species=" ".join(row["strain_id"].split()[:2])
        )
    observations = []
    seen = set()
    for row in rows(REFERENCE / "context.csv"):
        key = row["assembly"], row["axis"]
        parent = by_id[row["assembly"]]
        values = [float(row[k]) if row[k] else None for k in ("low", "high", "point")]
        if any(v is not None and not math.isfinite(v) for v in values):
            raise ValueError("Invalid observation")
        low, high, point = values
        if (
            key in seen
            or row["axis"] not in GAPS
            or not all(row[k] for k in ("endpoint", "unit", "context"))
        ):
            raise ValueError("Invalid or duplicate observation")
        if point is None:
            if low is None or high is None or high < low:
                raise ValueError("Missing or inverted limits")
        elif low is not None or high is not None:
            raise ValueError("Point and range mixed")
        seen.add(key)
        observations.append(
            {
                **row,
                **{k: parent[k] for k in ("group", "strain_id", "species", "source")},
            }
        )
    return list(by_id.values()), observations


def coverage(records, observations):
    for group in GROUPS:
        reviewed = [r for r in records if r["group"] == group]
        for axis in ("temperature", *GAPS):
            source = (
                reviewed
                if axis == "temperature"
                else [
                    r for r in observations if r["group"] == group and r["axis"] == axis
                ]
            )
            paired = [
                r for r in source if r.get("decision") == "include" or r.get("low")
            ]
            yield {
                "group": group,
                "axis": axis,
                "reviewed": len(reviewed),
                "records": len(source),
                "endpoints": " | ".join(
                    sorted({r.get("endpoint", "growth") for r in source})
                ),
                "paired": len(paired),
                "species": len({r["species"] for r in paired}),
                "studies": len({r["source"] for r in paired}),
                "scorable": len(paired) if axis == "temperature" else 0,
                "reason": GAPS.get(axis, "Exploratory thermal comparison"),
            }


def citation(link):
    match = re.search(r"href=([^ >]+)", link)
    return (
        urljoin("https://exoplanetarchive.ipac.caltech.edu", match[1]) if match else ""
    )


def quantity(raw):
    value = number(raw)
    return float(value) if value is not None else None


def candidates(ledger=None):
    pilot = settings()["cohort"]["hostname"]
    for r in ledger if ledger is not None else rows(REFERENCE / "planets.csv"):
        if ledger is None:
            r = dict(
                r,
                hostname=pilot,
                temperature_source="literature",
                **{"decision_1.8": "candidate"},
            )
        decision = r["decision_1.8"]
        if decision != "candidate" and not (
            decision == "inferred" and r["temperature_status"] == "candidate"
        ):
            continue
        radius, kelvin = quantity(r["pl_rade"]), quantity(r["pl_eqt"])
        if not radius or radius <= 0 or not kelvin or kelvin <= 0:
            raise ValueError("Invalid planet")
        spectral = r.get("st_spectype", "").strip()
        flux = quantity(r.get("pl_insol"))
        teff = quantity(r.get("st_teff"))
        yield dict(
            planet=r["pl_name"],
            host=r["hostname"],
            cohort=decision,
            radius_earth=radius,
            equilibrium_k=kelvin,
            err_minus_k=quantity(r["pl_eqterr2"]),
            err_plus_k=quantity(r["pl_eqterr1"]),
            temperature_source=r["temperature_source"],
            reference_system=r["hostname"] == pilot,
            radius_url=citation(r.get("pl_rade_reflink", ""))
            or (
                "https://ui.adsabs.harvard.edu/abs/2021PSJ.....2....1A/abstract"
                if ledger is None
                else ""
            ),
            temperature_url=citation(r.get("pl_eqt_reflink", ""))
            or (
                "https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8"
                if ledger is None
                else ""
            ),
            gravity_m_s2=float(r["gravity_m_s2"]) if r.get("gravity_m_s2") else None,
            insolation_earth=flux
            if flux and flux > 0 and r.get("pl_insollim") == "0"
            else None,
            spectral_type=spectral or "Unknown",
            stellar_group=spectral[:1].upper() or "Unknown",
            stellar_k=teff if teff and teff > 0 else None,
            **{f"crosses_{x}": r.get(f"crosses_{x}") for x in ("1.4", "1.6", "1.8")},
        )


def limits(p):
    return float(p["min_c"]), float(p["max_c"])


def envelope(temperature, minus, plus, intervals):
    """Exact min/max over a closed error span, including interior discontinuities."""
    if None in (temperature, minus, plus) or not minus <= 0 <= plus or not intervals:
        return None, None
    low, high = [
        float(Decimal(str(temperature)) + Decimal(str(e))) for e in (minus, plus)
    ]
    if low <= -273.15:
        return None, None
    points = {low, high} | {v for pair in intervals for v in pair if low <= v <= high}
    probes = points | {(a + b) / 2 for a, b in pairwise(sorted(points))}
    counts = [sum(a <= x <= b for a, b in intervals) for x in probes]
    return tuple(round(n * 100 / len(intervals), 2) for n in (min(counts), max(counts)))


def classes(records, config):
    for group in GROUPS:
        sample = [r for r in records if r["group"] == group]
        accepted = [r for r in sample if r["decision"] == "include"]
        species = len({r["species"] for r in accepted})
        eligible = len(accepted)
        share = 100 * eligible / len(sample) if sample else None
        supported = bool(
            eligible
            and eligible >= config["min_strains"]
            and species >= config["min_species"]
            and share >= config["min_coverage_pct"]
        )
        meta = {
            "group": group,
            "reviewed": len(sample),
            "eligible": eligible,
            "species": species,
            "studies": len({r["source"] for r in accepted}),
            "coverage_pct": round(share, 2) if share is not None else None,
            "quality": "supported" if supported else "exploratory",
        }
        bounds = {r["strain_id"]: limits(r) for r in accepted}
        strains = [
            {
                "strain_id": r["strain_id"],
                "bounds": {"temperature_c": bounds.get(r["strain_id"])},
            }
            for r in sample
        ]
        yield meta, bounds, strains


def compare(planets, records, config, run_id):
    samples = list(classes(records, config))
    for planet in planets:
        for scenario, delta in config["offsets_k"].items():
            kelvin = Decimal(str(planet["equilibrium_k"])) + Decimal(str(delta))
            temp = float(kelvin - Decimal("273.15")) if kelvin > 0 else None
            for meta, bounds, strains in samples:
                result = score(["temperature_c"], strains, [{"temperature_c": temp}])
                hits = [
                    name
                    for name, (a, b) in bounds.items()
                    if temp is not None and a <= temp <= b
                ]
                low, high = envelope(
                    temp,
                    planet["err_minus_k"],
                    planet["err_plus_k"],
                    list(bounds.values()),
                )
                pct = result.overlap_pct
                yield dict(
                    run_id=run_id,
                    planet=planet["planet"],
                    cohort=planet["cohort"],
                    scenario=scenario,
                    offset_k=delta,
                    endpoint="growth",
                    axes="temperature_c",
                    method="direct",
                    equilibrium_k=planet["equilibrium_k"],
                    temperature_c=temp,
                    **meta,
                    valid_draws=result.valid_draws,
                    invalid_draws=result.invalid_draws,
                    matches=result.matches,
                    pairs=result.pairs,
                    matching_strains=" | ".join(hits),
                    sample_overlap_pct=round(pct, 2) if pct is not None else None,
                    temperature_outside_pct=round(100 - pct, 2)
                    if pct is not None
                    else None,
                    interval_type="catalog error span"
                    if low is not None
                    else "unquantified",
                    low_pct=low,
                    high_pct=high,
                    status="insufficient data" if result.reason else meta["quality"],
                    reason=result.reason or "",
                )
