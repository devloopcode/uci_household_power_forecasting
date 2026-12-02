# 03b - Daily table and target

## What we did (plain language)
We turned 2 million minutes into **1,440 calendar days**. For each day we computed:
- total energy (kWh)
- each sub-meter in kWh, and "other" (total minus the sub-meters)
- mean voltage
- coverage (share of minutes actually recorded)

We dropped the two partial edge days and applied your coverage rule. Then we created the target:
**tomorrow's** total energy.

## Why
- **kW -> kWh**: each minute at P kW uses P/60 kWh. Example: 1.2 kW for a minute = 0.02 kWh.
- **`min_count=1`**: a day with no data becomes NaN, not a fake 0 kWh.
- **Partial edge days**: the recording starts at 17:24 and ends at 21:02. Those days look like
  low-energy days but are only partly recorded.
- **Coverage rule** (your choice): days with coverage >= 80% are rescaled by 1440 / available minutes;
  days below 80% get NaN energy and are never used as a target. Example: 20 kWh measured over
  1,296 minutes (90%) becomes 22.2 kWh. Below 80% we have too little of the day to trust that guess.
- **Complete calendar (`asfreq('D')`)**: so `shift(1)` always means the previous calendar day, not the previous row.
- **Target = `shift(-1)`**. 3-row example: Mon 20, Tue 25, Wed 18 kWh -> targets Mon 25, Tue 18, Wed NaN.
  With `shift(+1)` the "target" would be yesterday, which the model can copy perfectly.

## How
| File / function | What it does |
|---|---|
| `aggregate.py` `to_daily()` | resample to days: energy, sub-meters, other, voltage, minutes, available, coverage |
| `aggregate.py` `drop_partial_edges()` | drops first/last day if they have < 1440 rows |
| `aggregate.py` `complete_calendar()` | `asfreq('D')`; a day with no row gets coverage 0 |
| `aggregate.py` `apply_coverage_rule()` | rescales >= 80%, blanks < 80% (`config.COVERAGE_MIN`) |
| `aggregate.py` `add_target()` | `target_kWh = energy_kWh.shift(-1)` |
| `aggregate.py` `build_daily()` | the whole chain in one call (used by `make_dataset.py`) |

## Results (real output)
- Daily rows: 1,442 (2006-12-16 -> 2010-11-26). The first day has **396** minutes and the last **1,263**. Both dropped -> **1,440** days (2006-12-17 -> 2010-11-25).
- `asfreq('D')` added 0 days (the calendar was already complete); every step = 1 day.
- Coverage:
  - complete days: 1,357
  - days with some missing minutes: 83
  - below 99%: 30; below 95%: 24; below 90%: 23
  - **below 80%: 22**; below 50%: 19; at 0%: 9
- Rule applied: **61 days rescaled**, **22 days blanked**, 1,357 unchanged. Rescaling added 9.86 kWh in total, at most 2.30 kWh on one day.
- Blanked days: 2007-04-28/29/30, 2008-10-06 (frozen meter), 2009-06-13/14/15, 2009-08-13, 2010-01-12/13/14, 2010-03-20/21, 2010-08-18 to 08-22, 2010-09-25 to 09-28.
- Target check: `target[d] == energy[d+1]` for every day: True. Rows with a usable target: **1,417**; NaN target: 23.
- Saved `data/processed/daily.parquet`, shape (1440, 10).

## What the results mean
Almost all days are complete. Rescaling changes the totals very little (under 10 kWh over 61 days).
The 22 blanked days are the long outages plus the frozen-meter day. They stay in the calendar, so
lags stay aligned, but they can't be a target.

## Interview line
"I aggregated minute power to daily kWh, dropped the partial first and last days, rescaled days with
at least 80% coverage, and blanked the rest. The target is next-day energy via shift(-1) on a complete
daily calendar."

## Check yourself
1. Why is the target `shift(-1)` and not `shift(1)`?
2. What would go wrong with `shift` if a calendar day were missing as a row?
3. What assumption does rescaling make, and why don't we apply it below 80% coverage?
