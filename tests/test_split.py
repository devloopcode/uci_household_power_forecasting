"""The chronological split must never let test-period information into training."""
import numpy as np
import pandas as pd
import pytest

from energy import config
from energy.aggregate import add_target
from energy.split import chronological_split


@pytest.fixture
def daily():
    idx = pd.date_range("2009-12-20", "2010-01-10", freq="D", name="date")
    d = pd.DataFrame({"energy_kWh": np.arange(len(idx), dtype=float)}, index=idx)
    return add_target(d)


def test_train_ends_before_test_starts(daily):
    train, test = chronological_split(daily, "2009-12-31")
    assert train.index.max() < test.index.min()
    assert len(set(train.index) & set(test.index)) == 0


def test_no_test_target_in_train(daily):
    """The target of every training row is a day <= train_end."""
    train, _ = chronological_split(daily, "2009-12-31")
    target_days = train.index + pd.Timedelta(days=1)
    assert target_days.max() <= pd.Timestamp("2009-12-31")
    # boundary row 2009-12-31 (target = 2010-01-01) must NOT be in train
    assert pd.Timestamp("2009-12-31") not in train.index


def test_test_targets_are_all_in_test_period(daily):
    _, test = chronological_split(daily, "2009-12-31")
    assert (test.index + pd.Timedelta(days=1)).min() >= pd.Timestamp("2010-01-01")


def test_rows_without_target_are_dropped(daily):
    daily.loc["2009-12-25", config.TARGET] = np.nan
    train, test = chronological_split(daily, "2009-12-31")
    assert train[config.TARGET].notna().all() and test[config.TARGET].notna().all()
    assert pd.Timestamp("2009-12-25") not in train.index


def test_real_data_split_if_available():
    if not config.FEATURES_FILE.exists():
        pytest.skip("features file not built yet")
    df = pd.read_parquet(config.FEATURES_FILE)
    train, test = chronological_split(df)
    assert (train.index + pd.Timedelta(days=1)).max() <= pd.Timestamp(config.TRAIN_END)
    assert test.index.min() >= pd.Timestamp(config.TRAIN_END)
