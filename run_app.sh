#!/bin/sh
# Start the demo with the project's own Python (.venv), whatever `streamlit` is on your PATH.
cd "$(dirname "$0")" && exec .venv/bin/streamlit run app/streamlit_app.py "$@"
