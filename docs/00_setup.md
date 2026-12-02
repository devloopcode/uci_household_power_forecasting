# 00 - Setup

## What we did (plain language)
Created the project folders, a Python virtual environment with pinned package versions,
a `.gitignore`, and the rules file `CLAUDE.md`.

## Why
- **Virtual environment**: each project gets its own packages, so updating pandas for another
  project can't break this one. Tiny example: project A needs pandas 2.x, project B needs 3.x;
  without venvs only one can be installed.
- **Pinned versions** (`pandas==3.1.2`, not just `pandas`): anyone re-installing gets the same
  results. Without pins, a new version might change a default and silently change your scores.
- **`.gitignore`**: keeps the 133.0 MB data file, the venv and caches out of the repo.
- **Logic in `src/energy/`, notebooks only display**: the code can be imported, reused by the app,
  and tested with pytest.

## How
| File | Role |
|------|------|
| `requirements.txt` | pinned package versions |
| `pyproject.toml` | makes `src/energy` an installable package (`import energy`) + pytest settings |
| `src/energy/config.py` | paths, `RANDOM_SEED = 42`, `MINUTES_PER_DAY = 1440`, `FIG_DPI = 150` |
| `src/energy/*.py` | empty modules, filled step by step |
| `CLAUDE.md` | short version of the project rules |
| `.gitignore` | ignores `data/`, `models/*.joblib`, `.venv/`, caches |

### Install from scratch (macOS / Linux)
```bash
cd "UCI Energy Consumption"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .                      # makes `import energy` work everywhere
python -m ipykernel install --user --name energy-forecast --display-name "energy-forecast (.venv)"
```

### Run things
```bash
python -m energy.make_dataset                                        # rebuild all data files from raw (Steps 1-6)
jupyter lab                                                          # open notebooks 01 ... 10
jupyter nbconvert --to notebook --execute --inplace notebooks/01_load_inspect.ipynb
pytest                                                               # 10 tests (split + feature leakage)
streamlit run app/streamlit_app.py                                   # demo (Step 9; needs models/model.joblib from notebook 08)
```
> **Use the project's Python.** If Anaconda is installed, a plain `streamlit` / `jupyter` / `pytest` may run Anaconda's copy,
> which doesn't have this project's packages (`ModuleNotFoundError: No module named 'energy'`). Run `source .venv/bin/activate` first
> (check with `which streamlit`: it should end in `.venv/bin/streamlit`), or call it directly: `.venv/bin/streamlit run app/streamlit_app.py`.

`torch==2.15.0` is in `requirements.txt` only for the optional Step 10 notebook.

### Data
The raw file goes in `data/raw/household_power_consumption.txt`. It is already present.
`energy.data.download_raw()` downloads it from the official UCI zip if it is missing.

## Results (real output)
```
Python 3.13.7
pandas==3.1.2       numpy==2.5.5        scikit-learn==1.9.1   matplotlib==3.11.2
seaborn==0.13.2     jupyter==1.1.1      nbconvert==7.17.2     ipykernel==7.4.0
pyarrow==26.0.1     streamlit==1.68.0   pytest==9.2.0         joblib==1.6.0
holidays==0.110     ucimlrepo==0.0.7
import OK, root = UCI Energy Consumption | raw file exists: True | seed = 42
```

## What the results mean
The environment works, the `energy` package imports from anywhere, and the raw data file is
found by `config.RAW_FILE`.

## Interview line
"I isolated the project in a virtual environment with pinned versions and kept all logic in an
importable package, so results are reproducible and the code is testable."

## Check yourself
1. Why pin `pandas==3.1.2` instead of writing just `pandas`?
2. Why is `data/` in `.gitignore`, and how would someone else get the data?
3. Why put functions in `src/energy/` instead of writing everything in notebooks?
