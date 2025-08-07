import sqlite3

conn = sqlite3.connect("mock_schema.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM column_metadata LIMIT 10")
rows = cursor.fetchall()

print("Sample rows in DB:")
for row in rows:
    print(row)

# Optional: check column names
cursor.execute("PRAGMA table_info(column_metadata)")
columns = cursor.fetchall()
print("\nColumn headers:")
for col in columns:
    print(col)

conn.close()
