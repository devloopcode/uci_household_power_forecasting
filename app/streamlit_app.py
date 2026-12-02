"""Demo: pick a day in the 2010 test period, see tomorrow's forecast vs what really happened.

Run:  streamlit run app/streamlit_app.py
Needs: models/model.joblib (Step 8) and data/processed/features.parquet (python -m energy.make_dataset)
"""
import json
import sys
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Household energy forecast", layout="centered")

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"

# The saved model needs this project's packages and versions (.venv), not e.g. Anaconda's Python.
if VENV.exists() and Path(sys.prefix).resolve() != VENV.resolve():
    st.error(
        f"This app is running with the wrong Python: `{sys.executable}`.\n\n"
        "Stop it (Ctrl+C) and start it with the project's environment, from the project folder:\n\n"
        "`.venv/bin/streamlit run app/streamlit_app.py`\n\n"
        "or `source .venv/bin/activate` then `streamlit run app/streamlit_app.py`."
    )
    st.stop()

sys.path.insert(0, str(ROOT / "src"))  # make `import energy` work even without `pip install -e .`

import joblib
import pandas as pd

from energy import config
from energy.features import make_xy
from energy.split import chronological_split



@st.cache_resource
def load_model():
    return joblib.load(config.MODEL_FILE)


@st.cache_data
def load_data():
    feat = pd.read_parquet(config.FEATURES_FILE)
    _, test = chronological_split(feat)
    return feat, test


model = load_model()
feat, test = load_data()
meta = json.loads(config.METADATA_FILE.read_text()) if config.METADATA_FILE.exists() else {}

st.title("Tomorrow's household energy")
st.caption("One house in Sceaux, France. Data: UCI Individual household electric power consumption (CC BY 4.0). "
           f"Model: {meta.get('model_name', type(model.named_steps['model']).__name__)}, trained on data up to {config.TRAIN_END}.")

days = [d.date() for d in test.index]
today = st.select_slider("End of which day? (the model forecasts the next day)", options=days, value=days[len(days) // 2])
today = pd.Timestamp(today)
tomorrow = today + pd.Timedelta(days=1)

X_row, y_row = make_xy(test.loc[[today]])
pred = float(model.predict(X_row)[0])
actual = float(y_row.iloc[0])
persistence = X_row["lag_1"].iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric(f"Forecast for {tomorrow:%a %d %b %Y}", f"{pred:.1f} kWh")
c2.metric("Actual", f"{actual:.1f} kWh", delta=f"{actual - pred:+.1f} kWh vs forecast", delta_color="off")
c3.metric("Persistence (tomorrow = today)", "n/a" if pd.isna(persistence) else f"{persistence:.1f} kWh")

st.subheader("Last 28 days and tomorrow")
hist = feat.loc[today - pd.Timedelta(days=27):today, "energy_kWh"].rename("Actual daily energy (kWh)")
chart = pd.DataFrame({"Actual daily energy (kWh)": pd.concat([hist, pd.Series({tomorrow: actual})]),
                      "Forecast (kWh)": pd.Series({tomorrow: pred})})
st.line_chart(chart, x_label="Date", y_label="Energy (kWh / day)")
st.caption("Gaps = days with less than 80% of minutes recorded (left blank on purpose). "
           f"Test-period MAE of the model: {meta.get('metrics', {}).get('test', {}).get('mae', float('nan')):.2f} kWh.")
