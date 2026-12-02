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
