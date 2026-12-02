# CLAUDE.md - rules for this project

Project: forecast tomorrow's household energy use (kWh) from the UCI "Individual household
electric power consumption" dataset (id 235). The user is a beginner preparing for ML internship
interviews: they must understand and be able to explain every step.

## The two most important rules
1. **One step at a time.** Do exactly one step, then STOP. Start the next step only when the user
   says "next step" (or clearly equivalent). Questions or change requests stay on the current step.
2. **No git. Ever.** Never run any git command (init, add, commit, push, branch, checkout, stash,
   reset, rm, ...) or create commits any other way. Writing `.gitignore` as text is fine.
   At the end of each step, list the files created/changed so the user can commit them.

## How each step works
Plan (2-4 sentences) -> Code (logic in `src/energy/`, notebook imports it) -> Run for real
(`jupyter nbconvert --to notebook --execute --inplace`, plus `pytest`) -> Document
(`docs/NN_<step>.md`, glossary, interview_qa, decision_log) -> Step report -> STOP.

Notebook: each part = 2 cells. Markdown (title + step number, What, Why with tiny example,
Interview line) then Code (runnable, short comments, prints key numbers). Plots: same pattern,
saved to `figures/` at dpi=150 with title, axis labels with units, legend if >1 series.

Doc sections: What we did / Why / How / Results / What the results mean / Interview line /
Check yourself (3 questions).

Step report: files created/changed, 3-6 key-number bullets, one "explain it back" question,
"What do you see?" for plots, then "Step N done. Say 'next step' when you're ready."

## Hard rules
- Never invent numbers, column names or file names. Every number comes from code that ran.
  Scores go to `reports/metrics.json` from code, never typed by hand.
- Results too good or too bad -> suspect a bug (leakage, wrong shift, dropped rows) and check.
- **Ask before any decision that changes the data** (dropping days, thresholds, split date):
  show options with row counts + a recommendation, then wait.
- Explain new concepts with a tiny example before using them, then ask the user to explain back.
- Random seeds from `config.py` (`RANDOM_SEED`) everywhere.
- Chronological split only, never random. Test set used once (Step 8).
- Never modify files in `data/raw/`. Don't fill missing values during cleaning.
- Short messages, plain language.
- Practice mode ("let me try"): give Cell 2 as a skeleton with TODOs + hints, review, hints before solutions.

## Environment
- Python venv in `.venv/` (`source .venv/bin/activate`). Package installed editable: `import energy`.
- Jupyter kernel: "energy-forecast (.venv)".
