"""Centralized configuration — keeps personal data paths out of the repo.

Data directory resolution (first match wins):
  1. BUDGET_ANALYSER_DATA_DIR environment variable
  2. %LOCALAPPDATA%/BudgetAnalyser   (Windows)
     ~/.local/share/BudgetAnalyser   (Linux/macOS fallback)

Sub-folders created on first use:
  In/         — source files (legacy workbook, bank exports)
  Converted/  — generated CSV exports
  DB/         — SQLite databases
  Stats/      — aggregate statistics (counts, breakdowns)
"""

import os

# ---------------------------------------------------------------------------
# Data directory
# ---------------------------------------------------------------------------

_LOCALAPPDATA = os.environ.get(
    "LOCALAPPDATA",
    os.path.join(os.path.expanduser("~"), ".local", "share"),
)

_DEFAULT_DATA_DIR = os.path.join(_LOCALAPPDATA, "BudgetAnalyser")

DATA_DIR = os.environ.get("BUDGET_ANALYSER_DATA_DIR", _DEFAULT_DATA_DIR)

# Sub-folders
DIR_IN        = os.path.join(DATA_DIR, "In")
DIR_CONVERTED = os.path.join(DATA_DIR, "Converted")
DIR_DB        = os.path.join(DATA_DIR, "DB")
DIR_STATS     = os.path.join(DATA_DIR, "Stats")

# Commonly used file paths
TRANSACTIONS_CSV = os.path.join(DIR_CONVERTED, "transactions.csv")
CASHFLOW_DB = os.path.join(DIR_DB, "cashflow.db")


def ensure_dirs():
    """Create all data sub-folders if they don't exist."""
    for d in (DIR_IN, DIR_CONVERTED, DIR_DB, DIR_STATS):
        os.makedirs(d, exist_ok=True)


# Project root (repo directory)
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
