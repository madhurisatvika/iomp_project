import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

# ===== AUTHORIZED DEVICES TABLE =====
c.execute("""
CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id TEXT UNIQUE
)
""")

# ===== REQUESTS TABLE (ADMIN APPROVAL SYSTEM) =====
c.execute("""
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_name TEXT,
    device_id TEXT,
    status TEXT CHECK(status IN ('PENDING', 'APPROVED', 'REJECTED')) DEFAULT 'PENDING',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("✅ Database + Tables created successfully!")