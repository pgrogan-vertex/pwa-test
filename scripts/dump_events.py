"""Print every row in habits.db's events table. Run locally, or remotely via:
railway ssh --service pleasing-nurturing -- python3 < scripts/dump_events.py
"""
import os
import sqlite3
from pathlib import Path

HABITS_DB = Path(os.environ.get("DATA_DIR", ".")) / "habits.db"

conn = sqlite3.connect(HABITS_DB)
cols = [d[0] for d in conn.execute("SELECT * FROM events").description]
print(f"{HABITS_DB} — columns: {cols}")
for row in conn.execute("SELECT * FROM events ORDER BY recorded_at").fetchall():
    print(tuple(row))
