import sqlite3
import json
from collections import defaultdict
import sys
import os

# Adjust this path to where your generated function lives
sys.path.insert(0, os.path.abspath("generated_functions"))

from generated_functions.generate_sql_queries import get_queries  # This is your generated function

# --- Define fetch_data ---
def fetch_data(database_name, query):
    db_path = f"{database_name}.sqlite"  # Maps 'booking_db' → 'booking_db.sqlite'
    print(f"\nExecuting on {db_path}:\n{query}")
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

# Inject fetch_data globally into the generated function if needed
get_queries.__globals__['fetch_data'] = fetch_data

# --- Load your field mappings ---
with open("output_mappings/booking_db_mapping.json") as f:
    field_mappings = json.load(f)

# --- Run the function ---
if __name__ == "__main__":
    results = get_queries(field_mappings,fetch_data)
    for idx, res in enumerate(results, 1):
        print(f"\nResult {idx}:\n{json.dumps(res, indent=2)}")
