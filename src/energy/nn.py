"""Optional Step 10: a small MLP in PyTorch on the same features."""
from __future__ import annotations

import copy
import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from energy import config


def set_seeds(seed: int = config.RANDOM_SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)


class MLP(nn.Module):
    def __init__(self, n_in: int, hidden=(64, 32), dropout: float = 0.1):
        super().__init__()
        layers, prev = [], n_in
        for h in hidden:
            layers += [nn.Linear(prev, h), nn.ReLU(), nn.Dropout(dropout)]
            prev = h
        layers.append(nn.Linear(prev, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x).squeeze(-1)


def make_loader(X: np.ndarray, y: np.ndarray, batch_size: int, shuffle: bool, seed: int = config.RANDOM_SEED):
    ds = TensorDataset(torch.tensor(X, dtype=torch.float32), torch.tensor(y, dtype=torch.float32))
    g = torch.Generator().manual_seed(seed)
    return DataLoader(ds, batch_size=batch_size, shuffle=shuffle, generator=g)


def run_epoch(model, loader, loss_fn, optimizer=None) -> float:
    """One pass over the loader. Trains if an optimizer is given, otherwise evaluates (no gradients)."""
    training = optimizer is not None
    model.train(training)
    total, n = 0.0, 0
    with torch.set_grad_enabled(training):
        for xb, yb in loader:
            if training:
                optimizer.zero_grad()
            loss = loss_fn(model(xb), yb)
            if training:
                loss.backward()
                optimizer.step()
            total += loss.item() * len(xb)
            n += len(xb)
    return total / n


def fit(model, train_loader, val_loader, y_std: float, max_epochs=500, patience=40, lr=1e-3, weight_decay=1e-4):
    """Train with L1 loss (= MAE on the normalised target); early stopping on validation loss only.

    Returns the best model (weights restored) and a history of train/val MAE in kWh.
    """
    loss_fn = nn.L1Loss()
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=weight_decay)
    best, best_epoch, best_state, wait, hist = np.inf, -1, None, 0, []
    for epoch in range(max_epochs):
        tr = run_epoch(model, train_loader, loss_fn, opt)
        va = run_epoch(model, val_loader, loss_fn)
        hist.append({"epoch": epoch, "train_mae_kWh": tr * y_std, "val_mae_kWh": va * y_std})
        if va < best - 1e-6:
            best, best_epoch, best_state, wait = va, epoch, copy.deepcopy(model.state_dict()), 0
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    return model, hist, best_epoch


@torch.no_grad()
def predict(model, X: np.ndarray) -> np.ndarray:
    model.eval()
    return model(torch.tensor(X, dtype=torch.float32)).numpy()
