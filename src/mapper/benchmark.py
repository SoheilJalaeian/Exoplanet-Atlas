"""Host-disjoint approximation audit. The map always uses the direct calculation."""

import json
import time
from statistics import median

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

from .build import check, resources
from .survey import GROUPS

FEATURES = [
    "temperature_c",
    "offset_k",
    "equilibrium_k",
    "insolation_earth",
    "gravity_m_s2",
    "stellar_k",
]


def dataset(path):
    planets = pd.read_parquet(path / "planets.parquet")
    planets = planets[(planets.cohort == "candidate") & (planets.radius_earth <= 1.6)]
    scores = pd.read_parquet(path / "scores.parquet")
    scores["target"] = scores.matches / scores.pairs.replace(0, np.nan)
    wide = scores.pivot(
        index=["planet", "scenario", "temperature_c", "offset_k"],
        columns="group",
        values="target",
    )
    return wide.reset_index().merge(planets, on="planet", validate="many_to_one")


def splits(data, seed):
    dev, test = next(
        GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(
            data, groups=data.host
        )
    )
    for i, (train, val) in enumerate(
        GroupKFold(5).split(dev, groups=data.host.iloc[dev])
    ):
        yield f"fold_{i + 1}", dev[train], dev[val]
    m_hosts = data.loc[data.stellar_group == "M", "host"]
    mask = data.host.iloc[dev].isin(m_hosts).to_numpy()
    yield "M_stars", dev[~mask], dev[mask]
    train, held = next(
        GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed + 1).split(
            dev, groups=data.host.iloc[dev]
        )
    )
    warm = data.offset_k.iloc[dev].to_numpy() > 0
    yield "warm_offsets", dev[train[~warm[train]]], dev[held[warm[held]]]
    yield "locked", dev, test


def features(frame, encoder):
    nums = frame[FEATURES].to_numpy(dtype=float, na_value=np.nan)
    return np.column_stack(
        [nums, np.isnan(nums), encoder.transform(frame[["stellar_group"]])]
    )


def trees(seed, depth, rounds=120, early=False):
    return XGBRegressor(
        n_estimators=rounds,
        max_depth=depth,
        learning_rate=0.12,
        tree_method="hist",
        n_jobs=1,
        random_state=seed,
        early_stopping_rounds=10 if early else None,
    )


def fit(train, seed):
    """Select depth and rounds on a separate inner set of training hosts."""
    learn, val = next(
        GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(
            train, groups=train.host
        )
    )

    def encode(frame):
        return OneHotEncoder(sparse_output=False, handle_unknown="ignore").fit(
            frame[["stellar_group"]]
        )

    inner = features(train, encode(train.iloc[learn]))
    encoder = encode(train)
    full = features(train, encoder)
    models = []
    for group in GROUPS:
        y = train[group].to_numpy()
        a = learn[np.isfinite(y[learn])]
        b = val[np.isfinite(y[val])]
        mask = np.isfinite(y)
        if not len(a) or not len(b):
            raise ValueError(f"Insufficient training targets for {group}")
        choices = []
        for depth in (2, 4):
            model = trees(seed, depth, early=True).fit(
                inner[a], y[a], eval_set=[(inner[b], y[b])], verbose=False
            )
            choices.append(
                (
                    abs(model.predict(inner[b]) - y[b]).mean(),
                    depth,
                    model.best_iteration + 1,
                )
            )
        _, depth, rounds = min(choices)
        model = trees(seed, depth, rounds).fit(full[mask], y[mask])
        baseline = DecisionTreeRegressor(random_state=seed).fit(full[mask, :1], y[mask])
        models.append((y[mask].mean(), baseline, model))
    return encoder, models


def infer(models, x):
    return np.column_stack([m[2].predict(x) for m in models]).clip(0, 1)


def direct(temperatures, bounds):
    t = temperatures[:, None]
    return np.column_stack([((t >= a) & (t <= b)).mean(axis=1) for a, b in bounds])


