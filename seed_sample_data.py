# seed_sample_data.py
import sqlite3, random, time
from datetime import datetime, timedelta

TASKS = [
    "Bug Fixing", "Code Review", "Feature Development",
    "Unit Testing", "Refactoring", "Documentation"
]

def ts(dt):  # to epoch seconds like your MVP stored
    return dt.timestamp()

now = datetime.now()
rows = []
rng = random.Random(42)

for d in range(14):  # last 2 weeks
    day = now - timedelta(days=d)
    # 2–5 tasks per day
    for _ in range(rng.randint(2,5)):
        task = rng.choice(TASKS)
        start_hour = rng.choice([9, 10, 11, 14, 15, 16, 20])  # typical dev hours
        start_dt = day.replace(hour=start_hour, minute=rng.randint(0,50), second=0, microsecond=0)
        dur_min = rng.randint(10, 120)  # 10 min to 2 hours
        end_dt = start_dt + timedelta(minutes=dur_min)
        rows.append((task, ts(start_dt), ts(end_dt), (end_dt - start_dt).total_seconds()))

conn = sqlite3.connect("devtime.db")
cur = conn.cursor()
cur.executemany(
    "INSERT INTO tasks (task_name, start_time, end_time, duration) VALUES (?,?,?,?)",
    rows
)
conn.commit()
conn.close()
print(f"Inserted {len(rows)} synthetic rows. Backup your DB if you need to revert.")
