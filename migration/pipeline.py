"""BudgetAnalyser — Migration Pipeline

Interactive script that runs the full conversion pipeline:
  1. Locate or ask for the source workbook (.xls / .xlsm)
  2. Export transactions to CSV  (→ Converted/transactions.csv)
  3. Import into SQLite           (→ DB/cashflow.db)
  4. Generate summary statistics  (→ Stats/summary.txt)

Usage:
    python migration/pipeline.py                     # interactive
    python migration/pipeline.py --workbook path.xlsm  # non-interactive
"""

import argparse
import glob
import os
import sys

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from core.config import DATA_DIR, DIR_IN, ensure_dirs


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SUPPORTED_EXTENSIONS = (".xls", ".xlsx", ".xlsm")


def find_workbooks_in(folder):
    """Return a list of workbook files in the given folder."""
    results = []
    if not os.path.isdir(folder):
        return results
    for f in os.listdir(folder):
        if f.lower().endswith(SUPPORTED_EXTENSIONS):
            results.append(os.path.join(folder, f))
    return sorted(results)


def ask_workbook():
    """Interactively ask the user which workbook to process."""
    candidates = find_workbooks_in(DIR_IN)

    if not candidates:
        print(f"\nNo workbook found in {DIR_IN}")
        print("Please place your .xls/.xlsm file in that folder, or provide --workbook path.")
        raise SystemExit(1)

    if len(candidates) == 1:
        choice = candidates[0]
        print(f"\nFound workbook: {os.path.basename(choice)}")
        answer = input("Use this file? [Y/n] ").strip().lower()
        if answer in ("", "y", "yes"):
            return choice
        else:
            print("Aborted.")
            raise SystemExit(0)

    # Multiple candidates
    print(f"\nMultiple workbooks found in {DIR_IN}:\n")
    for i, path in enumerate(candidates, 1):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"  {i}. {os.path.basename(path)}  ({size_mb:.1f} MB)")

    while True:
        answer = input(f"\nSelect workbook [1-{len(candidates)}]: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(candidates):
            return candidates[int(answer) - 1]
        print("Invalid choice, try again.")


# ---------------------------------------------------------------------------
# Pipeline steps
# ---------------------------------------------------------------------------

def step_export_csv(workbook_path):
    """Step 1: Export transactions from workbook to CSV."""
    print("\n" + "=" * 60)
    print("STEP 1 — Export transactions to CSV")
    print("=" * 60)

    from export_csv import main as export_main
    export_main(workbook_path=workbook_path)


def step_import_sqlite():
    """Step 2: Import CSV into SQLite database."""
    print("\n" + "=" * 60)
    print("STEP 2 — Import into SQLite database")
    print("=" * 60)

    from import_sqlite import main as import_main
    import_main()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="BudgetAnalyser — run the full migration pipeline"
    )
    parser.add_argument(
        "--workbook", "-w",
        help="Path to source .xls/.xlsm workbook (default: auto-detect from In/ folder)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  BudgetAnalyser — Migration Pipeline")
    print("=" * 60)
    print(f"\nData directory: {DATA_DIR}")

    ensure_dirs()

    # Resolve workbook
    if args.workbook:
        wb_path = os.path.abspath(args.workbook)
        if not os.path.exists(wb_path):
            print(f"ERROR: Workbook not found at {wb_path}")
            raise SystemExit(1)
        print(f"Workbook: {wb_path}")
    else:
        wb_path = ask_workbook()
        print(f"Workbook: {wb_path}")

    # Run pipeline
    step_export_csv(wb_path)
    step_import_sqlite()

    # Done
    print("\n" + "=" * 60)
    print("  Pipeline complete!")
    print("=" * 60)
    print(f"\n  Transactions CSV : {os.path.join(DATA_DIR, 'Converted', 'transactions.csv')}")
    print(f"  SQLite database  : {os.path.join(DATA_DIR, 'DB', 'cashflow.db')}")
    print(f"  Summary stats    : {os.path.join(DATA_DIR, 'Stats', 'summary.txt')}")
    print()


if __name__ == "__main__":
    main()
