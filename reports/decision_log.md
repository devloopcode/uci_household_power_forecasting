# Decision log

Every cleaning / modeling decision, with the reason and the row counts before and after.

| Step | Decision | Reason | Rows before | Rows after |
|------|----------|--------|-------------|------------|
| 0 | Use the project folder as the root (instead of a sub-folder `energy-forecast/`) | `data/raw/household_power_consumption.txt` was already there; no data changed | - | - |
| 1 | Treat both `?` and empty fields as missing (`na_values=['?','']`, `keep_default_na=False`) | Raw text has 25,979 `?` in 6 columns and 25,979 empty fields in `Sub_metering_3`; NaN counts verified equal to marker counts | 2,075,259 | 2,075,259 (no rows removed) |
| 1 | Get raw data from the official zip (not `ucimlrepo`) | Keeps the original text file so missing markers can be inspected; file already present, nothing downloaded | - | - |
| 2 | Combine Date + Time into a datetime index with explicit format `%d/%m/%Y %H:%M:%S`, `errors="raise"`; sort | Avoid day/month confusion; fail loudly on bad dates (0 NaT) | 2,075,259 | 2,075,259 |
| 2 | Keep the 1,050 minutes where sub-meters > total (only 10 exceed the 1.5 Wh rounding limit, max 2.40 Wh) | Explained by whole-Wh rounding of sub-meters; not real errors | 2,075,259 | 2,075,259 |
| 2 | Keep the 199,604 minutes where P > V x (I + 0.1) / 1000 (max excess 21.9 W) | Small vs readings; explained by 0.2 A rounding of intensity and per-minute averaging | 2,075,259 | 2,075,259 |
| 2 | Do NOT fill missing values; save `data/interim/minute_clean.parquet` with 25,979 NaN per column | 24,647 of 25,979 missing minutes are in 6 multi-day blocks; decide at day level in Step 3b | 2,075,259 | 2,075,259 |
