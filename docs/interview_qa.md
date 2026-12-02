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
