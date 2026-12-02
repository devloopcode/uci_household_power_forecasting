# 06 - Features and preprocessing pipeline

## What we did (plain language)
For each day d (the end of "today"), we built 17 features from today and earlier, plus calendar
facts about tomorrow. We then built a sklearn pipeline that:
1. flags missing values
2. fills them with the training median
3. scales numbers and one-hot encodes the day and month (only for the linear model)

## Why
- **Past only.** Any feature that touches tomorrow makes the model look perfect and fail in real use.
  Tiny example: energy Mon 20, Tue 25, Wed 18. On Tuesday's row (target = Wednesday 18), `lag_1` = 25
  and `lag_2` = 20. A rolling mean that included Wednesday would contain the answer.
- **Lags can be computed before the split.** They only look back and learn nothing. We checked: lag
  and rolling features computed on train-period data alone are identical to those computed on the full table.
- **Imputers and scalers must be fitted on train only.** They learn numbers. Example: the median of
  `lag_1` is 26.091 on train but 26.008 on train + test. That small difference is information from 2010.
- **Missing flags come before imputing.** Once a gap is filled, you can't tell it was missing.
- **Columns come from `X`, not the full table**, so `target_kWh` can never become a feature.
  An assert checks that every column of `X` is in a group, so `remainder='drop'` can't drop one silently.

**Lag naming:** lags are counted from the **target day**.

| Feature | Meaning |
|---|---|
| `lag_1` | today's energy |
| `lag_2` | yesterday's energy |
| `lag_7` | same weekday as tomorrow, one week earlier |
| `lag_14` | same weekday as tomorrow, two weeks earlier |
| `roll_mean_7` / `roll_std_7` | days d-6..d, i.e. the window ends today = "shifted by 1" relative to the target |
| `roll_mean_28` / `roll_std_28` | the same over 28 days |

Other features:
- `sub1/2/3_lag_1`, `other_lag_1`, `coverage_today`: today's sub-meters and coverage
- `target_dow`, `target_month`, `target_is_weekend`, `target_is_holiday`: tomorrow's calendar, known in advance (French holidays from the `holidays` package)

## How
| File / function | What it does |
|---|---|
| `features.py` `add_features()` | all features; asserts a complete daily calendar; rolling windows allow a few missing days (`min_periods` 5 of 7, 20 of 28) |
| `features.py` `make_xy()` / `FEATURE_COLS` | X = the 17 features only, y = target |
| `pipeline.py` `build_pipeline()` | `SimpleImputer(median, add_indicator=True)` -> `StandardScaler` (optional) + `OneHotEncoder` for day/month (optional) |
| `tests/test_features.py` | 5 tests: changing the future doesn't change today's features; lag definitions; no feature equals the target; calendar = target day; target not in the feature list |
| `make_dataset.py` | rebuilds every data file from raw in one command |

## Results (real output)
- 1,440 rows, **17 features**. 42 target days flagged as French holidays. Saved `data/processed/features.parquet` (1440, 27).
- Missing per feature (whole table): `lag_1` 22, `lag_2` 23, `lag_7` 28, `lag_14` 35, `roll_mean_7`/`roll_std_7` 32, `roll_mean_28`/`roll_std_28` 19, sub-meter lags 22.
- Lag features identical when computed on train-period data only: **True**.
- Ridge pipeline: 15 numeric + 2 one-hot inputs -> **46** columns (12 missing flags). Tree pipeline: 17 inputs -> **29** columns (12 missing flags).
- `pytest tests/`: **10 passed**.

## What the results mean
The features are leak-free by construction and by test. The pipeline handles the 22 blanked days
without dropping rows, and the model is told when a value was missing.

## Interview line
"All features use information up to the end of the forecast day. Calendar features describe
tomorrow, which is known in advance. Imputation with missing indicators and scaling live in a
Pipeline fitted on train only, and a unit test proves future changes don't affect today's features."

## Check yourself
1. Why is it fine to compute `lag_7` before splitting, but not to fit the imputer before splitting?
2. On row d, which day's energy is `lag_7`, and why that day?
3. What would happen if the column list were built from the full table instead of `X`?
