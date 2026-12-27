import os
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "rdrs.db"


def create_table():
    """Create the file_events table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS file_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT,
                file_path TEXT,
                event_type TEXT,
                entropy REAL,
                timestamp TEXT
            )
        """)
    conn.close()


def log_event(file_path, event_type, entropy=None):
    """Save one file event. Entropy is empty for deletes and renames."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO file_events (file_name, file_path, event_type, entropy, timestamp) "
            "VALUES (?, ?, ?, ?, ?)",
            (os.path.basename(file_path), file_path, event_type, entropy,
             datetime.now().isoformat()),
        )
    conn.close()
