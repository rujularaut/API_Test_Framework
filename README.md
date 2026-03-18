# API Test Automation Framework

A Python-based API test automation framework built with pytest to test the Finance Tracker REST API. Features SQL-based test result logging and automated HTML reporting.

## Tech Stack
- Python, pytest, Requests
- SQLite (test result logging)
- pytest-html (automated reports)

## Project Structure
```
api_test_framework/
├── test_transactions.py   # 15 test cases across 5 categories
├── db_logger.py           # Logs every test result to SQLite
├── conftest.py            # pytest configuration
└── logs/
    ├── test_results.db    # SQLite log of all test runs
    └── report.html        # Auto-generated HTML report
```

## Test Coverage

| Category | Count |
|---|---|
| POST validation (positive + negative) | 5 |
| GET endpoint tests | 2 |
| Summary & balance calculation | 2 |
| DELETE operations | 2 |
| Auto-categorization logic | 3 |
| Response time under 500ms | 1 |
| **Total** | **15** |

## How to Run

Make sure the Finance Tracker backend is running first:
```bash
cd ../finance_tracker/backend
python app.py
```

Then run the tests:
```bash
pytest test_transactions.py -v --html=logs/report.html --self-contained-html
```

## Sample Output
```
15 passed in 3.86s
Generated html report: logs/report.html
```

## Features
- Every test logs name, status, response time, and status code to SQLite
- HTML report auto-generated after every run
- Covers positive tests, negative tests, edge cases, and performance