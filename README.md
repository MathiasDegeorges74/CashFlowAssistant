# CashFlowAssistant

Automatically categorize your transactions, track income and expenses, detect anomalies, and visualize trends with smart dashboards to simplify personal finance management.

## Architecture

- **Core logic** — Python: categorization engine, rules, recurrence detection, anomaly detection, aggregation
- **Database** — SQLite: raw transactions, categorizations, rules, computed aggregates
- **Bindings** — Local HTTP API (Flask) connecting core logic to UI
- **UI** — Web-based HTML/CSS/JS, running locally in browser: transaction validation, dashboards

## Project Structure

```
CashFlowAssistant/
├── core/              # Core logic (categorization, rules, anomaly detection, aggregation)
├── db/                # Database access layer (SQLite models, migrations)
├── api/               # HTTP API endpoints (Flask bindings)
├── ui/                # Web frontend (HTML/CSS/JS)
├── migration/         # Scripts for importing historical Excel data
├── tests/             # Unit and integration tests
├── data/              # Sample/test data (CSV, Excel)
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

1. Import bank transactions (CSV/Excel) via the migration or import scripts
2. Run the API server locally
3. Open the web UI in your browser to validate categorizations and view dashboards

## License

Proprietary — All rights reserved.
