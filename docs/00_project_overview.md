# 00 - Project overview

## The problem
Every evening, predict how much electricity (in kWh) one house will use **tomorrow**,
using only information available up to the end of **today**.

Why it matters: utilities and smart-home systems plan supply, batteries and tariffs a day ahead.

## The dataset
- UCI "Individual household electric power consumption" (id 235), license **CC BY 4.0**.
- One house in Sceaux (near Paris), France, one reading per minute, Dec 2006 to Nov 2010
  (about 2 million rows according to UCI; we verify the real count in Step 1).
- Columns: `Date` (dd/mm/yyyy), `Time` (hh:mm:ss), `Global_active_power` (kW),
  `Global_reactive_power` (kW), `Voltage` (V), `Global_intensity` (A),
  `Sub_metering_1` (kitchen, Wh), `Sub_metering_2` (laundry, Wh),
  `Sub_metering_3` (water heater + air conditioner, Wh).
- Some values are missing (UCI says about 1.25% of rows), written as `?` or as empty fields.
- Our local copy: `data/raw/household_power_consumption.txt` (133.0 MB). Never modified.

## The target
- Daily energy (kWh) = sum over the day of `Global_active_power` (kW) / 60.
  Tiny example: a constant 1.2 kW for one minute = 1.2 / 60 = 0.02 kWh.
  A full day at 1.2 kW = 1440 minutes x 0.02 = 28.8 kWh.
- Target for day *d* = total energy of day *d + 1*.

## Type of problem
Regression (we predict a number) on time-series data. So the train/test split is
**chronological** (past -> train, future -> test), never random. A random split would let the
model "see the future" during training (data leakage).

## Plan
| Step | What |
|------|------|
| 0 | Setup: folders, environment, rules, docs |
| 1 | Load and inspect the raw file (numbers only) |
| 2 | Clean: build datetime, convert types, look at suspicious rows (no filling) |
| 3 | Duplicates: full rows and timestamps; why identical readings are kept |
| 3b | Build the daily table, handle partial/low-coverage days, define the target |
| 4 | Chronological train/test split (test set locked) |
| 5 | EDA on the training set only (plots) |
| 6 | Past-only features + preprocessing pipeline (+ tests) |
| 7 | Baselines first, then Ridge / Random Forest / HistGradientBoosting with TimeSeriesSplit CV |
| 8 | Final evaluation on the test set, once |
| 9 | Explain (permutation importance), save model, Streamlit demo, README |
| 10 | Optional: neural network in PyTorch |

## Ground rules
One step at a time; all numbers come from code that actually ran; decisions that change the
data are agreed first and logged in `reports/decision_log.md`.
