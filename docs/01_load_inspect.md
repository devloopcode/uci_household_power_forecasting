# 01 - Load and inspect

## What we did (plain language)
We opened the raw file without changing it and wrote down its basic facts: size, columns,
types, how missing values are written, the time range, gaps, duplicates and the spread of
`Global_active_power`. We drew no conclusions and changed no data.

## Why
- **Check the missing markers first.** UCI says values may be `?` or empty. If we had declared only
  `?`, one column would have been loaded wrong. Tiny example: `["0.0", ""]` becomes text, not numbers.
- **Check for gaps by counting minutes.** A minute with no row at all never shows up as NaN.
  Tiny example: rows at 10:00 and 10:03 only = 2 minutes missing, 0 NaN.
- **Count duplicates before summing.** A duplicated minute would be counted twice in the daily total.

## How
| File / function | What it does |
|---|---|
| `src/energy/data.py` `download_raw()` | downloads the official zip only if the raw file is missing |
| `data.py` `load_raw_as_text()` | loads everything as text so we can count the raw markers |
| `data.py` `load_raw()` | `sep=';'`, `na_values=['?', '']`, `keep_default_na=False`; Date/Time kept as text |
| `src/energy/clean.py` `count_raw_markers()` | counts `?` and empty strings per column |
| `clean.py` `missing_table()`, `rows_with_any_missing()` | missing count/% per column and per row |
| `clean.py` `time_coverage()` | first/last timestamp, expected vs actual minutes, sort check |
| `clean.py` `duplicate_counts()` | full-row duplicates and duplicated (Date, Time) |
| `notebooks/01_load_inspect.ipynb` | runs all of the above |

We used the official zip rather than `ucimlrepo`, because `ucimlrepo` returns an already-parsed
table and would hide how missing values are written in the file. The file was already present, so
nothing was downloaded.

## Results (real output)
- File: `household_power_consumption.txt`, 133.0 MB, **2,075,259 data rows**, 9 columns.
- Missing markers in the raw text:
  - 6 measurement columns: **25,979 `?`** each, 0 empty
  - `Sub_metering_3`: **0 `?`, 25,979 empty**
  - Date, Time: none
- After loading: the 7 measurement columns are `float64`, Date and Time are `str`.
  NaN count == marker count for every column: **True**.
- Missing per column: 25,979 (**1.252%**) for each of the 7 measurement columns.
- Rows with at least one missing value: **25,979 (1.252%)**. Rows where all 7 are missing: **25,979**.
- Time range: **2006-12-16 17:24:00 to 2010-11-26 21:02:00**.
  Expected minutes = 2,075,259; actual rows = 2,075,259 (difference **0**).
  Unique timestamps 2,075,259, sorted: True, steps that are not 1 minute: **0**.
- Duplicates: full-row **0**, duplicated timestamps **0**.
- `Global_active_power` (kW): count 2,049,280, mean 1.092, std 1.057, min 0.076,
  25% 0.308, median 0.602, 75% 1.528, max 11.122. Values < 0: 0; values == 0: 0.

## What the results mean
- Both missing markers really occur: `?` in 6 columns, empty fields in `Sub_metering_3`.
  Checking was worth it.
- Missing values always come as whole rows. When a reading is missing, all 7 measurements are
  missing together. This looks like the meter was off, not one sensor failing.
- No minute is absent from the timeline: one row per minute, in order, no duplicates. So all
  missingness is visible as NaN.
- The power values are skewed. The mean (1.092) is well above the median (0.602), so most minutes
  are low with some high peaks. No negative or zero values.

## Interview line
"I inspected the raw file before cleaning. Missing values were encoded two ways, `?` and empty
fields, and always affected whole rows (1.25%). The timeline had exactly one row per minute with
no duplicates."

## Check yourself
1. Why did we count `?` and empty fields on a text-only load before the real load?
2. The NaN count is the same in every column. What does "all 7 missing in the same 25,979 rows" tell you?
3. Why can a gap in time exist even when `isna().sum()` is 0, and how did we check for it?
