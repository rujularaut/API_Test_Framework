import sqlite3
from datetime import datetime

def init_log_db():
    conn = sqlite3.connect("logs/test_results.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS test_logs (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            test_name TEXT NOT NULL,
            status    TEXT NOT NULL,
            response_time_ms REAL,
            status_code INTEGER,
            message   TEXT,
            run_at    TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def log_result(test_name, status, response_time_ms, status_code, message=""):
    conn = sqlite3.connect("logs/test_results.db")
    conn.execute(
        "INSERT INTO test_logs (test_name, status, response_time_ms, status_code, message, run_at) VALUES (?,?,?,?,?,?)",
        (test_name, status, response_time_ms, status_code, message, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()