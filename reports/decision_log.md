# Decision log

Every cleaning / modeling decision, with the reason and the row counts before and after.

| Step | Decision | Reason | Rows before | Rows after |
|------|----------|--------|-------------|------------|
| 0 | Use the project folder as the root (instead of a sub-folder `energy-forecast/`) | `data/raw/household_power_consumption.txt` was already there; no data changed | - | - |
| 1 | Treat both `?` and empty fields as missing (`na_values=['?','']`, `keep_default_na=False`) | Raw text has 25,979 `?` in 6 columns and 25,979 empty fields in `Sub_metering_3`; NaN counts verified equal to marker counts | 2,075,259 | 2,075,259 (no rows removed) |
| 1 | Get raw data from the official zip (not `ucimlrepo`) | Keeps the original text file so missing markers can be inspected; file already present, nothing downloaded | - | - |
