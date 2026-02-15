# BudgetAnalyser

Automatically categorize your transactions, track income and expenses, detect anomalies, and visualize trends with smart dashboards to simplify personal finance management.

## Architecture

- **Core logic** — Python: categorization engine, rules, recurrence detection, anomaly detection, aggregation
- **Database** — SQLite: raw transactions, categorizations, rules, computed aggregates
- **Bindings** — Local HTTP API (Flask) connecting core logic to UI
- **UI** — Web-based HTML/CSS/JS, running locally in browser: transaction validation, dashboards

## Data Privacy

All personal/financial data is stored **outside the repo** in `%LOCALAPPDATA%\BudgetAnalyser\`  
(override via `BUDGET_ANALYSER_DATA_DIR` env var). Sub-folders:

| Folder       | Purpose                                 |
|--------------|-----------------------------------------|
| `In/`        | Source files (legacy workbook, exports)  |
| `Converted/` | Generated CSV exports                   |
| `DB/`        | SQLite databases                        |
| `Stats/`     | Summary statistics                      |

## Project Structure

```
BudgetAnalyser/
├── core/              # Core logic (categorization, rules, anomaly detection, aggregation)
├── db/                # Database access layer (SQLite models, migrations)
├── api/               # HTTP API endpoints (Flask bindings)
├── ui/                # Web frontend (HTML/CSS/JS)
├── migration/         # Scripts for importing historical Excel data
├── tests/             # Unit and integration tests
├── requirements.txt
├── dev-requirements.txt
└── README.md
```

## Getting Started

1. Create a Python virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Install dev dependencies (for testing):
   ```
   pip install -r dev-requirements.txt
   ```

## Usage

1. Place your bank workbook (`.xls`/`.xlsm`) in `%LOCALAPPDATA%\BudgetAnalyser\In\`
2. Run the migration pipeline:
   ```
   python migration/pipeline.py
   ```
   Or specify the workbook directly:
   ```
   python migration/pipeline.py --workbook path/to/workbook.xlsm
   ```
3. Outputs are written to `%LOCALAPPDATA%\BudgetAnalyser\`:
   - `Converted/transactions.csv`
   - `DB/cashflow.db`
   - `Stats/summary.txt`

## License

Proprietary — All rights reserved.
