"""Test the evidence and cohort decisions against the frozen sources."""

from decimal import Decimal
from pathlib import Path

import pytest

from mapper import reference
from mapper.audit import audit_links, linkage_summary
from mapper.cohort import CUTOFFS, audit_planets, cohort_summary, gravity
from mapper.reference import RAW, ROOT, class_check, reviewed_growth, rows, verify_links


def test_jpl_gravity():
    # https://ssd.jpl.nasa.gov/planets/phys_par.html (equatorial radii)
    planets = rows(Path(__file__).parent / "fixtures/jpl_gravity.csv")
    assert [r["planet"] for r in planets] == ["Earth", "Mars", "Venus"]
    earth = planets[0]
    for row in planets:
        mass = Decimal(row["mass_1e24_kg"]) / Decimal(earth["mass_1e24_kg"])
        radius = Decimal(row["equatorial_radius_km"]) / Decimal(
            earth["equatorial_radius_km"]
        )
        expected = Decimal(row["equatorial_gravity_m_s2"])
        assert abs(gravity(mass, radius) - expected) < Decimal("0.02")


def test_class_conflicts_quarantined():
    records = reviewed_growth()
    conflicts = {
        r["strain_id"]: r["decision"] for r in records if class_check(r) == "conflict"
    }
    assert conflicts == {
        "Halorhabdus utahensis DSM 12940": "class_conflict",
        "Methanococcoides burtonii DSM 6242": "theoretical_minimum",
    }
    assert sum(r["decision"] == "include" for r in records) == 7
    assert (
        class_check({"optimum_c": "45", "group": "Mesophiles"}) == "ambiguous_boundary"
    )


def test_reject_missing_or_ambiguous_links():
    record = reviewed_growth()[0]
    row = {
        "Assembly": record["assembly"],
        "NCBI_Species": record["strain_id"],
        "Temperature": record["group"],
    }
    with pytest.raises(ValueError, match="duplicate assembly"):
        verify_links([row, row], [record])
    for key in row:
        with pytest.raises(ValueError, match="identity and group"):
            verify_links([{**row, key: "unmatched"}], [record])


def test_conflicting_review_cannot_be_included(monkeypatch):
    records = reviewed_growth()
    conflict = next(r for r in records if r["decision"] == "class_conflict")
    conflict["decision"] = "include"
    monkeypatch.setattr(reference, "rows", lambda path: records)
    with pytest.raises(ValueError, match="decision and bounds"):
        reviewed_growth()


@pytest.mark.skipif(
    not (RAW / "safari.tsv").exists(), reason="Local metadata unavailable"
)
def test_linkage_reconciles():
    links = list(audit_links(rows(RAW / "safari.tsv", "\t"), reviewed_growth()))
    assert len(links) == 693
    assert len({r["ncbi_name"] for r in links}) == 645
    assert sum(bool(r["group"] and r["ph_group"]) for r in links) == 91
    assert sum(r["decision"] == "no_temperature_label" for r in links) == 95
    assert sum(r["decision"] == "unreviewed" for r in links) == 587
    summary = list(linkage_summary(links))
    for r in summary:
        assert r["unlinked"] + r["excluded"] + r["eligible"] == r["assemblies"]
    assert rows(ROOT / "reports/linkage.csv") == [
        {k: str(v) for k, v in r.items()} for r in summary
    ]


@pytest.fixture(scope="module")
def ledger():
    if not (RAW / "nasa.csv").exists():
        pytest.skip("Local catalog unavailable")
    return list(audit_planets(rows(RAW / "nasa.csv")))


def test_cohort_reconciles(ledger):
    assert len(ledger) == 6488
    summary = list(cohort_summary(ledger))
    previous = set()
    for cutoff, row in zip(CUTOFFS, summary, strict=True):
        field = f"decision_{cutoff}"
        members = {r["pl_name"] for r in ledger if r[field] == "candidate"}
        assert previous < members
        assert len(members) == row["candidate"]
        assert sum(row[key] for key in {r[field] for r in ledger}) == len(ledger)
        previous = members
    assert [r["candidate"] for r in summary] == [743, 1066, 1352]
    assert rows(ROOT / "reports/cohort.csv") == [
        {k: str(v) for k, v in r.items()} for r in summary
    ]


def test_planet_decisions(ledger):
    by_name = {r["pl_name"]: r for r in ledger}
    assert by_name["AU Mic e"]["decision_1.6"] == "controversial_or_unknown"
    assert by_name["AU Mic d"]["decision_1.6"] == "inferred"
    assert by_name["HD 158259 b"]["decision_1.6"] == "uncertain"
    assert by_name["HD 219134 d"]["decision_1.6"] == "radius_limit_or_unknown"
    assert (
        by_name["EPIC 201427007 b"]["decision_1.6"] == "missing_or_invalid_temperature"
    )
    boundary = by_name["Kepler-1050 b"]
    assert Decimal(boundary["pl_rade"]) == Decimal("1.6")
    assert boundary["decision_1.6"] == "candidate" and boundary["crosses_1.6"]
    assert by_name["Kepler-54 c"]["crosses_1.6"] is None
    assert by_name["Kepler-126 b"]["mass_status"] == "minimum"
    assert by_name["Kepler-415 b"]["gravity_status"] == "large_relative_error"
    for row in ledger:
        if row["mass_status"] != "literature" or row["radius_status"] != "literature":
            assert row["gravity_m_s2"] is None
        if row["hostname"] == "TRAPPIST-1":
            assert row["decision_1.6"] == "candidate" and row["gravity_m_s2"] > 0
    with pytest.raises(ValueError, match="duplicate planet"):
        list(audit_planets([boundary, boundary]))
