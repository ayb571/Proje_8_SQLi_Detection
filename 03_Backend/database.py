import sqlite3
import json
from datetime import datetime

DATABASE_NAME = "sqli_history.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            is_malicious BOOLEAN NOT NULL,
            confidence REAL NOT NULL,
            severity TEXT NOT NULL,
            suspicious_elements TEXT,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_analysis(query, is_malicious, confidence, severity,
                 suspicious_elements):

    conn = get_connection()

    conn.execute("""
        INSERT INTO analysis_history
        (query, is_malicious, confidence, severity,
         suspicious_elements, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        query,
        is_malicious,
        confidence,
        severity,
        json.dumps(suspicious_elements, ensure_ascii=False),
        datetime.now().isoformat(timespec="seconds")
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM analysis_history
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    history = []

    for row in rows:
        item = dict(row)
        item["suspicious_elements"] = json.loads(
            item["suspicious_elements"] or "[]"
        )
        history.append(item)

    return history


def clear_history():
    conn = get_connection()

    conn.execute("DELETE FROM analysis_history")
    conn.commit()

    conn.execute(
        "DELETE FROM sqlite_sequence WHERE name='analysis_history'"
    )

    conn.commit()
    conn.close()
