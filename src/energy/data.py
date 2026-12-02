"""Download and load the raw UCI file. The raw file is never modified."""
from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from energy import config

ZIP_URL = (
    "https://archive.ics.uci.edu/static/public/235/"
    "individual+household+electric+power+consumption.zip"
)
# Markers the raw file may use for "no reading". We check both, we don't assume.
MISSING_MARKERS = ["?", ""]


def download_raw(dest: Path = config.RAW_FILE) -> Path:
    """Download the raw .txt into data/raw/ if it is not there yet. Returns its path.

    We take the official zip (exact original text file). ucimlrepo returns an already-parsed
    DataFrame, which would hide how missing values are written in the file.
    """
    if dest.exists():
        print(f"Raw file already present: {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {ZIP_URL} ...")
    with urllib.request.urlopen(ZIP_URL, timeout=120) as resp:
        data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extract(dest.name, dest.parent)
    print(f"Saved {dest}")
    return dest


def load_raw_as_text(path: Path = config.RAW_FILE) -> pd.DataFrame:
    """Load every column as plain text, nothing converted, so we can see the raw markers."""
    return pd.read_csv(path, sep=";", dtype=str, keep_default_na=False, na_filter=False)


def load_raw(path: Path = config.RAW_FILE) -> pd.DataFrame:
    """Load the raw file: ';' separator, '?' and empty fields -> NaN.

    Date and Time stay as text here (combined into a datetime in Step 2).
    Measurement columns become float.
    """
    return pd.read_csv(
        path,
        sep=";",
        na_values=MISSING_MARKERS,
        keep_default_na=False,  # only our markers count as missing, not words like "NA"
        dtype={"Date": str, "Time": str},
        low_memory=False,
    )
