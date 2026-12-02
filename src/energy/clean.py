"""Inspection helpers (Step 1). Cleaning functions are added in Step 2."""
from __future__ import annotations

import pandas as pd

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
