# 10 - Optional: neural network in PyTorch

## What we did (plain language)
We trained a small neural network (an MLP) on the same features. We split the training period again
by time: 80% NN-train, last 20% validation for early stopping. We compared it with Ridge and
persistence, then scored it once on the test year.

## Why
- **Validation = the end of train**: early stopping needs a "future" block that isn't the test set.
- **Normalisation fitted on NN-train only** (inputs and target). Using validation or test statistics
  would leak how high or low those periods are.
- **Shuffle only the training loader.** Shuffling inside an epoch is fine for training; validation
  and test order doesn't matter, but they must never be mixed into training.
- **Sanity checks first.** If the network can't overfit 16 samples, the loop is broken.
  Example: a missing `zero_grad()` makes gradients pile up.
- **`model.train()` / `model.eval()` + `torch.no_grad()`**: dropout on for training, off for
  evaluation; no gradients during evaluation.

## How
| File / function | What it does |
|---|---|
| `src/energy/nn.py` `set_seeds()` | Python/NumPy/torch seeds + deterministic algorithms |
| `nn.py` `MLP` | inputs -> 64 -> 32 -> 1, ReLU, dropout 0.1 |
| `nn.py` `run_epoch()` | `train()` + `zero_grad` / `backward` / `step`, or `eval()` + no gradients |
| `nn.py` `fit()` | Adam (lr 1e-3, weight decay 1e-4), L1 loss, early stopping (patience 40) on validation, restores best weights |
| `notebooks/10_pytorch_mlp.ipynb` | split, preprocessing, sanity checks, training, loss plot, comparison, one test evaluation |

## Results (real output, `reports/metrics.json` -> `step10_mlp`)
- **Split:**
  - NN-train 881 rows (2006-12-17 -> 2009-05-19)
  - validation 221 rows (2009-05-20 -> 2009-12-30)
  - test 315 rows
- **Inputs:** 46 after preprocessing. Target normalised with mean 27.07, std 10.79 kWh.
- **Sanity checks:**
  - device cpu; batch X (32, 46), y (32,)
  - overfitting 16 samples: L1 loss 1.493 -> **0.0248** (0.267 kWh)
- **Training:** 57 epochs, **best epoch 16**. Validation MAE 3.693 kWh at that epoch, NN-train MAE 4.771 kWh (dropout on). Figure: `figures/10_mlp_loss_curves.png`.

| Validation block (same data for all) | MAE | RMSE | R² |
|---|---|---|---|
| **MLP** | **3.693** | 4.864 | 0.661 |
| Ridge (alpha = 100, fitted on NN-train) | 3.918 | 5.160 | 0.618 |
| Persistence | 5.528 | 7.206 | 0.255 |

| Test year 2010 | MAE | RMSE | R² |
|---|---|---|---|
| **Ridge (Step 8)** | **4.347** | 5.868 | 0.474 |
| MLP (Step 10) | 4.478 | 6.165 | 0.419 |
| Persistence | 5.125 | 7.061 | 0.238 |

## What the results mean
- The MLP beat Ridge on validation but **lost on the test year** (4.48 vs 4.35 kWh). Both beat persistence.
- Validation MAE was best at epoch 16, then slowly rose while the training loss kept falling: the net
  started fitting noise. Early stopping kept the epoch-16 weights.
- Validation MAE is below the training MAE partly because dropout is on during training and partly
  because mid/late 2009 was an easier period.
- **Fairness caveat:** the MLP saw only 881 training rows; Ridge in Step 8 used all 1,102.
- **Test-set use:** this is a second look at the test set with a new model. Ridge was already chosen
  in Step 7, and nothing was changed after this evaluation. Still, Step 10 is reported as an extra
  experiment, not as the project result.

## Interview line
"A small MLP with early stopping beat Ridge on the validation block but not on the test year. With
about a thousand training days, the regularised linear model was as good and much simpler, so I kept it."

## Check yourself
1. Why does the validation block come from the end of the training period?
2. What does overfitting 16 samples prove, and what doesn't it prove?
3. Why do `model.eval()` and `torch.no_grad()` both matter during validation?
