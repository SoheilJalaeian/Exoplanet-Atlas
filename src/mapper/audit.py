"""Rebuild the local catalog and evidence ledgers from verified snapshots."""

import csv
import hashlib
import json
from collections import Counter

from .cohort import audit_planets, cohort_summary
from .reference import (
    RAW,
    REFERENCE,
    ROOT,
    class_check,
    reviewed_growth,
    rows,
    verify_links,
    verify_raw,
)


def audit_links(metadata, records):
    verify_links(metadata, records)
    reviews = {r["assembly"]: r for r in records}
    names = Counter(r["NCBI_Species"] for r in metadata)
    for row in metadata:
        review = reviews.get(row["Assembly"])
        decision = "unreviewed" if row["Temperature"] else "no_temperature_label"
        yield {
            "assembly": row["Assembly"],
            "group": row["Temperature"],
            "ph_group": row["pH"],
            "species_label": row["Species"],
            "ncbi_name": row["NCBI_Species"],
            "name_occurrences": names[row["NCBI_Species"]],
            "metadata_reference": row["RefLink"],
            "decision": review["decision"] if review else decision,
            "class_check": class_check(review) if review else "",
            "study": review["source"] if review else "",
        }


def linkage_summary(ledger):
    for group in sorted({r["group"] for r in ledger}):
        members = [r for r in ledger if r["group"] == group]
        reviewed = [r for r in members if r["study"]]
        eligible = [r for r in reviewed if r["decision"] == "include"]
        yield {
            "group": group or "no_temperature_label",
            "assemblies": len(members),
            "with_ph_label": sum(bool(r["ph_group"]) for r in members),
            "distinct_ncbi_names": len({r["ncbi_name"] for r in members}),
            "rows_with_repeated_name": sum(r["name_occurrences"] > 1 for r in members),
            "unlinked": len(members) - len(reviewed),
            "reviewed": len(reviewed),
            "excluded": len(reviewed) - len(eligible),
            "class_conflicts": sum(r["class_check"] == "conflict" for r in reviewed),
            "eligible": len(eligible),
            "eligible_species_labels": len({r["species_label"] for r in eligible}),
            "eligible_study_urls": len({r["study"] for r in eligible}),
        }


def write_table(path, table):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)


def main():
    verify_raw()
    planets = list(audit_planets(rows(RAW / "nasa.csv")))
    links = list(audit_links(rows(RAW / "safari.tsv", "\t"), reviewed_growth()))
    tables = {
        "planets.csv": planets,
        "links.csv": links,
        "cohort.csv": list(cohort_summary(planets)),
        "linkage.csv": list(linkage_summary(links)),
    }
    directory = ROOT / "outputs" / "audit-v1"
    directory.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        write_table(directory / name, table)
        print(f"{name}  {len(table)} rows")
    inputs = [
        REFERENCE / "sources.json",
        REFERENCE / "growth.csv",
        *[
            ROOT / "src/mapper" / file
            for file in ("audit.py", "cohort.py", "reference.py")
        ],
    ]
    hashes = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in [*inputs, *(directory / name for name in tables)]
    }
    (directory / "sha256.json").write_text(
        json.dumps(hashes, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Audit saved in {directory}")


if __name__ == "__main__":
    main()
