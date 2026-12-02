"""Past-only features (Step 6).

Convention: row d = "end of day d", target = energy of day d+1 (the TARGET day).
Lags are counted from the target day:
  lag_1  = energy of day d      (the day before the target = "today")
  lag_2  = energy of day d-1
  lag_7  = energy of day d-6    (same weekday as the target, one week earlier)
  lag_14 = energy of day d-13
Rolling stats use days d-6..d (7 days) or d-27..d (28 days): the window ends today, i.e. it is
"shifted by 1" relative to the target day and never contains the target day.
Calendar features describe the target day (dates of tomorrow are known in advance).
"""
from __future__ import annotations

import holidays
import pandas as pd

from energy import config

LAGS = [1, 2, 7, 14]
WINDOWS = {7: 5, 28: 20}  # window -> min_periods (allow a few missing days inside the window)


def add_features(daily: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of `daily` with feature columns added. Needs a complete daily calendar."""
    if daily.index.freq is None and len(daily) > 1:
        assert (daily.index.to_series().diff().dropna() == pd.Timedelta(days=1)).all(), \
            "index must be a complete daily calendar (use asfreq('D'))"
    out = daily.copy()
    e = out["energy_kWh"]

    for k in LAGS:  # lag_k = energy k days before the target day = e shifted by k-1
        out[f"lag_{k}"] = e.shift(k - 1)

    for w, minp in WINDOWS.items():  # window ends on day d (today)
        out[f"roll_mean_{w}"] = e.rolling(w, min_periods=minp).mean()
        out[f"roll_std_{w}"] = e.rolling(w, min_periods=minp).std()

    for c in ["sub1_kWh", "sub2_kWh", "sub3_kWh", "other_kWh"]:  # today's sub-meter energy
        out[f"{c.replace('_kWh', '')}_lag_1"] = out[c]
    out["coverage_today"] = out["coverage"]

    target_day = out.index + pd.Timedelta(days=1)
    fr_holidays = holidays.country_holidays("FR", years=range(target_day.year.min(), target_day.year.max() + 1))
    out["target_dow"] = target_day.day_of_week            # 0 = Monday
    out["target_month"] = target_day.month
    out["target_is_weekend"] = (target_day.day_of_week >= 5).astype(int)
    out["target_is_holiday"] = pd.Index(target_day.date).isin(list(fr_holidays.keys())).astype(int)
    return out


FEATURE_COLS = (
    [f"lag_{k}" for k in LAGS]
    + [f"roll_{s}_{w}" for w in WINDOWS for s in ("mean", "std")]
    + ["sub1_lag_1", "sub2_lag_1", "sub3_lag_1", "other_lag_1", "coverage_today"]
    + ["target_dow", "target_month", "target_is_weekend", "target_is_holiday"]
)
CALENDAR_COLS = ["target_dow", "target_month"]


def make_xy(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Split a feature table into X (feature columns only) and y (target)."""
    return df[FEATURE_COLS].copy(), df[config.TARGET].copy()
