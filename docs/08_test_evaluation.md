# 08 - Final evaluation on the test set (once)

## What we did (plain language)
We refit Ridge (alpha = 100) on all 1,102 training rows, predicted the 315 test days of 2010
**once**, and scored it next to the three baselines. Then we studied the errors.

## Why
The test year is our only honest estimate of future performance. If we tweaked after looking, we'd
be tuning on it. Example: trying 10 models on test and reporting the best picks the luckiest one.

## How
| File / function | What it does |
|---|---|
| `train.py` `build_chosen()` | rebuilds the CV-chosen pipeline with its settings |
| `evaluate.py` `regression_metrics()`, `update_metrics()` | scores -> `reports/metrics.json` section `test` |
| `notebooks/08_test_evaluation.ipynb` | refit, single test evaluation, saves `models/model.joblib`, 3 figures, worst days |

## Results (real output, `reports/metrics.json` -> `test`)
Test period: target days 2010-01-01 -> 2010-11-25, 315 days.

| Model | Train MAE | CV MAE | **Test MAE** | Test RMSE | Test R² |
|---|---|---|---|---|---|
| **Ridge** | 5.141 | 4.916 | **4.347** | 5.868 | 0.474 |
| Baseline: persistence | 6.890 | 6.168 | 5.125 | 7.061 | 0.238 |
| Baseline: seasonal naive | 7.152 | 6.461 | 5.951 | 7.940 | 0.037 |
| Baseline: training mean | 7.958 | 7.642 | 6.377 | 8.147 | -0.014 |

- Test MAE **15.2% lower** than persistence.
- Residuals:
  - bias (mean residual) 0.03 kWh; median -0.14; std 5.88
  - error > 10 kWh on **22 of 315** days
  - largest under-prediction 23.42 kWh, largest over-prediction -20.35 kWh
- Predicted vs actual slope **0.51**; std of actual 8.10 vs predicted 5.93 kWh.
- MAE by month: Jan 5.54, Feb 6.16, Mar 4.87, Apr 3.18, May 3.43, Jun 3.33, Jul 3.70, Aug 3.96, Sep 3.56, Oct 5.74, Nov 4.40.
- Worst days:
  - 2010-10-18 (Mon): actual 45.23, predicted 21.81
  - 2010-03-08 (Mon): actual 42.62, predicted 20.36
  - 2010-02-28 (Sun): actual 11.86, predicted 32.21
  - 2010-11-21 (Sun): actual 15.02, predicted 34.15
  - None of the 10 worst days is a holiday. One (2010-01-15) follows a low-coverage day (coverage 0.207, so `lag_1` was imputed).
- Figures: `08_1_pred_vs_actual_time.png`, `08_2_pred_vs_actual_scatter.png`, `08_3_residuals.png`.

## What the results mean
- **No overfitting.** Train (5.14), CV (4.92) and test (4.35) MAE are close.
- **Why test is lower than CV (we checked, since that can signal a bug):** the baselines also improve
  from CV to test (persistence 6.17 -> 5.13). So 2010 is a calmer year, not a leak. The model/persistence
  ratio is similar (0.80 in CV, 0.85 on test). Train MAE is above CV because the training fit includes
  the very variable winter of 2006-07, which no validation fold covers.
- **The model is cautious.** The slope of 0.51 means it pulls predictions toward the average. It misses
  sudden spikes and drops (big days on Mondays, quiet Sundays) that the history can't announce.
- **Errors are largest in winter and October** (5-6 kWh) and smallest in spring and summer (3-4 kWh).
- **A systematic miss:** in early August 2010 consumption fell to about 9 kWh/day for two weeks (looks
  like a holiday away), and the model over-predicted until the lags caught up.

## Interview line
"On the held-out year 2010 the model reached 4.35 kWh MAE vs 5.13 for persistence, 15% better.
Train, CV and test errors were close. The biggest errors were sudden spikes or absences the history
couldn't announce, which points to missing inputs like weather and occupancy."

## Check yourself
1. Test MAE was lower than CV MAE. What did we check before trusting it?
2. What does a predicted-vs-actual slope of 0.51 tell you?
3. Name two inputs that might fix the worst days, and why they're not in this dataset.
