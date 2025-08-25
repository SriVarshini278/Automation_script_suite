"""
db_utils.py — SQLite utilities to persist email logs.

Currently not auto-wired (intentional): call `init_db()` during app init,
then call `log_email(...)` from email flow once finalized.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "automation_logs.db"


def init_db() -> None:
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS email_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            subject   TEXT NOT NULL,
            status    TEXT NOT NULL,
            error     TEXT,
            sent_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    con.commit()
    con.close()


def log_email(recipient: str, subject: str, status: str, error: Optional[str] = None) -> None:
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(
        "INSERT INTO email_logs (recipient, subject, status, error) VALUES (?, ?, ?, ?)",
        (recipient, subject, status, error),
    )
    con.commit()
    con.close()
