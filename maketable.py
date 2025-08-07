import json
import sqlite3
import os

# File paths
JSON_SCHEMA_PATH = "schemas/master/MockSchemaIMS.json"
SQLITE_DB_PATH = "mock_schema.db"
print("DB will be saved at:", os.path.abspath(SQLITE_DB_PATH))


def flatten_and_store_in_sqlite(json_path, sqlite_path):
    with open(json_path, "r") as f:
        schema = json.load(f)

    rows = []

    def recurse(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(value, dict)  and "dataType" in value and "table" in value and "database" in value:
                    column_name = key  # Use the key name as the column name
                    db_name = value.get("database", "")
                    table_name = value.get("table", "")
                    description = value.get("description", "")
                    data_type = value.get("data_type", "")
                    relationship = json.dumps(value.get("relationship")) if "relationship" in value else None

                    rows.append((db_name, table_name, column_name, description, data_type, relationship))
                else:
                    recurse(value)
        elif isinstance(obj, list):
            for item in obj:
                recurse(item)

    recurse(schema)

    # Connect to SQLite and create table
    conn = sqlite3.connect(sqlite_path)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS column_metadata")

    cursor.execute("""
        CREATE TABLE column_metadata (
            db TEXT,
            table_name TEXT,
            column_name TEXT,
            description TEXT,
            data_type TEXT,
            relationship TEXT
        )
    """)

    cursor.executemany("""
        INSERT INTO column_metadata (db, table_name, column_name, description, data_type, relationship)
        VALUES (?, ?, ?, ?, ?, ?)
    """, rows)

    conn.commit()
    conn.close()
    print(f"✅ {len(rows)} columns inserted into {sqlite_path} (table: column_metadata)")


if __name__ == "__main__":
    flatten_and_store_in_sqlite(JSON_SCHEMA_PATH, SQLITE_DB_PATH)
