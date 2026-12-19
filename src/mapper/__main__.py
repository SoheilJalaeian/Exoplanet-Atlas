"""Calculate the thermal reference for reviewed, published records."""

import argparse
import csv
from decimal import Decimal

from .reference import REFERENCE, reviewed_growth, rows, settings, verify_raw
from .scoring import score


def calculate():
    scenario = settings()["scenario"]
    if (scenario["id"], scenario["axis"], scenario["endpoint"], scenario["source"]) != (
        "A",
        "temperature_c",
        "growth",
        "pscomppars.pl_eqt",
    ):
        raise ValueError(
            "Only the catalog temperature and growth endpoint are supported"
        )
    groups = {}
    for row in reviewed_growth():
        name = row["strain_id"]
        bounds = {}
        if row["decision"] == "include":
            bounds["temperature_c"] = (float(row["min_c"]), float(row["max_c"]))
        groups.setdefault(row["group"], []).append(
            {"strain_id": name, "bounds": bounds}
        )

    for planet in rows(REFERENCE / "planets.csv"):
        kelvin = Decimal(planet["pl_eqt"])
        if not kelvin.is_finite() or kelvin <= 0:
            raise ValueError(f"Unusable temperature for {planet['pl_name']}")
        celsius = kelvin - Decimal("273.15")
        draw = {"temperature_c": float(celsius)}
        for group, records in groups.items():
            result = score(["temperature_c"], records, [draw])
            matching = [
                r["strain_id"]
                for r in records
                if score(["temperature_c"], [r], [draw]).matches
            ]
            yield {
                "planet": planet["pl_name"],
                "equilibrium_k": kelvin,
                "equilibrium_c": celsius,
                "err_minus_k": planet["pl_eqterr2"],
                "err_plus_k": planet["pl_eqterr1"],
                "group": group,
                "reviewed": result.total,
                "eligible": result.eligible,
                "matches": result.matches,
                "sample_overlap_pct": None
                if result.reason
                else round(result.overlap_pct, 2),
                "matching_strains": " | ".join(matching),
                "status": result.reason or "exploratory",
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify-raw",
        action="store_true",
        help="Audit local NASA and Zenodo downloads",
    )
    parser.add_argument("--csv", help="Write the comparison as CSV")
    args = parser.parse_args()
    if args.verify_raw:
        verify_raw()
        print("Source hashes, planet values and strain identities verified.")
    results = list(calculate())
    print("Exploratory growth-range comparisons using equilibrium temperatures")
    for r in results:
        print(
            f"{r['planet']} | {r['equilibrium_c']:>7} C | {r['group']:<17} | "
            f"{r['matches']}/{r['eligible']} inside | {r['matching_strains'] or r['status']}"
        )
    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)


if __name__ == "__main__":
    main()
