"""Preprocessing + model pipeline (Step 6)."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from energy.features import CALENDAR_COLS


def column_groups(X: pd.DataFrame, one_hot_calendar: bool) -> tuple[list[str], list[str]]:
    """Build column lists FROM X (not the full table), so the target can never sneak in."""
    cat = [c for c in CALENDAR_COLS if c in X.columns] if one_hot_calendar else []
    num = [c for c in X.columns if c not in cat]
    return num, cat


def build_pipeline(model, X: pd.DataFrame, scale: bool = True, one_hot_calendar: bool = True) -> Pipeline:
    """Imputer (median + 'was missing' flags) -> optional scaler; one-hot day-of-week/month.

    remainder='drop' is safe only because we assert every column of X is in a group.
    """
    num, cat = column_groups(X, one_hot_calendar)
    assert set(num) | set(cat) == set(X.columns), "a column would be silently dropped"
    num_steps = [("impute", SimpleImputer(strategy="median", add_indicator=True))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    transformers = [("num", Pipeline(num_steps), num)]
    if cat:
        transformers.append(("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat))
    pre = ColumnTransformer(transformers, remainder="drop", verbose_feature_names_out=False)
    return Pipeline([("pre", pre), ("model", model)])
