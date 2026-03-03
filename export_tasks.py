import sqlite3, pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent
db   = base / "devtime.db"

conn = sqlite3.connect(db)
df = pd.read_sql_query(
    "SELECT id, task_name, start_time, end_time, duration FROM tasks ORDER BY id;",
    conn
)
conn.close()

out = base / "tasks_raw.csv"
df.to_csv(out, index=False)
print(f"Exported {len(df)} rows to: {out}")