def latency(fn):
    times = []
    for _ in range(11):
        start = time.perf_counter_ns()
        fn()
        times.append((time.perf_counter_ns() - start) / 1e6)
    return round(median(times), 4)


def metrics(pred):
    summary = []
    for (split, group), rows in pred.groupby(["split", "group"]):
        rows = rows.dropna(subset=["target"])
        for method in ("mean", "temperature_tree", "xgboost"):
            err = abs(rows.target - rows[method]) * 100
            summary.append(
                {
                    "split": split,
                    "group": group,
                    "method": method,
                    "n": len(rows),
                    "hosts": rows.host.nunique(),
                    "positive": int((rows.target > 0).sum()),
                    "distinct_scores": rows.target.nunique(),
                    "mae_pp": err.mean(),
                    "max_error_pp": err.max(),
                }
            )
    return pd.DataFrame(summary)


def evaluate(path, start):
    info = check(path)
    seed = info["configuration"]["seed"]
    data = dataset(path)
    records = pd.read_csv(path / "records.csv")
    bounds = []
    for group in GROUPS:
        part = records[(records.group == group) & (records.decision == "include")]
        bounds.append((part.min_c.to_numpy(), part.max_c.to_numpy()))
    out = path / "benchmark"
    out.mkdir(exist_ok=True)
    report = {"run_id": info["run_id"], "seed": seed, "threads": 1, "splits": {}}
    predictions = []
    assignment = []
    for split, a, b in splits(data, seed):
        train, test = data.iloc[a], data.iloc[b]
        if set(train.host) & set(test.host):
            raise ValueError("Host leakage")
        assignment.extend(
            {"split": split, "host": h, "role": role}
            for role, frame in (("train", train), ("test", test))
            for h in sorted(frame.host.unique())
        )
        tick = time.perf_counter()
        encoder, models = fit(train, seed)
        runtime = time.perf_counter() - tick
        x = features(test, encoder)
        prediction = infer(models, x)
        actual = direct(x[:, 0], bounds)
        np.testing.assert_allclose(actual, test[list(GROUPS)].to_numpy())
        report["splits"][split] = {
            "training_hosts": train.host.nunique(),
            "evaluation_hosts": test.host.nunique(),
            "rows": len(test),
            "fit_seconds": round(runtime, 4),
            "depth_rounds": [[m.max_depth, m.n_estimators] for _, _, m in models],
        }
        if split == "locked":
            report["median_batch_ms"] = {
                "direct": latency(lambda x=x: direct(x[:, 0], bounds)),
                "xgboost": latency(lambda x=x, models=models: infer(models, x)),
                "temperature_tree": latency(
                    lambda x=x, models=models: [m[1].predict(x[:, :1]) for m in models]
                ),
            }
        for i, group in enumerate(GROUPS):
            mu, tree, _ = models[i]
            predictions.append(
                test[["host", "planet", "scenario", "temperature_c"]].assign(
                    group=group,
                    target=test[group],
                    mean=mu,
                    temperature_tree=tree.predict(x[:, :1]),
                    xgboost=prediction[:, i],
                    split="oof" if split.startswith("fold") else split,
                    fold=split,
                )
            )
    pred = pd.concat(predictions, ignore_index=True)
    pred.to_csv(out / "predictions.csv", index=False)
    pd.DataFrame(assignment).to_csv(out / "hosts.csv", index=False)
    stats = metrics(pred)
    stats.to_csv(out / "metrics.csv", index=False)
    worst = pred.assign(error_pp=100 * abs(pred.target - pred.xgboost)).sort_values(
        "error_pp", ascending=False
    )
    worst.groupby(["split", "group"]).head(3).to_csv(
        out / "largest_errors.csv", index=False
    )
    report.update(
        resources=resources(), elapsed_seconds=round(time.perf_counter() - start, 3)
    )
    (out / "benchmark.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(stats.groupby(["split", "method"]).mae_pp.mean())
    print(report["median_batch_ms"])
