import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "app" / "database" / "rdrs.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Creates the table only if it doesn't exist yet
cur.execute("""
CREATE TABLE IF NOT EXISTS file_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT,
    file_path TEXT,
    event_type TEXT,
    entropy REAL,
    timestamp TEXT
)
""")

now = datetime.now()
sample_events = [
    ("report_2026.docx", "C:/Users/test/Documents/report_2026.docx", "MODIFIED", 4.12, (now - timedelta(minutes=25)).isoformat()),
    ("budget.xlsx", "C:/Users/test/Documents/budget.xlsx", "CREATED", 3.85, (now - timedelta(minutes=22)).isoformat()),
    ("notes.txt", "C:/Users/test/Desktop/notes.txt", "MODIFIED", 3.21, (now - timedelta(minutes=18)).isoformat()),
    ("invoice_01.pdf.locked", "C:/Users/test/Documents/invoice_01.pdf.locked", "MODIFIED", 7.89, (now - timedelta(minutes=10)).isoformat()),
    ("photo_backup.jpg.enc", "C:/Users/test/Pictures/photo_backup.jpg.enc", "MODIFIED", 7.94, (now - timedelta(minutes=8)).isoformat()),
    ("database_dump.sql.locked", "C:/Users/test/Data/database_dump.sql.locked", "CREATED", 7.98, (now - timedelta(minutes=5)).isoformat()),
    ("README_DECRYPT.txt", "C:/Users/test/Desktop/README_DECRYPT.txt", "CREATED", 4.05, (now - timedelta(minutes=4)).isoformat()),
    ("archive.zip.crypt", "C:/Users/test/Downloads/archive.zip.crypt", "MODIFIED", 7.62, (now - timedelta(minutes=2)).isoformat()),
]

# Match only the columns that exist in your table
cur.execute("PRAGMA table_info(file_events)")
existing_cols = {row[1] for row in cur.fetchall()}

target_cols = ["file_name", "file_path", "event_type", "entropy", "timestamp"]
cols_to_use = [c for c in target_cols if c in existing_cols]
col_indices = [target_cols.index(c) for c in cols_to_use]

placeholders = ", ".join(["?"] * len(cols_to_use))
col_names = ", ".join(cols_to_use)

rows = [tuple(event[i] for i in col_indices) for event in sample_events]
cur.executemany(f"INSERT INTO file_events ({col_names}) VALUES ({placeholders})", rows)

conn.commit()
conn.close()
print(f"Inserted {len(rows)} security events into {DB_PATH}")