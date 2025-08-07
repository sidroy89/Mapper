import sqlite3

conn = sqlite3.connect("mock_schema.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables in DB:", tables)


cursor.execute("PRAGMA table_info(bookings)")
for row in cursor.fetchall():
    print(row)


cursor.execute("SELECT * FROM bookings")
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()
