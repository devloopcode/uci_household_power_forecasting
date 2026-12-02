# 03 - Duplicates

## What we did (plain language)
We looked for three kinds of repeats:
1. Rows identical in timestamp and values: none found.
2. Rows with the same timestamp but different values: none found.
3. Minutes whose 7 readings repeat an earlier minute. These are normal and we kept them.

While looking at (3), we found one **frozen meter** block: 400 minutes in a row with exactly the same
values. With your agreement, we marked those 400 minutes as missing.

## Why
- **True duplicates inflate daily sums.** One duplicated 3 kW minute adds 0.05 kWh to its day.
  We check before splitting, so a duplicate can't end up in both train and test.
- **Identical readings at different minutes are real.** A house on standby (fridge only) draws the
  same small power for hours. Example: 0.08 kW, 0 Wh on every sub-meter, at 03:10 and at 03:45.
  Deleting those minutes would delete real night-time use and push daily energy down. This is the
  time-series version of "re-check duplicates after dropping the ID column". Here the ID is the
  timestamp, and the answer is to keep them.
- **A frozen meter is different.** Voltage is recorded to 0.01 V and changes almost every minute,
  so 400 identical minutes in a row (including 241.18 V) can't be real.

## How
| File / function | What it does |
|---|---|
| `clean.py` `drop_true_duplicates()` | removes rows repeating timestamp + all values |
| `clean.py` `timestamp_conflicts()` | counts repeated timestamps |
| `clean.py` `measurement_duplicates()`, `most_common_readings()` | duplicates on the 7 measurements only |
| `clean.py` `frozen_runs()`, `mask_runs()` | finds runs of identical consecutive readings (>= `FROZEN_MIN_MINUTES` = 10) and sets them to NaN |
| `notebooks/03_duplicates.ipynb` | runs it all, saves `data/interim/minute_final.parquet` |

## Results (real output)
- True duplicates removed: **0** (2,075,259 -> 2,075,259). Timestamps repeated with different values: **0**.
- Measurement-only duplicates:
  - all-missing rows: 25,979
  - measured rows: 2,049,280, of which **142,582 (6.96%)** repeat an earlier reading
  - distinct readings: 1,906,698
- Most frequent identical reading: 0.36 kW, 0.078 kW reactive, 241.18 V, 1.6 A, sub-meters 0/0/1, seen **400** times.
  The next most frequent are 0.08 kW standby readings, seen 26-29 times.
- Runs of identical consecutive readings >= 10 min: **1**, from 2008-10-06 10:09 to 16:48 (400 min).
  The next-longest runs are 3 minutes.
- After masking: missing minutes 25,979 -> **26,379** (+400); rows unchanged; 2008-10-06 has 1,040 / 1,440 minutes (72.2%).

## What the results mean
The file had no real duplicates. Repeated readings are mostly standby states and are kept. One
6.7-hour block was a stuck logger. It's now marked as missing, which turned 2008-10-06 into a
low-coverage day (handled in Step 3b).

## Interview line
"There were no duplicate rows or timestamps. Identical readings at different minutes are real
standby states, so I kept them. But one 400-minute block identical down to 0.01 V was a frozen
meter, which I marked as missing."

## Check yourself
1. Why would deleting all repeated readings bias the daily energy downward?
2. What made the 400-minute block different from the other repeated readings?
3. Why mark the frozen minutes as NaN instead of deleting the rows?
