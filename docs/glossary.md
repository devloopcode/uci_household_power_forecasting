# Glossary

Plain-language definitions, each with a tiny example. Grows every step.

- **Virtual environment (venv)**: a private folder of Python packages for one project.
  Example: `.venv/` holds pandas 3.1.2 for this project only.
- **Pinned version**: an exact package version in `requirements.txt`. Example: `numpy==2.5.5`.
- **kW vs kWh**: kW is power (how fast energy is used right now); kWh is energy (power x time).
  Example: a 2 kW heater running 30 minutes uses 2 x 0.5 = 1 kWh.
- **Regression**: predicting a number (e.g. 23.4 kWh), not a category.
- **Time series**: data ordered in time, where order matters. Example: minute-by-minute power readings.
- **Chronological split**: train on earlier dates, test on later dates. Example: train 2007-2009, test 2010.
- **Data leakage**: the model gets information during training that it would not have at prediction
  time. Example: shuffling days randomly, so the model trains on Wednesday and is tested on Tuesday.
- **Random seed**: a fixed starting number for randomness so results repeat. Example: `RANDOM_SEED = 42`.

## Step 1
- **NaN**: "Not a Number", pandas' marker for a missing value. Example: `?` in the file becomes `NaN` after loading.
- **Missing-value marker**: the text a file uses for "no data". Example: here both `?` and an empty field `;;`.
- **dtype**: a column's data type. Example: `float64` (decimal numbers) vs `str` (text). Math works only on numbers.
- **Separator (sep)**: the character between columns. Example: `16/12/2006;17:24:00;4.216` uses `;`.
- **Full-row duplicate**: two rows identical in every column.
- **Duplicated timestamp**: two rows with the same date and time, even if the values differ.
- **Silent gap**: a time that has no row at all, so it never appears as NaN. Example: 10:00, 10:03 -> 10:01 and 10:02 missing.
- **Skewed distribution**: most values are small with a long tail of large ones; the mean is pulled above the median.
  Example: power median 0.602 kW, mean 1.092 kW.
- **Quartiles (25% / 50% / 75%)**: the values below which 25%, 50% (median) and 75% of the data fall.

## Step 2
- **Datetime index**: using the timestamp as the row label, so you can select or resample by time. Example: `df.loc["2007-02-01"]` gives that whole day.
- **Explicit format**: telling pandas exactly how a date is written. Example: `%d/%m/%Y` reads `01/02/2007` as 1 February.
- **NaT**: "Not a Time", the missing value for datetimes.
- **Missing block (run)**: consecutive missing minutes. Example: 10:00-10:59 all NaN = one 60-minute block.
- **Sanity check / physical consistency check**: test that data obeys known rules. Example: parts (sub-meters) can't exceed the whole (total).
- **Active vs apparent power**: active power (kW) does real work and is what you pay for; apparent power = voltage x current. Active <= apparent.
- **Rounding tolerance**: how far off a value can be only because it was rounded. Example: whole-Wh sub-meters, 3 of them -> up to 1.5 Wh.
- **Parquet**: a compressed column file format that keeps data types. Example: 133 MB text -> 23.1 MB parquet, loads much faster.
- **Imputation (filling)**: replacing missing values with estimates. We did NOT do it in this step.

## Step 3
- **True duplicate**: same timestamp and same values. Example: the 10:05 row appears twice, identically.
- **Frozen (stuck) meter**: a logger repeating the same values. Example: 400 minutes at exactly 241.18 V.
- **Standby load**: small constant use when "nothing" is on. Example: fridge + router at 0.08 kW at night.

## Step 3b
- **Resample / aggregate**: group rows into bigger time buckets. Example: 1,440 minutes -> 1 day.
- **Coverage**: share of a day's minutes actually recorded. Example: 1,296 / 1,440 = 90%.
- **Rescaling**: scaling a partial total to a full day. Example: 20 kWh x 1440/1296 = 22.2 kWh.
- **asfreq('D')**: forces one row per calendar day, adding empty rows for absent days.
- **shift(-1) / shift(1)**: move values up (next day's value onto today's row) / down (yesterday's onto today's row).
- **Target**: what we predict. Here: tomorrow's energy, `target_kWh`.

