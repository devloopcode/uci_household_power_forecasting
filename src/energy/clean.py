"""Inspection helpers (Step 1) and cleaning / sanity-check functions (Step 2)."""
from __future__ import annotations

import pandas as pd

from energy import config

DATETIME_FORMAT = "%d/%m/%Y %H:%M:%S"


def count_raw_markers(df_text: pd.DataFrame, markers=("?", "")) -> pd.DataFrame:
    """For a text-only DataFrame, count how often each marker appears in each column."""
    out = {f"count_{m!r}": (df_text == m).sum() for m in markers}
    return pd.DataFrame(out)


def missing_table(df: pd.DataFrame) -> pd.DataFrame:
    """Missing count and % per column."""
    n = df.isna().sum()
    return pd.DataFrame({"missing": n, "missing_%": (100 * n / len(df)).round(3)})


def rows_with_any_missing(df: pd.DataFrame) -> tuple[int, float]:
    """Number and % of rows with at least one missing value."""
    n = int(df.isna().any(axis=1).sum())
    return n, round(100 * n / len(df), 3)


def duplicate_counts(df: pd.DataFrame) -> dict:
    """Fully duplicated rows and duplicated (Date, Time) pairs. Counts only, nothing removed."""
    return {
        "full_row_duplicates": int(df.duplicated().sum()),
        "duplicated_timestamps": int(df.duplicated(subset=["Date", "Time"]).sum()),
    }


def time_coverage(df: pd.DataFrame) -> dict:
    """Compare expected minutes (first -> last timestamp) with actual rows.

    Parses Date + Time with an explicit format on a temporary Series; df is not changed.
    """
    ts = pd.to_datetime(df["Date"] + " " + df["Time"], format=DATETIME_FORMAT)
    first, last = ts.min(), ts.max()
    expected = int((last - first) / pd.Timedelta(minutes=1)) + 1  # +1: both ends included
    steps = ts.diff().dropna()
    return {
        "first_timestamp": first,
        "last_timestamp": last,
        "expected_minutes": expected,
        "actual_rows": len(df),
        "rows_minus_expected": len(df) - expected,
        "unique_timestamps": int(ts.nunique()),
        "is_sorted": bool(ts.is_monotonic_increasing),
        "time_steps_not_1_min": int((steps != pd.Timedelta(minutes=1)).sum()),
    }


# ---------------------------------------------------------------- Step 2: cleaning
def build_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Combine Date + Time into one datetime index (explicit format), drop the text columns, sort.

    An explicit format means a date like 01/02/2007 is always read as 1 February (day first),
    never guessed. errors="raise": a malformed date stops us instead of becoming NaT silently.
    """
    out = df.copy()
    ts = pd.to_datetime(out["Date"] + " " + out["Time"], format=DATETIME_FORMAT, errors="raise")
    out = out.drop(columns=["Date", "Time"])
    out.index = pd.DatetimeIndex(ts, name="datetime")
    return out.sort_index()


def to_float(df: pd.DataFrame, cols=config.MEASUREMENT_COLS) -> pd.DataFrame:
    """Make sure every measurement column is float64 (NaN stays NaN)."""
    out = df.copy()
    out[cols] = out[cols].astype("float64")
    return out


def missing_blocks(df: pd.DataFrame, col: str = "Global_active_power") -> pd.DataFrame:
    """Find runs of consecutive missing minutes in `col`.

    Returns one row per run: start, end, length in minutes (and hours), longest first.
    Assumes a sorted 1-minute index with no absent rows (checked in Step 1).
    """
    is_na = df[col].isna()
    run_id = (is_na != is_na.shift()).cumsum()  # new id each time NaN/not-NaN switches
    na_runs = is_na[is_na].groupby(run_id[is_na])
    blocks = pd.DataFrame({
        "start": na_runs.apply(lambda s: s.index.min()),
        "end": na_runs.apply(lambda s: s.index.max()),
        "minutes": na_runs.size(),
    })
    blocks["hours"] = (blocks["minutes"] / 60).round(1)
    return blocks.sort_values("minutes", ascending=False).reset_index(drop=True)


def value_checks(df: pd.DataFrame, cols=config.MEASUREMENT_COLS) -> pd.DataFrame:
    """Per column: min, max, number of negative values, number of zeros."""
    return pd.DataFrame({
        "min": df[cols].min(),
        "max": df[cols].max(),
        "negative": (df[cols] < 0).sum(),
        "zero": (df[cols] == 0).sum(),
    })


def submeter_excess(df: pd.DataFrame) -> pd.DataFrame:
    """Sanity check: sub-meters (Wh per minute) should not exceed total energy that minute.

    total_Wh = Global_active_power (kW) * 1000 / 60. excess_Wh = sum of sub-meters - total_Wh.
    Positive excess = physically impossible (beyond rounding).
    """
    out = pd.DataFrame(index=df.index)
    out["total_Wh"] = df["Global_active_power"] * 1000 / 60
    out["submeters_Wh"] = df[config.SUBMETER_COLS].sum(axis=1, min_count=3)
    out["excess_Wh"] = out["submeters_Wh"] - out["total_Wh"]
    return out


def power_vs_apparent(df: pd.DataFrame) -> pd.DataFrame:
    """Sanity check: active power can't exceed apparent power S = V * I / 1000 (kW).

    ratio = Global_active_power / S. ratio > 1 is physically impossible beyond measurement rounding
    (Global_intensity is rounded to 0.2 A, so small excesses are expected at low current).
    """
    out = pd.DataFrame(index=df.index)
    out["apparent_kW"] = df["Voltage"] * df["Global_intensity"] / 1000
    out["ratio"] = df["Global_active_power"] / out["apparent_kW"]
    return out


def save_interim(df: pd.DataFrame, path=config.INTERIM_FILE):
    """Save cleaned minute data as parquet (keeps dtypes and the datetime index)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)
    return path


