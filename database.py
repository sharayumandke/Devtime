import sqlite3

def init_db():
    conn = sqlite3.connect("devtime.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_name TEXT,
            start_time TEXT,
            end_time TEXT,
            duration REAL
        )
    ''')
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized: devtime.db with table 'tasks'")
