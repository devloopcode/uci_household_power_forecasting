"""Baselines, models and TimeSeriesSplit cross-validation (Step 7). Training data only."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit

from energy import config
from energy.evaluate import regression_metrics
from energy.pipeline import build_pipeline


# ------------------------------------------------------------------ baselines
class MeanBaseline(BaseEstimator, RegressorMixin):
    """Always predicts the training-set mean of the target."""
    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)


class LagBaseline(BaseEstimator, RegressorMixin):
    """Predicts the value of one lag column (persistence: lag_1, seasonal naive: lag_7).

    If that lag is missing (low-coverage day), it falls back to the training mean.
    """
    def __init__(self, column: str = "lag_1"):
        self.column = column

    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return X[self.column].fillna(self.mean_).to_numpy()


def baselines() -> dict:
    return {
        "Baseline: training mean": MeanBaseline(),
        "Baseline: persistence (tomorrow = today)": LagBaseline("lag_1"),
        "Baseline: seasonal naive (same weekday last week)": LagBaseline("lag_7"),
    }


# ------------------------------------------------------------------ models + grids
def model_specs(X: pd.DataFrame) -> dict:
    """Pipeline + small hyperparameter grid for each model."""
    seed = config.RANDOM_SEED
    return {
        "Ridge": (
            build_pipeline(Ridge(), X, scale=True, one_hot_calendar=True),
            {"model__alpha": [1.0, 10.0, 100.0, 300.0, 1000.0]},
        ),
        "RandomForest": (
            build_pipeline(RandomForestRegressor(n_estimators=300, random_state=seed, n_jobs=-1),
                           X, scale=False, one_hot_calendar=False),
            {"model__max_depth": [5, 10, None], "model__min_samples_leaf": [5, 20, 50]},
        ),
        "HistGradientBoosting": (
            build_pipeline(HistGradientBoostingRegressor(random_state=seed),
                           X, scale=False, one_hot_calendar=False),
            {"model__learning_rate": [0.01, 0.03, 0.1], "model__max_depth": [3, None],
             "model__min_samples_leaf": [30, 60]},
        ),
    }


def tscv() -> TimeSeriesSplit:
    return TimeSeriesSplit(n_splits=config.CV_SPLITS)


def cv_evaluate(estimator, X: pd.DataFrame, y: pd.Series, cv=None) -> dict:
    """Fit on each expanding training fold, score on the next fold. Returns per-fold and mean metrics."""
    from sklearn.base import clone
    cv = cv or tscv()
    rows = []
    for k, (tr, va) in enumerate(cv.split(X)):
        est = clone(estimator).fit(X.iloc[tr], y.iloc[tr])
        m = regression_metrics(y.iloc[va], est.predict(X.iloc[va]))
        m["fold"] = k
        rows.append(m)
    folds = pd.DataFrame(rows)
    return {
        "cv_mae_mean": float(folds["mae"].mean()), "cv_mae_std": float(folds["mae"].std()),
        "cv_rmse_mean": float(folds["rmse"].mean()), "cv_r2_mean": float(folds["r2"].mean()),
        "folds": folds,
    }


def tune(pipe, grid: dict, X: pd.DataFrame, y: pd.Series) -> GridSearchCV:
    """Small grid search with TimeSeriesSplit, scored by MAE, training data only."""
    gs = GridSearchCV(pipe, grid, cv=tscv(), scoring="neg_mean_absolute_error", n_jobs=-1)
    return gs.fit(X, y)


def build_chosen(name: str, params: dict, X: pd.DataFrame):
    """Rebuild the chosen pipeline with its tuned hyperparameters (unfitted)."""
    pipe, _ = model_specs(X)[name]
    return pipe.set_params(**{f"model__{k}": v for k, v in params.items()})
