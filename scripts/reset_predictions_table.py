import sqlite3

conn = sqlite3.connect("backend/app/database.db")

conn.execute("DROP TABLE IF EXISTS predictions")

conn.execute("""
CREATE TABLE predictions (
    date TEXT PRIMARY KEY,
    probability REAL,
    bias TEXT,
    created_at TEXT
)
""")

conn.commit()
conn.close()

print("✅ predictions table reset with correct schema")
