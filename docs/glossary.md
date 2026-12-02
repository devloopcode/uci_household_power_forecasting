# Glossary

Plain-language definitions, each with a tiny example. Grows every step.

- **Virtual environment (venv)**: a private folder of Python packages for one project.
  Example: `.venv/` holds pandas 3.1.2 for this project only.
- **Pinned version**: an exact package version in `requirements.txt`. Example: `numpy==2.5.5`.
- **kW vs kWh**: kW is power (how fast energy is used right now); kWh is energy (power x time).
  Example: a 2 kW heater running 30 minutes uses 2 x 0.5 = 1 kWh.
- **Regression**: predicting a number (e.g. 23.4 kWh), not a category.
- **Time series**: data ordered in time, where order matters. Example: minute-by-minute power readings.
- **Chronological split**: train on earlier dates, test on later dates. Example: train 2007-2009, test 2010.
- **Data leakage**: the model gets information during training that it would not have at prediction
  time. Example: shuffling days randomly, so the model trains on Wednesday and is tested on Tuesday.
- **Random seed**: a fixed starting number for randomness so results repeat. Example: `RANDOM_SEED = 42`.
