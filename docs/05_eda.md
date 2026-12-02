# 05 - EDA on the training period

## What we did (plain language)
We made 7 plots of the **training period only** (2006-12-17 -> 2009-12-31, 1,111 days, 8 of them blank)
to understand the series before building features. We never looked at 2010.

## Why
If we explore the test year, our choices adapt to it, and the test score stops being an honest
"unseen future" score. Example: spotting a low August 2010 and adding an "August" feature is leakage
through the analyst.

**Ways plots mislead (and what we did):**
- Truncated y-axis: we start at 0, so small changes don't look huge.
- Correlation read as causation: "weekends are higher" doesn't say why.
- Seasonality mistaken for a trend: winter highs repeat every year; that's a cycle, not a trend.

## How
`notebooks/05_eda.ipynb` uses `plots.save()` / `plots.set_style()`. Figures are saved to `figures/05_*.png` at dpi 150.

## Results (real output) and what they mean
| Figure | Numbers | What it means |
|---|---|---|
| `05_1_daily_energy_over_time.png` | Mean kWh/day: 2007 26.82, 2008 25.74, 2009 25.90 (2006 = only 15 December days: 45.12). Winter (Dec-Feb) 34.05 vs summer (Jun-Aug) 17.11, ratio **1.99** | Strong yearly cycle, no trend across 2007-2009. A ~2-week dip to about 4-5 kWh/day in August 2008 (looks like a holiday away) |
| `05_2_daily_energy_histogram.png` | Mean 26.41, median 26.07, std 10.48, min 4.17 (2008-08-25), max 79.56 (2006-12-23), skew 0.59 | One peak around 26 kWh with a moderate right tail of high days |
| `05_3_energy_by_dow_month.png` | Median by day: Mon 23.84, Tue 26.77, Wed 26.40, Thu 23.24, Fri 25.09, **Sat 29.09, Sun 29.86**. By month: Dec 34.30, Jan 33.04, **Aug 14.23** | Weekends higher; winter about 2x summer. Day-of-week and month are useful |
| `05_4_today_vs_tomorrow.png` | 1,098 pairs, Pearson r = **0.605**; "tomorrow = today" MAE in training = 6.90 kWh | Today predicts tomorrow fairly well, so persistence is a serious baseline. Part of r is just the seasons |
| `05_5_autocorrelation.png` | ACF lag 1 0.605, lag 2 0.465, lag 6 0.493, **lag 7 0.552**, lag 8 0.413, lag 14 0.490, lag 21 0.468, lag 28 0.408, lag 30 0.260 | Local peaks at 7, 14, 21, 28 = weekly rhythm. That supports lags 1, 2, 7, 14 and 7/28-day rolling means |
| `05_6_submeter_shares.png` | Kitchen 6.3%, laundry 7.4%, **water heater + AC 34.0%**, **other (unmetered) 52.3%** | Most energy isn't sub-metered. The winter rise is mostly in "other" (likely heating/lighting, but the data can't say) |
| `05_7_coverage_over_time.png` | 1,111 days: 1,053 complete, 58 with some missing, **8 blanked** | Missing data sits in a few outages |

## Interview line
"EDA on the training years showed a strong yearly cycle (winter about twice summer), higher
weekends, a weekly autocorrelation pattern and lag-1 correlation of 0.6. That drove my choice of
lags, rolling means and calendar features."

## Check yourself
1. Why must EDA use the training period only?
2. The autocorrelation stays around 0.4 even at lag 28. Is that day-to-day memory or something else?
3. Why is "weekend days use more energy" not a causal claim?
