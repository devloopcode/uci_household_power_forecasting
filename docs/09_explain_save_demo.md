# 09 - Explain, save, demo

## What we did (plain language)
- Measured which features the model relies on (permutation importance on the test year).
- Wrote `models/metadata.json` next to the saved pipeline and checked that the reloaded model
  predicts identically.
- Built a Streamlit demo and tested that it runs.
- Wrote the README.

## Why
- **Permutation importance** works for any model and is measured in kWh on unseen data. It shows
  *reliance*, not causation, and correlated features share credit (`lag_1` and `roll_mean_7` carry similar information).
- **Metadata** makes the saved pipeline usable later: which columns, which split, which library versions.
  Loading a pipeline with another sklearn version can fail or change results.
- **A tested demo** won't crash in an interview.

## How
| File | What it does |
|---|---|
| `notebooks/09_explain_save_demo.ipynb` | `permutation_importance` (30 repeats, seed 42, MAE), metadata, AppTest run |
| `models/model.joblib` | the full fitted pipeline (preprocessing + Ridge) saved in Step 8: the exact object that was tested |
| `models/metadata.json` | features, settings, split dates, coverage/frozen-run rules, seed, versions, CV/train/test metrics |
| `app/streamlit_app.py` | pick a test-period day -> forecast vs actual for the next day, persistence, last 28 days chart |
| `src/energy/make_dataset.py` | `python -m energy.make_dataset` rebuilds all data files (verified identical to the notebook output) |

## Results (real output)
Permutation importance (increase in test MAE when shuffled, kWh):
- **`roll_mean_7` 0.748**
- `other_lag_1` 0.228
- `lag_1` 0.219
- `lag_7` 0.167
- `roll_mean_28` 0.162
- `target_is_weekend` 0.141
- `target_month` 0.109
- `sub3_lag_1` 0.089
- `target_dow` 0.079
- `coverage_today` 0.069
- `sub1_lag_1` 0.052
- `lag_14` 0.049
- `lag_2` 0.024
- `roll_std_28` 0.020
- `sub2_lag_1` 0.016
- `target_is_holiday` -0.005
- `roll_std_7` **-0.074**

Other checks:
- Reloaded model predicts identically: **True**. Versions: Python 3.13.7, scikit-learn 1.9.1, pandas 3.1.2, numpy 2.5.5, joblib 1.6.0.
- Streamlit AppTest: **0 exceptions**. Example screen: "Forecast for Sat 12 Jun 2010: 28.8 kWh", actual 32.9 kWh, persistence 24.5 kWh.

## What the results mean
- The model leans mostly on the **recent weekly level** (`roll_mean_7`), then on today's total and
  unmetered energy, last week's same weekday and the weekend flag.
- **Holidays add nothing** on the test year. Only 42 holiday target days exist in the whole table, too
  few to learn from.
- `roll_std_7` has a **negative** importance: shuffling it slightly *improves* test MAE. It doesn't
  help on 2010. Removing it now, after seeing the test set, would be tuning on test. It's a candidate
  to drop in a future version, checked with CV.

## Interview line
"Permutation importance on the test year showed the model relies mostly on the 7-day average level,
then today's consumption and the weekend flag. I read that as reliance, not causation, and noted one
feature with negative importance as a candidate to drop through CV, not by looking at test."

## Check yourself
1. Why can permutation importance under-rate `lag_1`?
2. What does a negative permutation importance mean?
3. Why save the whole pipeline and not just the Ridge coefficients?

## Final check (claims vs evidence)
**How often the test set was used:**
- Step 8: once, for the chosen Ridge and the three baselines. Ridge was chosen in Step 7 from CV
  only, and no setting was changed after the test score.
- Step 9: permutation importance on test. It reads the fitted model's reliance and changes nothing.
  Because of that, we did *not* drop `roll_std_7` despite its negative importance.
- Step 10: once more, for the extra MLP experiment, after the final choice. Reported separately.
- RandomForest and HistGradientBoosting were never scored on test.

**README claims checked against `reports/metrics.json`:** every metric in the README results table, the
15.2% gain and the importance values were compared by a script, and all match. The script caught one
rounding error (MLP test RMSE 6.17 -> 6.16), which was fixed.

**Claims removed or softened because the results don't support them:**
- "every physics check failed only within rounding": the power check left up to 21.9 W after allowing
  for rounding. It now says "small inconsistencies (2.4 Wh, 22 W) explained by rounding and averaging".
- "the models are statistically tied": no significance test was run. It now says "within 0.05 kWh,
  inside fold-to-fold variation".
- "only the chosen model was scored on test": the baselines were too. Corrected.
- The dataset authors' names were removed from the license line, because they weren't taken from a source we read.

**Claims to avoid** (in the README or a LinkedIn post):
- "accurate" without the number
- "works for any household" (one house only)
- "the model knows what drives consumption" (importance is reliance, not causation)
- "deep learning improved results" (it did not on test)
- "15% better than the state of the art" (the comparison is only to naive baselines)
