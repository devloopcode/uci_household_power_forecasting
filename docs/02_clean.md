# 02 - Clean

## What we did (plain language)
We turned `Date` + `Time` into one real datetime, made every measurement a number and sorted by
time. Then we looked for anything suspicious: where the missing minutes are, impossible values,
and two physics checks. We found nothing that needs deleting, so **no rows were removed and no
missing value was filled**. The result is saved as `data/interim/minute_clean.parquet`.

## Why
- **Explicit date format.** `01/02/2007` must mean 1 February. If pandas guessed month-first, days
  would be scrambled. With `errors="raise"`, a bad date stops the code instead of quietly becoming empty.
- **Inspect before deleting.** You can't undo a deletion you didn't look at. Example: a row with a
  high value could be a real heater, not an error.
- **Physics checks catch wrong units.** If the sub-meters (parts) were bigger than the total (whole),
  a column would be wrong.
- **No filling yet.** Filling minutes now would invent energy before we decide, at the day level,
  how to treat incomplete days (Step 3b).

## How
| File / function | What it does |
|---|---|
| `src/energy/config.py` | added `INTERIM_FILE`, `MEASUREMENT_COLS`, `SUBMETER_COLS` |
| `src/energy/clean.py` `build_datetime()` | Date + Time -> datetime index (`%d/%m/%Y %H:%M:%S`), drops text columns, sorts |
| `clean.py` `to_float()` | measurement columns -> `float64` |
| `clean.py` `missing_blocks()` | groups consecutive missing minutes into blocks (start, end, length) |
| `clean.py` `value_checks()` | min, max, negatives, zeros per column |
| `clean.py` `submeter_excess()` | sum of sub-meters minus total energy per minute (Wh) |
| `clean.py` `power_vs_apparent()` | active power vs Voltage x Intensity / 1000 |
| `clean.py` `save_interim()` | writes the parquet file |
| `notebooks/02_clean.ipynb` | runs and prints all of the above |

## Results (real output)
- Rows before **2,075,259** -> rows after **2,075,259**. Index `datetime64[us]`, sorted, 0 NaT.
  Range 2006-12-16 17:24 -> 2010-11-26 21:02.
- **Missing blocks: 71**, total 25,979 minutes.
  - 38 blocks are a single minute; 9 blocks are 60 minutes or longer; 6 blocks are a full day (1,440 min) or longer.
  - The 6 blocks of a day or more hold **24,647** of the 25,979 missing minutes.
  - Longest: **2010-08-17 21:02 -> 2010-08-22 21:27 (7,226 min, 120.4 h)**, then 2010-09-25 -> 09-28 (87.3 h),
    2007-04-28 -> 04-30 (62.0 h), 2009-06-13 -> 06-15 (55.1 h), 2010-01-12 -> 01-14 (52.2 h), 2010-03-20 -> 03-21 (33.8 h).
- **Value ranges**: 0 negative values in any column. `Global_active_power` 0.076 to 11.122 kW; Voltage 223.2 to 254.15 V;
  `Global_intensity` 0.2 to 48.4 A. Zeros only in reactive power and sub-meters (normal: device off).
  Sub-meters are always whole numbers (Wh).
- **Sub-meters vs total** (2,049,280 minutes checked): sub-meters > total in 1,050 minutes, but by more than
  1.5 Wh (the rounding limit) in only **10**. Largest excess **2.40 Wh**. Typically the sub-meters are 5.50 Wh *below* the total
  (median), which is the "other" consumption.
- **Active vs apparent power**: `Global_intensity` is always a multiple of 0.2 A. P > V x I in 807,379 minutes;
  after allowing for the 0.2 A rounding, 199,604 remain, with a largest excess of **21.9 W** (median 6.6 W).
- Saved `data/interim/minute_clean.parquet` (23.1 MB). Reloaded: shape (2,075,259, 7), identical to the original, 25,979 NaN per column kept.

## What the results mean
- Missing data is **mostly a few long outages**, not scattered minutes. 94.9% of missing minutes (24,647 of 25,979) sit in
  6 multi-day blocks. Some days will be fully or partly empty; we deal with that in Step 3b.
- No impossible values. Both physics checks fail only by amounts explained by rounding:
  - sub-meters: at most 2.4 Wh
  - power: at most about 22 W, against readings of hundreds or thousands of W

  They are not real errors, so we keep every row.
- One more observation from Step 1: the clock has exactly one row per minute all year, with no
  repeated or skipped hour, so the timestamps don't follow summer-time changes.

## Interview line
"I parsed timestamps with an explicit format, inspected missingness and ran two physics checks.
Missing data came from six multi-day outages, and the only inconsistencies were within rounding,
so I kept every row and left missing values unfilled for a day-level decision later."

## Check yourself
1. Why can't we just let pandas guess the date format?
2. Sub-meters exceeded the total in 1,050 minutes. Why didn't we delete those rows?
3. Why does it matter that the missing minutes are in a few long blocks rather than spread out?
