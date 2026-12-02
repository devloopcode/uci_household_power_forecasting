"""Plot helpers: every figure gets a title, labelled axes (with units) and is saved to figures/ at dpi=150."""
from __future__ import annotations

import matplotlib.pyplot as plt

from energy import config


def save(fig, name: str):
    """Save a figure to figures/<name>.png and return the path."""
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = config.FIGURES_DIR / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=config.FIG_DPI)
    print("Saved", path.relative_to(config.ROOT))
    return path


def new(figsize=(10, 4), **kw):
    return plt.subplots(figsize=figsize, **kw)


# Colors: fixed categorical order (validated default palette), text in neutral inks, never series colors.
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e5e5e5"


def set_style():
    """Recessive grid/axes, thin lines, neutral text."""
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2, "axes.titlecolor": TEXT,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelsize": 10,
        "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": TEXT_2, "ytick.color": TEXT_2, "legend.frameon": False,
        "lines.linewidth": 1.5, "axes.prop_cycle": plt.cycler(color=SERIES),
    })
