"""Features must use only the past: changing a future day must not change today's features."""
import numpy as np
import pandas as pd
import pytest

from energy import config
from energy.aggregate import add_target
from energy.features import FEATURE_COLS, add_features


@pytest.fixture
def daily():
    rng = np.random.default_rng(config.RANDOM_SEED)
    idx = pd.date_range("2008-01-01", periods=80, freq="D", name="date")
    d = pd.DataFrame({
        "energy_kWh": rng.uniform(10, 40, len(idx)),
        "sub1_kWh": rng.uniform(0, 2, len(idx)),
        "sub2_kWh": rng.uniform(0, 2, len(idx)),
        "sub3_kWh": rng.uniform(0, 8, len(idx)),
        "coverage": 1.0,
    }, index=idx)
    d["other_kWh"] = d["energy_kWh"] - d[["sub1_kWh", "sub2_kWh", "sub3_kWh"]].sum(axis=1)
    return add_target(d)


def test_future_change_does_not_change_features(daily):
    day = pd.Timestamp("2008-02-15")
    before = add_features(daily).loc[day, FEATURE_COLS]
    changed = daily.copy()
    future = changed.index > day
    changed.loc[future, ["energy_kWh", "sub1_kWh", "sub2_kWh", "sub3_kWh", "other_kWh"]] *= 100
    after = add_features(changed).loc[day, FEATURE_COLS]
    pd.testing.assert_series_equal(before, after)


def test_lag_definitions(daily):
    f = add_features(daily)
    day = pd.Timestamp("2008-02-15")
    e = daily["energy_kWh"]
    assert f.loc[day, "lag_1"] == e.loc[day]                                   # today
    assert f.loc[day, "lag_7"] == e.loc[day - pd.Timedelta(days=6)]            # target weekday, last week
    assert np.isclose(f.loc[day, "roll_mean_7"], e.loc[day - pd.Timedelta(days=6):day].mean())
    assert f.loc[day, config.TARGET] == e.loc[day + pd.Timedelta(days=1)]      # tomorrow


def test_no_feature_equals_the_target(daily):
    f = add_features(daily).dropna()
    for c in FEATURE_COLS:
        assert not np.allclose(f[c], f[config.TARGET]), f"{c} is identical to the target"


def test_calendar_describes_target_day(daily):
    f = add_features(daily)
    day = pd.Timestamp("2008-02-15")  # a Friday -> target day is Saturday
    assert f.loc[day, "target_dow"] == 5
    assert f.loc[day, "target_is_weekend"] == 1


def test_target_not_in_feature_list():
    assert config.TARGET not in FEATURE_COLS
