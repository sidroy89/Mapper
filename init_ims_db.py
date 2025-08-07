import sqlite3

# Connect to SQLite DB (creates ims_db.sqlite if it doesn't exist)
conn = sqlite3.connect("ims_db.sqlite")
cur = conn.cursor()

# Step 1: Create jobs table
cur.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    job_order_number TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    job_type TEXT NOT NULL
);
""")

# Step 2: Insert mock data
mock_jobs = [
    ("JOB12345", "IMS", "RAIL_OUT"),
    ("JOB67890", "IMS", "FORWARDING")
]

cur.executemany("""
INSERT INTO jobs (job_order_number, tenant_id, job_type)
VALUES (?, ?, ? )
""", mock_jobs)

# Commit and close
conn.commit()
conn.close()

print("ims_db.sqlite created with jobs table and sample data.")
