# 04 - Chronological split

## What we did (plain language)
We split the days by date, as you chose:
- **train**: forecasts whose target day is on or before 2009-12-31
- **test**: forecasts for days in 2010

We handled the boundary day so no 2010 value leaks into training, and wrote tests for the split.
The test set was not used again until Step 8.

## Why
- **A random split leaks the future.** In our data, a random 80/20 split put **1,107 of 1,111**
  training days after the first test day. With lag features it's worse. The training row for 14 March
  has 15 March's energy as its target, and the test row for 15 March uses that same number as `lag_1`.
- **The boundary row.** The row for 2009-12-31 has the energy of **2010-01-01** as its target, a
  test-period value. It must not be in train. It goes to test instead: its features come from 2009,
  and knowing the past is allowed.

## How
| File / function | What it does |
|---|---|
| `config.py` | `TRAIN_END = "2009-12-31"`, `TEST_START = "2010-01-01"` |
| `split.py` `chronological_split()` | train = rows whose target day <= TRAIN_END; test = rows from TRAIN_END on; drops rows with no target |
| `tests/test_split.py` | 5 tests: no overlap, no test-period target in train, boundary row excluded, NaN targets dropped, real-data check |

## Results (real output)
- Boundary row 2009-12-31 (target day 2010-01-01): in train **False**, in test **True**.
- **Train: 1,102 rows**: forecast days 2006-12-17 -> 2009-12-30, target days 2006-12-18 -> 2009-12-31.
- **Test: 315 rows**: forecast days 2009-12-31 -> 2010-11-24, target days 2010-01-01 -> 2010-11-25.
- Dropped for missing target: train 8, test 15. Test share of usable rows: **22.2%**.
- `pytest tests/test_split.py`: **5 passed**.

## What the results mean
The model trains on three winters (2007-2009) and is tested on almost all of 2010, every season
included. Every training target comes before every test target.

## Interview line
"I split by date, never randomly. At the boundary I made sure the last training row's target was
still in the training period, since the target is the next day, and I unit-tested that."

## Check yourself
1. Why does a random split give scores that are too good on time series?
2. Why is the 2009-12-31 row in test and not in train?
3. Why is it fine for a test row's features to come from 2009?
