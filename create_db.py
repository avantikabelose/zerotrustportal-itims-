import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS users")

cursor.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT,
    device_id TEXT,
    role TEXT,
    failed_attempts INTEGER DEFAULT 0
)
""")

# Admin User
cursor.execute("""
INSERT INTO users (username, password, device_id, role)
VALUES ('admin', 'admin123', 'DEVICE001', 'admin')
""")

# Normal User
cursor.execute("""
INSERT INTO users (username, password, device_id, role)
VALUES ('user1', 'user123', 'DEVICE002', 'user')
""")

conn.commit()
conn.close()

print("Database Created with Admin and User!")
