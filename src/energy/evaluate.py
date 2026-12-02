"""Metrics and test evaluation (Steps 7-8)."""
from __future__ import annotations

import json

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from energy import config


def regression_metrics(y_true, y_pred) -> dict:
    """MAE (kWh), RMSE (kWh), R²."""
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)),
    }


def load_metrics(path=config.METRICS_FILE) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def update_metrics(section: str, values: dict, path=config.METRICS_FILE) -> dict:
    """Write one section of reports/metrics.json (scores only ever come from code)."""
    allm = load_metrics(path)
    allm[section] = values
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(allm, indent=2, default=str))
    return allm
