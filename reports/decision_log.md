# Decision log

Every cleaning / modeling decision, with the reason and the row counts before and after.

| Step | Decision | Reason | Rows before | Rows after |
|------|----------|--------|-------------|------------|
| 0 | Use the project folder as the root (instead of a sub-folder `energy-forecast/`) | `data/raw/household_power_consumption.txt` was already there; no data changed | - | - |
| 1 | Treat both `?` and empty fields as missing (`na_values=['?','']`, `keep_default_na=False`) | Raw text has 25,979 `?` in 6 columns and 25,979 empty fields in `Sub_metering_3`; NaN counts verified equal to marker counts | 2,075,259 | 2,075,259 (no rows removed) |
| 1 | Get raw data from the official zip (not `ucimlrepo`) | Keeps the original text file so missing markers can be inspected; file already present, nothing downloaded | - | - |
| 2 | Combine Date + Time into a datetime index with explicit format `%d/%m/%Y %H:%M:%S`, `errors="raise"`; sort | Avoid day/month confusion; fail loudly on bad dates (0 NaT) | 2,075,259 | 2,075,259 |
| 2 | Keep the 1,050 minutes where sub-meters > total (only 10 exceed the 1.5 Wh rounding limit, max 2.40 Wh) | Explained by whole-Wh rounding of sub-meters; not real errors | 2,075,259 | 2,075,259 |
| 2 | Keep the 199,604 minutes where P > V x (I + 0.1) / 1000 (max excess 21.9 W) | Small vs readings; explained by 0.2 A rounding of intensity and per-minute averaging | 2,075,259 | 2,075,259 |
| 2 | Do NOT fill missing values; save `data/interim/minute_clean.parquet` with 25,979 NaN per column | 24,647 of 25,979 missing minutes are in 6 multi-day blocks; decide at day level in Step 3b | 2,075,259 | 2,075,259 |
| 3 | Remove true duplicates (timestamp + all values) | Would be summed twice; none found | 2,075,259 | 2,075,259 |
| 3 | Keep the 142,582 measured minutes that repeat an earlier reading | Real repeated states (standby); dropping would bias daily energy down | 2,075,259 | 2,075,259 |
| 3 | **User choice:** mark the frozen run 2008-10-06 10:09-16:48 (400 identical minutes) as missing (rows kept) | Identical to 0.01 V for 400 min; the next-longest identical run is 3 min. Missing minutes 25,979 -> 26,379 | 2,075,259 | 2,075,259 |
| 3b | Drop the partial first day (2006-12-16, 396 min) and last day (2010-11-26, 1,263 min) | Partial recordings look like low-energy days | 1,442 days | 1,440 days |
| 3b | `asfreq('D')` complete calendar | Lags must be calendar lags; 0 days added | 1,440 days | 1,440 days |
| 3b | **User choice:** rescale coverage >= 80% by 1440/available; set energy to NaN below 80%; keep coverage as a feature | 61 days rescaled (+9.86 kWh total); 22 days blanked | 1,440 days (1,431 with energy, 9 NaN) | 1,418 days with energy, 22 NaN |
| 3b | Target = `energy_kWh.shift(-1)` | Next-day energy; the last day and the days before blanked days have no target | 1,440 | 1,417 usable targets |
| 4 | **User choice:** split at 2009-12-31; train = target day <= 2009-12-31; the boundary row 2009-12-31 goes to test | No test-period target in train | 1,417 usable rows | train 1,102 / test 315 |
| 6 | Calendar features describe the target day; lags counted from the target day; rolling windows end today with `min_periods` 5/7 and 20/28 | Past-only features; tolerate a few blank days in a window | 1,440 | 1,440 (17 features) |
| 6 | Median imputation + missing indicators + scaling inside the Pipeline, fitted on train only | Imputer/scaler learn statistics; avoid leakage | - | - |
| 7 | Widened the hyperparameter grids after the first search hit grid edges | Ridge alpha 100 was the largest value tried; after widening, Ridge and RF optima are interior | - | - |
| 7 | Chose Ridge (alpha = 100) on CV MAE (4.916) before touching test | Lowest CV MAE and lowest fold variance; ties with RF (4.920) | - | - |
| 8 | Evaluated on test once; saved the fitted pipeline to `models/model.joblib` | Honest estimate of future error | - | - |
| 9 | Did NOT drop `roll_std_7` despite negative test importance (-0.074) | Changing the model after seeing test results would be tuning on test | - | - |
| 10 | **User choice:** run optional Step 10. Validation = last 20% of train (221 rows); test evaluated once; not used to change the final model | Extra experiment, reported separately | train 1,102 | NN-train 881 / val 221 |
