# Household energy forecasting: tomorrow's kWh from today's data

Forecast a house's **total electricity use tomorrow (kWh)** using only what is known at the end of
today. The project uses four years of minute-level smart-meter data, with a leak-free time-series
setup and honest baselines.

**Result:** on the held-out year 2010, a regularised linear model (Ridge) predicts next-day energy with
a **mean absolute error of 4.35 kWh/day**. That is **15.2% better than "tomorrow = today"** (5.13 kWh).

## Data
- **UCI Machine Learning Repository: "Individual household electric power consumption"** (id 235),
  one house in Sceaux, France. https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption
- **License: CC BY 4.0** (Creative Commons Attribution 4.0). Source: UCI Machine Learning Repository.
- 2,075,259 one-minute readings, 2006-12-16 17:24 -> 2010-11-26 21:02. Columns: active/reactive power,
  voltage, current, and 3 sub-meters (kitchen, laundry, water heater + AC).
- 25,979 minutes (1.25%) missing. In the raw file they appear as `?` in 6 columns and as empty
  fields in `Sub_metering_3`. 94.9% of them come from 6 multi-day outages.

## Approach
1. **Inspect and clean** (`notebooks/01`-`03`). Explicit datetime parsing and physics sanity checks
   (sub-meters vs total, active vs apparent power). The checks found only small inconsistencies (at
   most 2.4 Wh and 22 W), explained by rounding and per-minute averaging, so no rows were removed. No
   duplicate rows. One 400-minute **frozen-meter** block (all values identical to 0.01 V) was marked as missing.
2. **Daily table and target** (`03b`).
   - Daily kWh = Σ minute kW / 60. The partial first and last days were dropped, and the calendar was made complete with `asfreq('D')`.
   - Coverage rule: days with ≥ 80% of minutes are rescaled to a full day (61 days). The 22 days below 80% are left blank.
   - Target = next day's energy (`shift(-1)`).
3. **Chronological split** (`04`). Train = target days up to 2009-12-31 (1,102 days). Test = 2010
   (315 days). The boundary row whose target falls in 2010 is kept out of train. This is unit-tested.
4. **EDA on train only** (`05`). Winter use is about 2x summer, weekends are higher, the today/tomorrow correlation is r = 0.61, and there is a weekly autocorrelation pattern.
5. **Past-only features** (`06`): 17 features.
   - Lags 1/2/7/14 and 7- and 28-day rolling mean/std (windows end today).
   - Today's sub-meter energy and coverage.
   - Tomorrow's calendar: weekday, month, weekend, French holiday.
   - Imputation with missing indicators and scaling sit in a sklearn `Pipeline` fitted on train only.
   - A unit test checks that changing future values never changes today's features.
6. **Baselines, then models** (`07`). Mean, persistence and seasonal naive vs Ridge, RandomForest and
   HistGradientBoosting, all compared on the same 5-fold `TimeSeriesSplit` of the training years with small grid searches.
7. **One final test evaluation** (`08`), then explanation, saving and a demo (`09`). Optional PyTorch MLP (`10`).

## Results
All numbers are written by code to [`reports/metrics.json`](reports/metrics.json).

| Model | CV MAE (train years, 5 folds) | **Test MAE 2010** | Test RMSE | Test R² |
|---|---|---|---|---|
| **Ridge (alpha = 100), chosen on CV** | 4.92 | **4.35** | 5.87 | 0.47 |
| RandomForest (tuned) | 4.92 | – | – | – |
| HistGradientBoosting (tuned) | 4.96 | – | – | – |
| Baseline: persistence (tomorrow = today) | 6.17 | 5.13 | 7.06 | 0.24 |
| Baseline: seasonal naive (same weekday last week) | 6.46 | 5.95 | 7.94 | 0.04 |
| Baseline: training mean | 7.64 | 6.38 | 8.15 | -0.01 |
| *Extra experiment: PyTorch MLP (Step 10)* | *val 3.69* | *4.48* | *6.16* | *0.42* |

All values are in kWh/day except R². In Step 8 only the chosen model and the three baselines were
scored on test; RandomForest and HistGradientBoosting never were. The MLP is a separate experiment,
scored once on test after Ridge had already been chosen.

- **No overfitting:** Ridge's train / CV / test MAE are 5.14 / 4.92 / 4.35. The test year is easier
  for every method (persistence also drops from 6.17 to 5.13), and the gain over persistence is similar in CV and on test.
- **Main signal:** the 7-day average level. Permutation importance on test: `roll_mean_7` +0.75 kWh,
  then today's unmetered energy (+0.23), today's total (+0.22) and last week's same weekday (+0.17).
- **Where it fails:** sudden spikes and drops the history can't announce (e.g. a 45 kWh Monday
  predicted at 22 kWh, a two-week low in August 2010). Predictions are shrunk toward the average
  (slope 0.51 of predicted on actual).

| | |
|---|---|
| ![Daily energy](figures/05_1_daily_energy_over_time.png) | ![CV MAE](figures/07_cv_mae.png) |
| ![Test: predicted vs actual](figures/08_1_pred_vs_actual_time.png) | ![Permutation importance](figures/09_permutation_importance.png) |

## Limitations
- **One house.** Results say nothing about other households.
- **No weather, occupancy or price data.** These are likely drivers of the largest errors (cold snaps, guests, holidays away).
- **2006-2010 data.** Appliances and habits have changed since.
- **Small sample.** About 1,100 training days and 315 test days. The three models are within 0.05 kWh of each other in CV, well inside their fold-to-fold variation (std 0.56-0.88), so the ranking between them is not reliable.
- **Assumption in the coverage rule.** Rescaled days assume the missing minutes look like the
  measured ones; 22 low-coverage days can't be targets.
- **No prediction intervals.** The forecast is a single number with no uncertainty range.
- French public holidays add nothing here: there are only 42 holiday days in four years.

## How to run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
python -m ipykernel install --user --name energy-forecast --display-name "energy-forecast (.venv)"

python -m energy.make_dataset          # download if needed + build data/interim and data/processed
pytest                                  # 10 tests: split and feature leakage checks
jupyter lab                             # notebooks/01 ... 10, in order (08 saves models/model.joblib)
./run_app.sh                            # demo (= .venv/bin/streamlit run app/streamlit_app.py)
```

> **Use the project's Python.** If Anaconda is installed, a plain `streamlit` / `jupyter` / `pytest` may run Anaconda's copy,
> which doesn't have this project's packages (`ModuleNotFoundError: No module named 'energy'`). Run `source .venv/bin/activate` first
> (check with `which streamlit`: it should end in `.venv/bin/streamlit`), or call it directly: `.venv/bin/streamlit run app/streamlit_app.py`.

Project layout: logic in `src/energy/`, one notebook per step in `notebooks/`, explanations per step in
`docs/`, decisions with row counts in `reports/decision_log.md`.
