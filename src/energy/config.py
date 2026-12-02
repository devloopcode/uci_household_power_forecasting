"""Project-wide settings: paths, constants, random seed.

Split date and other data decisions are added in later steps, after we agree on them.
"""
from pathlib import Path

# Paths (everything is relative to the project root, so the code works on any machine)
ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"
FIGURES_DIR = ROOT / "figures"
REPORTS_DIR = ROOT / "reports"

RAW_FILE = DATA_RAW / "household_power_consumption.txt"
INTERIM_FILE = DATA_INTERIM / "minute_clean.parquet"
MINUTE_FINAL_FILE = DATA_INTERIM / "minute_final.parquet"  # after Step 3 (duplicates + frozen run)
FROZEN_MIN_MINUTES = 10  # identical consecutive readings for >= this many minutes = frozen meter
DAILY_FILE = DATA_PROCESSED / "daily.parquet"          # daily table + target (Step 3b)
FEATURES_FILE = DATA_PROCESSED / "features.parquet"    # daily table + features + target (Step 6)
MODEL_FILE = MODELS_DIR / "model.joblib"
METADATA_FILE = MODELS_DIR / "metadata.json"
METRICS_FILE = REPORTS_DIR / "metrics.json"

# Dataset constants
UCI_DATASET_ID = 235
MINUTES_PER_DAY = 1440
MEASUREMENT_COLS = [
    "Global_active_power", "Global_reactive_power", "Voltage", "Global_intensity",
    "Sub_metering_1", "Sub_metering_2", "Sub_metering_3",
]
SUBMETER_COLS = ["Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]

# Reproducibility: use this seed everywhere randomness appears
RANDOM_SEED = 42

# Plots
FIG_DPI = 150

# Step 3b decision (user choice): days with coverage >= 80% are rescaled to 1440 minutes,
# days below 80% get NaN energy (kept in the calendar, never used as a target).
COVERAGE_MIN = 0.80

# Step 4 decision (user choice): train = forecast days up to 2009-12-31, test = 2010.
TRAIN_END = "2009-12-31"   # last calendar day whose data belongs to the training period
TEST_START = "2010-01-01"

TARGET = "target_kWh"      # total energy of the NEXT day (kWh)
CV_SPLITS = 5              # TimeSeriesSplit folds (Step 7)
