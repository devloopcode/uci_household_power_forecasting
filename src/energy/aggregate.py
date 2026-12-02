"""Minute data -> daily table (energy, coverage) and the target (Step 3b)."""
from __future__ import annotations

import pandas as pd

from energy import config

ENERGY_COLS = ["energy_kWh", "sub1_kWh", "sub2_kWh", "sub3_kWh", "other_kWh"]


def to_daily(minute: pd.DataFrame) -> pd.DataFrame:
    """Aggregate a 1-minute table to calendar days.

    energy_kWh = sum(Global_active_power kW) / 60  (each minute at P kW = P/60 kWh)
    subN_kWh   = sum(Sub_metering_N Wh) / 1000
    other_kWh  = energy_kWh - (sub1 + sub2 + sub3)   (everything not on a sub-meter)
    minutes    = rows in that day (1440 for a full day)
    available  = non-missing minutes; coverage = available / 1440
    min_count=1: a day with no data gets NaN, not 0 kWh.
    """
    g = minute.resample("D")
    daily = pd.DataFrame({
        "energy_kWh": g["Global_active_power"].sum(min_count=1) / 60,
        "sub1_kWh": g["Sub_metering_1"].sum(min_count=1) / 1000,
        "sub2_kWh": g["Sub_metering_2"].sum(min_count=1) / 1000,
        "sub3_kWh": g["Sub_metering_3"].sum(min_count=1) / 1000,
        "voltage_mean": g["Voltage"].mean(),
        "minutes": g["Global_active_power"].size(),
        "available": g["Global_active_power"].count(),
    })
    daily["other_kWh"] = daily["energy_kWh"] - daily[["sub1_kWh", "sub2_kWh", "sub3_kWh"]].sum(axis=1, min_count=3)
    daily["coverage"] = daily["available"] / config.MINUTES_PER_DAY
    daily.index.name = "date"
    return daily


def drop_partial_edges(daily: pd.DataFrame) -> pd.DataFrame:
    """Drop the first/last day if recording started/ended during that day (fewer than 1440 rows)."""
    out = daily
    if out["minutes"].iloc[0] < config.MINUTES_PER_DAY:
        out = out.iloc[1:]
    if out["minutes"].iloc[-1] < config.MINUTES_PER_DAY:
        out = out.iloc[:-1]
    return out


def apply_coverage_rule(daily: pd.DataFrame, min_cov: float = config.COVERAGE_MIN) -> pd.DataFrame:
    """Rescale energy of days with coverage >= min_cov to a full day; blank days below min_cov.

    Rescale: 1440 / available. Example: 20 kWh measured over 1296 minutes (90%) -> 20 * 1440/1296 = 22.2 kWh.
    Assumes the missing minutes look like the average of the measured ones.
    """
    out = daily.copy()
    ok = out["coverage"] >= min_cov
    factor = config.MINUTES_PER_DAY / out["available"]
    for c in ENERGY_COLS:
        out[c] = (out[c] * factor).where(ok)  # NaN where coverage < min_cov
    out["voltage_mean"] = out["voltage_mean"].where(ok)
    return out


def complete_calendar(daily: pd.DataFrame) -> pd.DataFrame:
    """One row per calendar day (asfreq('D')), so shift(1) always means the previous calendar day."""
    out = daily.asfreq("D")
    out["coverage"] = out["coverage"].fillna(0.0)  # a day with no row at all has 0% coverage
    return out


def add_target(daily: pd.DataFrame) -> pd.DataFrame:
    """target_kWh on day d = energy_kWh of day d+1 (shift(-1)). The last day gets NaN."""
    out = daily.copy()
    out[config.TARGET] = out["energy_kWh"].shift(-1)
    return out


def build_daily(minute: pd.DataFrame) -> pd.DataFrame:
    """Full Step 3b chain: aggregate -> drop partial edges -> calendar -> coverage rule -> target."""
    d = to_daily(minute)
    d = drop_partial_edges(d)
    d = complete_calendar(d)
    d = apply_coverage_rule(d)
    return add_target(d)
