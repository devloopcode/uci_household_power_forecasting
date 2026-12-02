# 07 - Baselines first, then models

## What we did (plain language)
We scored three simple baselines and three models with the **same 5 time-ordered folds** of the
training data. Each model got a small hyperparameter search. We picked the model with the lowest
mean CV MAE. The test set was not touched.

## Why
- **Baselines give the numbers meaning.** "MAE 4.9 kWh" means nothing until you know that
  "tomorrow = today" gets 6.17.
- **TimeSeriesSplit**: every validation block comes *after* its training data. Ordinary K-fold
  would validate on days before some training days.
- **Metrics**, on the tiny example (true [20, 30, 40], predicted [22, 30, 34]):
  - **MAE** = mean |error| = **2.67** kWh. Our main metric: same unit as the target, easy to say.
  - **RMSE** = sqrt(mean error²) = **3.65**. Punishes large misses.
  - **R²** = **0.80**. Share of variance explained; 0 = no better than the mean, < 0 = worse.

## How
| File / function | What it does |
|---|---|
| `train.py` `MeanBaseline`, `LagBaseline` | mean; persistence (`lag_1`); seasonal naive (`lag_7`). A missing lag falls back to the training mean (4 / 14 rows) |
| `train.py` `model_specs()` | Ridge (scaled + one-hot), RandomForest (300 trees), HistGradientBoosting, each with a small grid |
| `train.py` `tune()` | `GridSearchCV(cv=TimeSeriesSplit(5), scoring=MAE)` |
| `train.py` `cv_evaluate()` | per-fold MAE/RMSE/R² for any estimator, the same folds for everyone |
| `evaluate.py` `update_metrics()` | writes scores to `reports/metrics.json` (section `cv`); per-fold scores in `reports/cv_folds.csv` |

Folds (training rows only): each validates on about 183 days, from 2007-06-25 -> 2007-12-24 up to 2009-06-30 -> 2009-12-30.

## Results (real output, `reports/metrics.json` -> `cv`)
| Model | CV MAE (kWh) | ± std | CV RMSE | CV R² | Best settings |
|---|---|---|---|---|---|
| **Ridge** | **4.916** | 0.564 | 6.405 | 0.498 | alpha = 100 |
| RandomForest | 4.920 | 0.744 | 6.325 | 0.512 | max_depth 10, min_samples_leaf 20 |
| HistGradientBoosting | 4.960 | 0.875 | 6.372 | 0.506 | learning_rate 0.03, max_depth None, min_samples_leaf 60 |
| Baseline: persistence | 6.168 | 0.876 | 7.992 | 0.192 | |
| Baseline: seasonal naive | 6.461 | 0.734 | 8.567 | 0.098 | |
| Baseline: training mean | 7.642 | 1.369 | 9.699 | -0.109 | |

**Chosen: Ridge (alpha = 100)**, with CV MAE **20.3% lower** than the best baseline (persistence). Figure: `figures/07_cv_mae.png`.

Notes:
- The first grid search put every model at the edge of its grid (Ridge alpha 100 was the largest
  value tried), so we widened the grids. Ridge and RandomForest then landed inside their grids.
  HistGradientBoosting still picked its largest `min_samples_leaf` (60), but it wasn't the chosen model.
- RandomForest with max_depth 10 or None gives the same CV MAE (4.920) when leaves need at least 20
  samples. Which one wins the tie can change between runs.

## What the results mean
All three models beat every baseline by about 1.2 kWh/day. The three models are within 0.05 kWh of
each other, much less than their fold-to-fold spread (0.56-0.88), so they're effectively tied. Ridge
won narrowly and also has the smallest spread across folds. A 20% gain over persistence is believable,
not suspiciously large.

## Interview line
"Against a persistence baseline at 6.17 kWh, a tuned Ridge reached 4.92 kWh CV MAE, 20% better, with
time-series cross-validation on the training years only. Tree models tied with it, so I kept the
simpler, more stable model."

## Check yourself
1. Why must every model and baseline be scored on the same folds?
2. If a model's CV MAE were 1.0 kWh, what would you suspect first?
3. Why choose Ridge when RandomForest has a slightly better CV R²?