# ---------------------------------------------------------------- Step 3: duplicates
def drop_true_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows that repeat BOTH the timestamp and every value (true duplicates).

    Rows with the same timestamp but different values are NOT removed here: they would need a
    decision (which reading is right?). We report them separately.
    """
    key = df.reset_index()
    is_true_dup = key.duplicated().to_numpy()
    return df[~is_true_dup]


def timestamp_conflicts(df: pd.DataFrame) -> int:
    """Number of rows whose timestamp already appeared (with any values)."""
    return int(df.index.duplicated().sum())


def measurement_duplicates(df: pd.DataFrame, cols=config.MEASUREMENT_COLS) -> dict:
    """Duplicates on the measurement columns only (timestamp ignored).

    Split into all-missing rows (identical NaN rows from outages) and real readings.
    """
    measured = df[cols].dropna(how="all")
    return {
        "all_missing_rows": int(df[cols].isna().all(axis=1).sum()),
        "measured_rows": len(measured),
        "measured_rows_repeating_earlier_reading": int(measured.duplicated().sum()),
        "distinct_measured_readings": int((~measured.duplicated()).sum()),
    }


def most_common_readings(df: pd.DataFrame, n: int = 5, cols=config.MEASUREMENT_COLS) -> pd.DataFrame:
    """The n most frequent identical readings (all 7 values), with how often they occur."""
    measured = df[cols].dropna(how="all")
    return measured.value_counts().head(n).rename("times_seen").reset_index()


def frozen_runs(df: pd.DataFrame, min_minutes: int = config.FROZEN_MIN_MINUTES,
                cols=config.MEASUREMENT_COLS) -> pd.DataFrame:
    """Runs of consecutive minutes where all 7 values are exactly identical (a stuck meter).

    Voltage is recorded to 0.01 V and normally changes every minute, so long identical runs are not real.
    Returns start, end, minutes for runs of at least `min_minutes`.
    """
    x = df[cols]
    same_as_prev = x.notna().all(axis=1) & (x == x.shift()).all(axis=1)
    run_id = (~same_as_prev).cumsum()
    g = x.index.to_series().groupby(run_id)
    runs = pd.DataFrame({"start": g.min(), "end": g.max(), "minutes": g.size()})
    runs = runs[x.notna().all(axis=1).groupby(run_id).first()]  # ignore all-NaN runs (outages)
    runs = runs[runs["minutes"] >= min_minutes]
    return runs.sort_values("minutes", ascending=False).reset_index(drop=True)


def mask_runs(df: pd.DataFrame, runs: pd.DataFrame, cols=config.MEASUREMENT_COLS) -> pd.DataFrame:
    """Set the measurement columns to NaN inside each run (rows are kept)."""
    out = df.copy()
    for r in runs.itertuples():
        out.loc[r.start:r.end, cols] = float("nan")
    return out