## Step 4
- **Chronological split**: train on earlier dates, test on later dates. Example: train <= 2009, test 2010.
- **Boundary leakage**: the last training row's target lies in the test period. Example: row 2009-12-31 -> target 2010-01-01.
- **Unit test**: a small automatic check that code behaves as intended. Example: `assert train.max() < test.min()`.

## Step 5
- **EDA**: exploratory data analysis: plots and summaries to understand the data before modelling.
- **Seasonality**: a repeating pattern. Example: winter about 2x summer every year.
- **Trend**: a lasting change across cycles. Example: use rising every year (not seen here).
- **Autocorrelation (ACF)**: correlation of a series with itself k days earlier. Example: lag-1 ACF = 0.605.
- **Pearson r**: strength of a linear relation, from -1 to 1. Example: today vs tomorrow r = 0.605.
- **Boxplot**: box = middle 50%, line = median, whiskers = typical range, dots = outliers.

## Step 6
- **Lag feature**: a past value used as input. Example: `lag_1` = today's energy when predicting tomorrow.
- **Rolling mean / std**: average / spread over a sliding window. Example: `roll_mean_7` = mean of the last 7 days.
- **Data leakage**: the model sees information it wouldn't have at prediction time. Example: a rolling mean including tomorrow.
- **Imputation**: filling missing values. Example: median fill of `lag_1` after an outage.
- **Missing indicator**: a 0/1 column "this value was missing". Example: `missingindicator_lag_1`.
- **StandardScaler**: rescales to mean 0, std 1 (fitted on train). Example: 36 kWh -> (36 - 26) / 10 = 1.0.
- **One-hot encoding**: one 0/1 column per category. Example: Monday -> [1, 0, 0, 0, 0, 0, 0].
- **Pipeline / ColumnTransformer**: sklearn objects that chain preprocessing and model, and apply different steps to different columns, all fitted only on training data.

## Step 7
- **Baseline**: a trivial predictor to beat. Example: persistence = "tomorrow = today".
- **Persistence / seasonal naive**: tomorrow = today / tomorrow = same weekday last week.
- **MAE**: mean absolute error. Example: errors 2, 0, 6 -> 2.67 kWh.
- **RMSE**: root mean squared error. Same errors -> 3.65 kWh (big misses weigh more).
- **R²**: share of variance explained. 1 = perfect, 0 = as good as the mean.
- **TimeSeriesSplit**: CV folds where each validation block comes after its training data.
- **Hyperparameter**: a setting chosen before training. Example: Ridge `alpha`, tree `max_depth`.
- **Grid search**: trying every combination of a small list of hyperparameters with CV.
- **Ridge**: linear regression with a penalty on large coefficients (alpha), which reduces overfitting.
- **Random forest / gradient boosting**: many decision trees averaged / added one after another to correct errors.

## Step 8
- **Test set**: data held back until the end and used once for the final score.
- **Overfitting**: great on training data, worse on new data. Check: train vs CV vs test error.
- **Residual**: actual - predicted. Example: 45.2 - 21.8 = 23.4 kWh.
- **Bias (of a model)**: average residual. Example: 0.03 kWh (almost none).
- **Shrinkage toward the mean**: predictions less spread out than reality. Example: slope 0.51.

## Step 9
- **Permutation importance**: how much the score worsens when one feature's values are shuffled. Example: `roll_mean_7` +0.75 kWh MAE.
- **joblib**: saves Python objects (like a fitted pipeline) to a file.
- **Model metadata**: facts saved next to a model: features, versions, split, metrics.
- **Streamlit**: a Python library for small web apps / demos.

## Step 10
- **MLP (multi-layer perceptron)**: a neural network of fully connected layers. Example: 46 -> 64 -> 32 -> 1.
- **Epoch**: one pass over all training data.
- **Batch**: a small group of rows processed together. Example: 32 rows.
- **Early stopping**: stop training when validation loss stops improving; keep the best epoch.
- **Dropout**: randomly switches off neurons during training to reduce overfitting.
- **Validation set**: data used to make training decisions (when to stop), separate from test.
- **`model.train()` / `model.eval()`**: switch dropout etc. on / off.
- **`torch.no_grad()`**: don't track gradients (evaluation only).
- **`optimizer.zero_grad()`**: reset gradients before each step; otherwise they add up.
