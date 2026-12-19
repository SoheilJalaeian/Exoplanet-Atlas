"""Cross-check reviewed records, exported scores, filters and host partitions."""

import io
import json

import pandas as pd
import pytest

from app.server import Atlas
from mapper.benchmark import dataset, metrics, splits
from mapper.build import build, check
from mapper.reference import RAW, ROOT, rows
from mapper.scoring import score
from mapper.survey import GROUPS, candidates, compare, configuration, envelope, evidence


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    return build(output=tmp_path_factory.mktemp("release"))


def test_published_release(bundle):
    info = check(bundle)
    assert info["counts"]["scores"] == 112
    assert rows(bundle / "scores.csv") == rows(ROOT / "reports/reference-v1.csv")
    assert rows(bundle / "coverage.csv") == rows(ROOT / "reports/coverage.csv")
    data = pd.read_parquet(bundle / "scores.parquet")
    assert data.groupby("group").eligible.first().to_dict() == dict(
        zip(GROUPS, [3, 3, 2, 3], strict=True)
    )
    assert set(data.status) == {"exploratory"}
    assert all(data.matches <= data.pairs)
    assert all(data.low_pct <= data.sample_overlap_pct)
    assert all(data.high_pct >= data.sample_overlap_pct)
    assert all(data.sample_overlap_pct + data.temperature_outside_pct == 100)
    c = data[
        (data.planet == "TRAPPIST-1 c") & (data.group == "Hyperthermophiles")
    ].set_index("scenario")
    assert c.loc["A", "sample_overlap_pct"] == 66.67
    assert c.loc["B_minus20", "matches"] == 0
    assert c.loc["B_plus40", "matches"] == 1
    assert c.loc["B_plus20", "temperature_c"] == 86.55


def test_internal_extremes_and_missing_errors():
    assert envelope(5, -5, 5, [(1, 5), (5, 8)]) == (0, 100)
    assert envelope(5, -5, 5, [(0, 4), (6, 10)]) == (0, 50)
    for a, b in ((None, 1), (-1, None), (1, 2), (-2, -1), (-500, 0)):
        assert envelope(5, a, b, [(0, 10)]) == (None, None)


def test_invalid_temperature():
    planet = next(candidates())
    planet["equilibrium_k"] = 5
    data = list(compare([planet], evidence()[0], configuration(), "test"))
    for r in data:
        if r["scenario"] == "B_minus20":
            assert r["reason"] == "no valid draws"
            assert r["invalid_draws"] == 1 and r["sample_overlap_pct"] is None
            assert r["pairs"] == 0


def test_multiple_axes():
    strains = [
        {"strain_id": str(i), "bounds": {"t": (0, 1), "x": (0, i)}} for i in range(2)
    ]
    draws = [{"t": 1, "x": 1}, {"t": 0, "x": 0}]
    thermal = score(["t"], strains, draws)
    both = score(["t", "x"], strains, draws)
    assert both.pairs == thermal.pairs == 4
    assert both.matches == 3 < thermal.matches
    assert score(["t", "x"], strains, [{"t": 0}]).reason == "no valid draws"
    assert score(["t", "z"], strains, draws).reason == "no eligible strains"


def test_dashboard_export_parity(bundle):
    app = Atlas(bundle)
    q = {"case": "B_plus20", "compare": "A", "search": "trappist-1 d"}
    view = json.loads(app.response("/view", q)[1])
    assert view["total"] == 1 and view["rows"] == 8
    parquet = pd.read_parquet(io.BytesIO(app.response("/scores.parquet", q)[1]))
    csv = pd.read_csv(
        io.BytesIO(app.response("/scores.csv", q)[1]), keep_default_na=False
    )
    pd.testing.assert_frame_equal(csv, parquet)
    assert parquet.to_dict("records") == view["scores"]
    assert not app.select({"quality": "supported"})[0].size
    assert len(app.select({"hits": "1"})[0]) == 2
    with pytest.raises(ValueError):
        app.select({"case": "unknown"})


def test_detect_changed_output(tmp_path):
    path = build(output=tmp_path)
    (path / "records.csv").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed output"):
        check(path)


@pytest.mark.skipif(
    not (RAW / "nasa.csv").exists(), reason="Local snapshots unavailable"
)
def test_catalog(tmp_path):
    path = build(full=True, output=tmp_path)
    atlas = Atlas(path)
    assert rows(path / "linkage.csv") == rows(ROOT / "reports/linkage-v1.csv")
    assert [len(atlas.select({"radius": r})[0]) for r in ("1.4", "1.6", "1.8")] == [
        743,
        1066,
        1352,
    ]
    assert len(atlas.select({"cohort": "inferred"})[0]) == 51
    assert len(atlas.select({"hits": "1"})[0]) == 39
    assert len(atlas.select({"star": "M"})[0]) == 129
    assert len(atlas.select({"source": "catalog"})[0]) == 794
    assert json.loads(atlas.response("/view", {"page": "9999"})[1])["page"] == 106
    data = dataset(path)
    assert len(data) == 1066 * 4
    dev = set()
    locked = set()
    for split, a, b in splits(data, configuration()["seed"]):
        assert set(data.host.iloc[a]).isdisjoint(data.host.iloc[b])
        if split == "locked":
            locked = set(b)
            assert set(a) == dev
        elif split.startswith("fold"):
            assert dev.isdisjoint(b)
            dev.update(b)
        elif split == "M_stars":
            assert "M" not in set(data.stellar_group.iloc[a])
        else:
            assert max(data.offset_k.iloc[a]) == 0 and min(data.offset_k.iloc[b]) > 0
    assert len(dev) + len(locked) == len(data)
    assert len(locked) == 836


def test_saved_metrics():
    info = json.loads((ROOT / "reports/benchmark.json").read_text())
    path = ROOT / "outputs" / info["run_id"] / "benchmark"
    if not path.exists():
        pytest.skip("Local benchmark output unavailable")
    pred = pd.read_csv(path / "predictions.csv")
    pd.testing.assert_frame_equal(
        metrics(pred), pd.read_csv(ROOT / "reports/metrics.csv"), atol=1e-5
    )
    hosts = pd.read_csv(path / "hosts.csv")
    assert not hosts.duplicated(["host", "split"]).any()
    assert not pred.duplicated(["split", "planet", "scenario", "group"]).any()
    assert set(pred.host[pred.split == "locked"]).isdisjoint(
        pred.host[pred.split != "locked"]
    )
