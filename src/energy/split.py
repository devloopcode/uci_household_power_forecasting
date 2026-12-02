"""Chronological train/test split (Step 4)."""
from __future__ import annotations

import pandas as pd

from energy import config


def chronological_split(df: pd.DataFrame, train_end: str = config.TRAIN_END,
                        target: str = config.TARGET) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a daily table (index = forecast day d, target = energy of d+1) by time.

    Train: forecast days whose TARGET day is <= train_end, i.e. d <= train_end - 1 day.
           (Row d = train_end would have the first test day as its target -> leakage, so it is excluded.)
    Test:  forecast days d >= train_end (their target days are all after train_end).
    Rows with a missing target are dropped from both (nothing to learn or score).
    """
    end = pd.Timestamp(train_end)
    target_day = df.index + pd.Timedelta(days=1)
    train = df[target_day <= end]
    test = df[df.index >= end]
    return train.dropna(subset=[target]), test.dropna(subset=[target])
