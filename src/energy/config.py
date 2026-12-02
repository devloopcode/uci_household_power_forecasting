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

# Decided later (Step 4) - left empty on purpose
SPLIT_DATE = None
