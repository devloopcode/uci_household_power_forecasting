# Interview Q&A

Likely questions and my answers. Grows every step.

## Step 0 - Setup
**Q: How did you make your project reproducible?**
A: A virtual environment with pinned package versions in `requirements.txt`, one random seed in
`config.py` used everywhere, and all logic in an importable package rather than in notebook cells.

**Q: What exactly are you predicting, and why is it a time-series problem?**
A: Tomorrow's total household energy in kWh, using data up to the end of today. The rows are
ordered in time and tomorrow depends on recent days, so I must split chronologically to avoid
training on the future.
