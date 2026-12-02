# Interview Q&A

Likely questions and my answers. Grows every step.

## Step 0 - Setup
**Q: How did you make your project reproducible?**
A: A virtual environment with pinned package versions in `requirements.txt`, one random seed in
`config.py` used everywhere, and all logic in an importable package rather than in notebook cells.

**Q: What exactly are you predicting, and why is it a time-series problem?**
A: Tomorrow's total household energy in kWh, using data up to the end of today. The rows are
ordered in time and tomorrow depends on recent days, so I must split chronologically to avoid
training on the future.

## Step 1 - Load and inspect
**Q: How did you handle missing values when loading the data?**
A: I first loaded everything as text and counted the possible markers. `?` appeared in six columns
and empty fields in `Sub_metering_3`, 25,979 each. I declared both as missing and checked that the
NaN counts matched the marker counts exactly.

**Q: What did you find about the missing data?**
A: 1.252% of rows were missing, and always all seven measurements together, so whole readings were
missing (likely the meter was off), not single sensors.

**Q: How do you know there were no gaps in the time series?**
A: From first to last timestamp there should be 2,075,259 minutes. There were exactly 2,075,259 rows,
all unique, sorted, each 1 minute apart, so every missing minute is an explicit NaN row.

## Step 2 - Clean
**Q: Did you remove outliers or bad rows?**
A: No. I inspected first: no negative values, and two physics checks (sub-meters vs total, active vs apparent
power) only failed by amounts explained by rounding, at most 2.4 Wh and about 22 W. So I kept all 2,075,259 rows.

**Q: Why didn't you fill the missing values during cleaning?**
A: 94.9% of missing minutes came from six multi-day outages. Filling them at minute level would invent several
days of consumption. I preferred to decide at the day level, with a coverage measure, what to do with incomplete days.

## Step 3 - Duplicates
**Q: Did you drop duplicate readings?**
A: There were no duplicate timestamps. 6.96% of minutes repeat an earlier reading, but those are real
standby states, so I kept them; dropping them would lower daily energy. The exception was one
400-minute block identical down to 0.01 V, a frozen meter, which I marked as missing.

## Step 3b - Daily table and target
**Q: How did you handle days with missing data?**
A: I computed coverage per day. Days with at least 80% of minutes were rescaled to a full day (61 days,
adding under 10 kWh in total). The 22 days below 80% were set to missing and never used as targets.
Coverage is also a feature.

**Q: How exactly is your target built?**
A: Daily kWh = sum of minute kW / 60. The target on day d is day d+1's energy via shift(-1), on a
complete daily calendar so shifts are calendar days.

## Step 4 - Split
**Q: How did you split, and why not randomly?**
A: By date: train up to 2009-12-31, test 2010. A random split would put 1,107 of 1,111 training days
after the first test day. I also excluded the 2009-12-31 row from training, because its target is a 2010 day.

## Step 5 - EDA
**Q: What did EDA tell you that shaped the model?**
A: Winter use is about 2x summer, weekends are higher, today-tomorrow correlation is 0.6, and the
autocorrelation peaks every 7 days. So I used lags 1, 2, 7, 14, 7- and 28-day rolling means, and calendar features.

## Step 6 - Features
**Q: How did you prevent leakage in feature engineering?**
A: Features only use data up to the end of the forecast day; calendar features describe tomorrow,
which is known in advance. Fitted steps (imputer, scaler) are inside a Pipeline fitted on train only.
A unit test changes future values and checks that today's features don't move.

**Q: Why add missing indicators?**
A: After an outage, an imputed lag looks like a normal day. The indicator tells the model the value was filled in.

## Step 7 - Models
**Q: Which models did you try and which won?**
A: Ridge, RandomForest and HistGradientBoosting, tuned with 5-fold TimeSeriesSplit on training data.
They all reached about 4.9-5.0 kWh CV MAE vs 6.17 for persistence. Ridge won narrowly (4.92) with the
lowest variance across folds, so I kept the simplest model.

**Q: Why MAE?**
A: It's in kWh and easy to explain: "on average we're off by 4.3 kWh a day". I report RMSE and R² as well.

## Step 8 - Test
**Q: How did your model do on unseen data?**
A: On 2010, MAE 4.35 kWh vs 5.13 for persistence, 15% better; R² 0.47. Train, CV and test MAE were close, so no overfitting.

**Q: Your test error is lower than your CV error. Isn't that suspicious?**
A: I checked: the baselines also do better on 2010 (persistence 6.17 -> 5.13), so 2010 is an easier
year. The model's gain over persistence is similar in both, so it's not leakage.

**Q: Where does the model fail?**
A: On sudden spikes or drops, like a 45 kWh Monday predicted at 22, or a two-week holiday in August.
It shrinks predictions toward the average (slope 0.51). Weather and occupancy data would help.

## Step 9 - Explain and deploy
**Q: Which features matter most?**
A: The 7-day rolling mean by far (+0.75 kWh MAE when shuffled), then today's unmetered and total
energy, last week's same weekday and the weekend flag. That's reliance, not causation.

## Step 10 - Neural network
**Q: Did deep learning help?**
A: A small MLP with early stopping beat Ridge on validation (3.69 vs 3.92) but not on test (4.48 vs
4.35). With about 1,000 training rows, the simpler model is the better choice.
