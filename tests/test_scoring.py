"""Reference checks use published records only. See docs/SOURCE_REGISTER.md."""

from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

import pytest

from mapper.__main__ import calculate
from mapper.figure import render
from mapper.reference import RAW, REFERENCE, ROOT, rows, verify_raw
from mapper.scoring import score


def test_ducrot_table_4():
    # https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8
    table = rows(Path(__file__).parent / "fixtures/ducrot_table4.csv")
    planets = rows(REFERENCE / "planets.csv")
    for reference, planet in zip(table, planets, strict=True):
        assert reference["planet"] == planet["pl_name"]
        assert Decimal(reference["equilibrium_k"]) == Decimal(planet["pl_eqt"])
        assert Decimal(reference["uncertainty_k"]) == Decimal(planet["pl_eqterr1"])
        assert Decimal(reference["uncertainty_k"]) == -Decimal(planet["pl_eqterr2"])


def test_published_growth_intervals():
    # Each entry in growth.csv has the specific article and passage.
    records = rows(REFERENCE / "growth.csv")
    assert len({r["assembly"] for r in records}) == len(records)
    assert all(r["source"].startswith("https://") and r["locator"] for r in records)
    assert {r["strain_id"]: (r["min_c"], r["max_c"]) for r in records} == {
        "Psychrobacter arcticus 273-4": ("-10", "28"),
        "Psychromonas ingrahamii 37": ("-12", "10"),
        "Methanococcoides burtonii DSM 6242": ("", "29.5"),
        "Thermococcus kodakarensis KOD1": ("60", "100"),
        "Thermococcus gammatolerans EJ3": ("55", "95"),
        "Pyrolobus fumarii 1A": ("90", "113"),
        "Halorhabdus utahensis DSM 12940": ("17", "55"),
        "Nitrososphaera viennensis EN76": ("28", "47"),
        "Halapricum salinum strain CBA1105": ("30", "45"),
        "Marinobacter santoriniensis NKSG1": ("", ""),
        "Rubrobacter indicoceani SCSIO 08198": ("", ""),
    }


def test_system_comparison():
    results = list(calculate())
    assert len(results) == 21
    mesophiles = [r for r in results if r["group"] == "Mesophiles"]
    assert len(mesophiles) == 7
    assert {(r["reviewed"], r["eligible"], r["matches"]) for r in mesophiles} == {
        (5, 2, 0)
    }
    hits = {(r["planet"], r["group"]): r for r in results if r["matches"]}
    assert len(hits) == 2
    c = hits["TRAPPIST-1 c", "Hyperthermophiles"]
    assert c["equilibrium_c"] == Decimal("66.55")
    assert (c["matches"], c["eligible"], c["reviewed"]) == (2, 3, 3)
    assert c["sample_overlap_pct"] == round(100 * 2 / 3, 2)
    assert "KOD1" in c["matching_strains"] and "EJ3" in c["matching_strains"]
    d = hits["TRAPPIST-1 d", "Psychrophiles"]
    assert d["equilibrium_c"] == Decimal("13.05")
    assert (d["matches"], d["eligible"], d["reviewed"]) == (1, 2, 3)
    assert d["matching_strains"] == "Psychrobacter arcticus 273-4"
    assert all(r["status"] == "exploratory" for r in results)
    assert all(r["sample_overlap_pct"] == 0 for r in results if not r["matches"])


def test_report_reproducible():
    published = rows(ROOT / "reports/trappist1.csv")
    assert published == [{k: str(v) for k, v in r.items()} for r in calculate()]


def test_figure_reproducible():
    svg = render()
    assert svg == (ROOT / "reports/trappist1.svg").read_text(encoding="utf-8")
    root = ElementTree.fromstring(svg)
    links = {link.get("href") for link in root.findall("{*}a")}
    assert {r["source"] for r in rows(REFERENCE / "growth.csv")} <= links
    labels = [t.text for t in root.findall("{*}text")]
    assert labels.count("Inside") == sum(r["matches"] for r in calculate())
    assert sum(v in {"Inside", "Below", "Above"} for v in labels) == 49


@pytest.fixture
def record():
    row = next(
        r
        for r in rows(REFERENCE / "growth.csv")
        if r["strain_id"] == "Psychromonas ingrahamii 37"
    )
    return {
        "strain_id": row["strain_id"],
        "bounds": {"temperature_c": (float(row["min_c"]), float(row["max_c"]))},
    }


def test_inclusive_reported_endpoints(record):
    for value in record["bounds"]["temperature_c"]:
        result = score(["temperature_c"], [record], [{"temperature_c": value}])
        assert result.matches == result.pairs == 1


def test_duplicate_record_rejected(record):
    with pytest.raises(ValueError, match="duplicate strain"):
        score(["temperature_c"], [record, record], [])


def test_inverted_interval_rejected(record):
    record["bounds"]["temperature_c"] = record["bounds"]["temperature_c"][::-1]
    with pytest.raises(ValueError, match="Invalid"):
        score(["temperature_c"], [record], [])


def test_unknown_without_environment(record):
    result = score(["temperature_c"], [record], [])
    assert result.overlap_pct is None
    assert result.reason == "no valid draws"


def test_unknown_without_evidence():
    result = score(["temperature_c"], [], [])
    assert result.overlap_pct is None and result.coverage_pct is None


@pytest.mark.skipif(
    not (RAW / "nasa.csv").exists(), reason="Local snapshots unavailable"
)
def test_local_snapshots():
    verify_raw()
