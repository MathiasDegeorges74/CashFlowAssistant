"""Create SQLite database and import transactions from CSV.

Schema:
  - categories: master category table (slug, name, colour, type, sub_type, label)
  - transactions: one row per bank transaction, FK to categories
  - monthly_balances: optional — stores manual bank statement values (Relevé)

Usage:
    python migration/import_sqlite.py              # default: data/cashflow.db
    python migration/import_sqlite.py --db path.db  # custom path
"""

import argparse
import csv
import os
import sqlite3
import sys

# Allow imports from migration/ and project root
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from export_csv import CATEGORIES
from core.config import TRANSACTIONS_CSV, CASHFLOW_DB, DIR_STATS, ensure_dirs

CSV_PATH = TRANSACTIONS_CSV
DEFAULT_DB = CASHFLOW_DB

SCHEMA = """
-- Categories: the canonical 45-entry lookup table
CREATE TABLE IF NOT EXISTS categories (
    slug        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    colour_hex  TEXT NOT NULL,
    type        TEXT NOT NULL CHECK (type IN ('expense', 'income', 'transfer')),
    sub_type    TEXT CHECK (sub_type IN ('fix', 'variable', 'exceptionnel') OR sub_type IS NULL),
    label       TEXT NOT NULL
);

-- Transactions: one row per bank line from RELEVE CCHQ
CREATE TABLE IF NOT EXISTS transactions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    date          TEXT NOT NULL,             -- ISO 8601 (YYYY-MM-DD)
    description   TEXT NOT NULL,
    method        TEXT,                      -- payment method (first line of description)
    debit         REAL,                      -- original debit amount (positive number)
    credit        REAL,                      -- original credit amount (positive number)
    amount        REAL NOT NULL,             -- net: credit - debit
    colour_hex    TEXT,                      -- legacy colour for traceability
    category_slug TEXT REFERENCES categories(slug)
);

-- Index for common queries
CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_txn_category ON transactions(category_slug);
CREATE INDEX IF NOT EXISTS idx_txn_type ON transactions(category_slug, date);
CREATE INDEX IF NOT EXISTS idx_txn_method ON transactions(method);

-- Monthly balances: manual bank statement snapshots for reconciliation
CREATE TABLE IF NOT EXISTS monthly_balances (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    period_start  TEXT NOT NULL,             -- 8th of month (YYYY-MM-DD)
    period_end    TEXT NOT NULL,             -- 8th of next month
    month_label   TEXT NOT NULL,             -- e.g. 'Avril 2023'
    computed_balance REAL,                   -- calculated from transactions
    reported_balance REAL,                   -- from bank statement (Relevé)
    delta         REAL                       -- computed - reported
);
"""


def parse_args():
    p = argparse.ArgumentParser(description="Import transactions CSV into SQLite")
    p.add_argument("--db", default=DEFAULT_DB, help=f"Database path (default: {DEFAULT_DB})")
    p.add_argument("--csv", default=CSV_PATH, help=f"Transactions CSV (default: {CSV_PATH})")
    return p.parse_args()


def create_schema(conn):
    conn.executescript(SCHEMA)


def seed_categories(conn):
    """Insert all 45 categories from the canonical model."""
    for slug, (name, colour_hex, cat_type, sub_type, label) in CATEGORIES.items():
        conn.execute(
            """INSERT OR REPLACE INTO categories (slug, name, colour_hex, type, sub_type, label)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (slug, name, colour_hex, cat_type, sub_type, label),
        )
    conn.commit()


def import_transactions(conn, csv_path):
    """Read transactions.csv and insert into the transactions table."""
    with open(csv_path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    for row in rows:
        conn.execute(
            """INSERT INTO transactions (date, description, method, debit, credit, amount, colour_hex, category_slug)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                row["date"],
                row["description"],
                row.get("method") or None,
                float(row["debit"]) if row["debit"] else None,
                float(row["credit"]) if row["credit"] else None,
                float(row["amount"]),
                row["colour_hex"] or None,
                row["category_slug"] or None,
            ),
        )
    conn.commit()
    return len(rows)


