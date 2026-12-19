"""Screen the frozen PSCompPars table. A citation is a provenance proxy only."""

import re
from collections import Counter
from decimal import Decimal

CUTOFFS = tuple(map(Decimal, ("1.4", "1.6", "1.8")))


def number(value):
    if not value:
        return None
    result = Decimal(value)
    return result if result.is_finite() else None


def provenance(link):
    if "refstr=CALCULATED_VALUE " in link:
        return "inferred"
    if re.search(
        r"href=https://(ui\.adsabs\.harvard\.edu|scixplorer\.org|www\.nature\.com)/",
        link,
    ):
        return "literature"
    if "refstr=EXOFOP " in link or "_KOI_TABLE " in link:
        return "catalog"
    return "uncertain"


def gravity(mass, radius):
    """Approximate m/s² from mass and radius in Earth units."""
    return Decimal("9.81") * mass / radius**2


def gravity_status(row, radius_flag, mass_flag):
    """Apply a provisional precision screen, independent of thermal eligibility."""
    if radius_flag != "literature":
        return "radius_unverified"
    if mass_flag != "literature":
        return "mass_unverified"
    for key in ("pl_bmasse", "pl_rade"):
        upper = number(row[key + "err1"])
        lower = number(row[key + "err2"])
        if upper is None or lower is None or not lower < 0 < upper:
            return "missing_or_invalid_errors"
        if 3 * max(upper, -lower) > number(row[key]):
            return "large_relative_error"
    return "provisional"


def mass_status(row):
    if (number(row["pl_bmasse"]) or 0) <= 0:
        return "missing_or_invalid"
    if row["pl_bmasselim"] != "0":
        return "limit_or_unknown"
    if row["pl_bmassprov"] == "M-R relationship":
        return "inferred"
    if row["pl_bmassprov"] == "Msini":
        return "minimum"
    if row["pl_bmassprov"] != "Mass":
        return "other_provenance"
    return provenance(row["pl_bmasse_reflink"])


def radius_status(row, radius):
    if row["pl_controv_flag"] != "0":
        return "controversial_or_unknown"
    if radius is None or radius <= 0:
        return "missing_or_invalid_radius"
    if row["pl_radelim"] != "0":
        return "radius_limit_or_unknown"
    source = provenance(row["pl_rade_reflink"])
    return "uncertain" if source == "catalog" else source


def temperature_status(row):
    if (number(row["pl_eqt"]) or 0) <= 0:
        return "missing_or_invalid_temperature"
    if row["pl_eqtlim"] != "0":
        return "temperature_limit_or_unknown"
    return "candidate"


def audit_planets(planets):
    """Preserve source columns alongside decisions for every threshold."""
    seen = set()
    for row in planets:
        name = row["pl_name"]
        if not name or name in seen:
            raise ValueError(f"Missing or duplicate planet {name!r}")
        seen.add(name)
        radius = number(row["pl_rade"])
        radius_flag = radius_status(row, radius)
        mass_flag = mass_status(row)
        thermal = temperature_status(row)
        quality = gravity_status(row, radius_flag, mass_flag)
        g = None
        if quality == "provisional":
            g = round(gravity(number(row["pl_bmasse"]), radius), 4)
        result = {
            **row,
            "radius_status": radius_flag,
            "mass_status": mass_flag,
            "temperature_status": thermal,
            "temperature_source": provenance(row["pl_eqt_reflink"]),
            "gravity_status": quality,
            "gravity_m_s2": g,
        }
        lower = number(row["pl_radeerr2"])
        upper = number(row["pl_radeerr1"])
        for cutoff in CUTOFFS:
            decision = radius_flag
            crossing = None
            if radius_flag in {"literature", "uncertain", "inferred"}:
                if radius > cutoff:
                    decision = "above_cutoff"
                elif radius_flag == "literature":
                    decision = thermal
                if lower is not None and upper is not None and lower <= 0 <= upper:
                    crossing = radius + lower <= cutoff < radius + upper
            result[f"decision_{cutoff}"] = decision
            result[f"crosses_{cutoff}"] = crossing
        yield result


def cohort_summary(ledger):
    for cutoff in CUTOFFS:
        field = f"decision_{cutoff}"
        counts = Counter(r[field] for r in ledger)
        candidates = [r for r in ledger if r[field] == "candidate"]
        yield {
            "cutoff_earth": cutoff,
            "catalog": len(ledger),
            **{
                key: counts[key]
                for key in (
                    "controversial_or_unknown",
                    "missing_or_invalid_radius",
                    "radius_limit_or_unknown",
                    "above_cutoff",
                    "inferred",
                    "uncertain",
                    "missing_or_invalid_temperature",
                    "temperature_limit_or_unknown",
                    "candidate",
                )
            },
            "inferred_with_temperature": sum(
                r[field] == "inferred" and r["temperature_status"] == "candidate"
                for r in ledger
            ),
            "candidate_crosses_cutoff": sum(
                r[f"crosses_{cutoff}"] is True for r in candidates
            ),
            "candidate_unknown_radius_error": sum(
                r[f"crosses_{cutoff}"] is None for r in candidates
            ),
            "candidate_with_gravity": sum(
                r["gravity_m_s2"] is not None for r in candidates
            ),
            "candidate_catalog_temperature": sum(
                r["temperature_source"] == "catalog" for r in candidates
            ),
            "candidate_calculated_temperature": sum(
                r["temperature_source"] == "inferred" for r in candidates
            ),
            "candidate_missing_temperature_error": sum(
                not r["pl_eqterr1"] or not r["pl_eqterr2"] for r in candidates
            ),
            "candidate_missing_spectral_type": sum(
                not r["st_spectype"] for r in candidates
            ),
        }
