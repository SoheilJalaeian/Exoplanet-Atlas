# Model card · Thermal overlap approximation

**Decision — retain exact scoring.** XGBoost was slower than the direct calculation and less accurate than the temperature-only tree. The model was evaluated solely as an approximation of deterministic growth overlap. No model predictions feed the dashboard.

## Evaluation design

Run `catalog-1.0.0-54bf2ac28471` uses the 1.6 Earth-radius literature cohort. Each of 1,066 planets contributes four scenarios and four fractional targets. The reference uses exact counts before rounding. Targets have separate denominators and no sum constraint. All four were available. The fitting code masks missing targets per class.

Seed 1741 reserves 175 hosts (209 planets, 836 rows) for one final evaluation. Five grouped folds cover the other 699 hosts (3,428 rows). Training folds alone supply class means, a univariate decision tree per class and one XGBoost regressor per class. An inner 20% host split chooses depth 2 or 4 and up to 120 rounds with ten-round early stopping. Final fits reuse the selected settings on the full training partition. The tree baseline uses scenario temperature. XGBoost adds offset, equilibrium temperature, insolation, gravity, stellar temperature, missingness indicators and training-only one-hot stellar groups. No identifiers or rankings enter the fit. Outputs are clipped to [0, 1].

Two development-only challenges hold out all hosts containing an M-type star, then test the two warming scenarios on separate hosts after fitting on zero and negative offsets. Host assignments, prediction rows and largest errors are stored under the local run's `benchmark/` folder. [Implementation](../src/mapper/benchmark.py) · [Complete metrics](metrics.csv) · [Runtime and fit settings](benchmark.json)

## Mean absolute error in percentage points

| Evaluation | Class mean | Temperature tree | XGBoost |
|---|---:|---:|---:|
| Five folds, pooled | 1.503 | 0.022 | 0.312 |
| M stars, 76 hosts | 3.945 | 0.265 | 3.642 |
| Warming, 140 hosts | 1.477 | 0.060 | 0.462 |
| Locked, 175 hosts | 1.250 | 0.030 | 0.210 |

| Locked class | Positive rows / 836 | XGBoost mean error | Maximum error |
|---|---:|---:|---:|
| Psychrophiles | 3 | 0.260 | 60.95 |
| Mesophiles | 3 | 0.149 | 62.42 |
| Thermophiles | 6 | 0.241 | 33.05 |
| Hyperthermophiles | 14 | 0.192 | 28.82 |

Zero scores dominate. The small average hides large boundary errors. At 28.85 °C for Kepler-1512 b under −20 K, the direct mesophile score is 66.67% while XGBoost gives about 4.25%. At that temperature the psychrophile reference has just crossed its highest upper bound of 28 °C. XGBoost still gives about 60.95%. Ties and small samples preclude supported rank metrics.

Windows, Python 3.14.0, Intel family 6 model 186, 20 logical CPUs, 31.68 GiB RAM, one model thread. The final training and selection pass took 0.537 s. Median times for 11 calls on 836 rows with prepared arrays were 0.122 ms direct, 0.230 ms tree and 2.100 ms XGBoost. These measure score computation only. The [predefined rule](../ROADMAP.md#5-train-and-evaluate-the-models) requires beating the learned baselines, macro error ≤5 points, no supported class above 10 and at least double the speed of direct scoring. Accuracy alone cannot qualify the model.

**Survival track** remains unavailable. The [inventory](RESEARCH.md) supplies no common time-defined strain outcome with external evaluation data. Overlap fractions cannot be calibrated as survival probabilities.