def print_summary(conn):
    """Print database statistics and export them to Stats/summary.txt."""
    lines = []

    def out(text=""):
        print(text)
        lines.append(text)

    cat_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    txn_count = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    categ_count = conn.execute("SELECT COUNT(*) FROM transactions WHERE category_slug IS NOT NULL").fetchone()[0]

    out(f"\nDatabase summary:")
    out(f"  Categories:   {cat_count}")
    out(f"  Transactions: {txn_count}")
    if txn_count:
        out(f"  Categorized:  {categ_count} ({100*categ_count/txn_count:.1f}%)")

    # Breakdown by type
    out("\nBy type:")
    for row in conn.execute("""
        SELECT COALESCE(c.type, 'uncategorized') as type, COUNT(*) as cnt, SUM(t.amount) as total
        FROM transactions t
        LEFT JOIN categories c ON t.category_slug = c.slug
        GROUP BY c.type
        ORDER BY c.type
    """):
        out(f"  {row[0]:15s}  {row[1]:5d} txns  {row[2]:>12.2f} €")

    # Breakdown by sub_type
    out("\nBy sub_type:")
    for row in conn.execute("""
        SELECT COALESCE(c.sub_type, '—') as sub, COUNT(*) as cnt, SUM(t.amount) as total
        FROM transactions t
        LEFT JOIN categories c ON t.category_slug = c.slug
        GROUP BY c.sub_type
        ORDER BY c.sub_type
    """):
        out(f"  {row[0]:15s}  {row[1]:5d} txns  {row[2]:>12.2f} €")

    # Top 10 categories by absolute spend
    out("\nTop 10 categories by absolute spend:")
    for row in conn.execute("""
        SELECT c.name, c.type, c.sub_type, COUNT(*) as cnt, SUM(t.amount) as total
        FROM transactions t
        JOIN categories c ON t.category_slug = c.slug
        GROUP BY t.category_slug
        ORDER BY ABS(SUM(t.amount)) DESC
        LIMIT 10
    """):
        out(f"  {row[0]:30s}  {row[1]:8s}.{row[2] or '—':12s}  {row[3]:4d} txns  {row[4]:>10.2f} €")

    # Breakdown by method
    out("\nBy payment method:")
    for row in conn.execute("""
        SELECT method, COUNT(*) as cnt, SUM(amount) as total
        FROM transactions
        GROUP BY method
        ORDER BY cnt DESC
    """):
        out(f"  {row[0]:35s}  {row[1]:5d} txns  {row[2]:>12.2f} €")

    # Date range
    dr = conn.execute("SELECT MIN(date), MAX(date) FROM transactions").fetchone()
    out(f"\nDate range: {dr[0]} → {dr[1]}")

    # Write stats to external folder
    stats_path = os.path.join(DIR_STATS, "summary.txt")
    with open(stats_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Stats written to {stats_path}")


def main(db_path=None, csv_path=None):
    ensure_dirs()

    db = db_path or DEFAULT_DB
    csv_file = csv_path or CSV_PATH

    os.makedirs(os.path.dirname(db), exist_ok=True)

    # Remove existing DB to start fresh
    if os.path.exists(db):
        os.remove(db)
        print(f"Removed existing {db}")

    conn = sqlite3.connect(db)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")

    print(f"Creating schema in {db}...")
    create_schema(conn)

    print(f"Seeding {len(CATEGORIES)} categories...")
    seed_categories(conn)

    print(f"Importing transactions from {csv_file}...")
    count = import_transactions(conn, csv_file)
    print(f"Imported {count} transactions.")

    print_summary(conn)

    conn.close()
    print(f"\nDone. Database at: {db}")


if __name__ == "__main__":
    args = parse_args()
    main(db_path=args.db, csv_path=args.csv)
