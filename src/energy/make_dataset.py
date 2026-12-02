"""Rebuild every derived data file from the raw file in one command:

    python -m energy.make_dataset

raw .txt -> minute_clean.parquet (Step 2) -> minute_final.parquet (Step 3) -> daily.parquet (Step 3b) -> features.parquet (Step 6)
"""
from energy import config
from energy.aggregate import build_daily
from energy.clean import build_datetime, drop_true_duplicates, frozen_runs, mask_runs, save_interim, to_float
from energy.data import download_raw, load_raw
from energy.features import add_features


def main():
    download_raw()
    minute = to_float(build_datetime(load_raw()))
    save_interim(minute)
    minute = drop_true_duplicates(minute)
    minute = mask_runs(minute, frozen_runs(minute))
    minute.to_parquet(config.MINUTE_FINAL_FILE)
    daily = build_daily(minute)
    daily.to_parquet(config.DAILY_FILE)
    feat = add_features(daily)
    feat.to_parquet(config.FEATURES_FILE)
    print(f"minute rows {len(minute):,} | daily rows {len(daily)} | features {feat.shape}")


if __name__ == "__main__":
    main()
