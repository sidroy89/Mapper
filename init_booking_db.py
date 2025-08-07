import sqlite3

def create_booking_db():
    conn = sqlite3.connect("booking_db.sqlite")
    cursor = conn.cursor()

    # Drop tables if they exist
    cursor.execute("DROP TABLE IF EXISTS bookings2")
    cursor.execute("DROP TABLE IF EXISTS bookings")

    # Create 'bookings' table
    cursor.execute("""
    CREATE TABLE bookings (
        booking_reference_number TEXT PRIMARY KEY,
        booking_type TEXT,
        origin_code TEXT,
        destination_code TEXT,
        status TEXT,
        exporter TEXT,
        importer TEXT,
        supplier TEXT,
        forwarder TEXT
    )
    """)

    # Create 'bookings2' table
    cursor.execute("""
    CREATE TABLE bookings2 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_reference_number TEXT,
        customs_house_agent TEXT,
        pod TEXT,
        consignee TEXT,
        created_by TEXT,
        updated_by TEXT,
        is_upload BOOLEAN,
        booking_date TEXT,
        FOREIGN KEY (booking_reference_number) REFERENCES bookings (booking_reference_number)
    )
    """)

    # Insert mock data into 'bookings'
    bookings_data = [
        ("BK001", "EXPORT", "MUMBAI", "DUBAI", "CONFIRMED", "ABC Exports", "XYZ Imports", "Global Supplier", "Speed Forwarders"),
        ("BK002", "IMPORT", "SHANGHAI", "MUMBAI", "PENDING", "China Exports", "Indian Retailers", "Asia Suppliers", "Ocean Freight"),
        ("BK003", "EXPORT", "DELHI", "HAMBURG", "CANCELLED", "North Traders", "Euro Imports", "Universal Supply", "Fly Freight")
    ]
    cursor.executemany("""
        INSERT INTO bookings (
            booking_reference_number, booking_type, origin_code, destination_code,
            status, exporter, importer, supplier, forwarder
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, bookings_data)

    # Insert mock data into 'bookings2'
    bookings2_data = [
        ("BK001", "ClearCo", "DXB", "Consignee A", "admin", "system", False, "2024-08-01"),
        ("BK002", "FastCH", "BOM", "Consignee B", "user1", "user2", False, "2024-08-03"),
        ("BK003", "EastCH", "HAM", "Consignee C", "ims_user", "ims_user", False, "2024-08-05")
    ]
    cursor.executemany("""
        INSERT INTO bookings2 (
            booking_reference_number, customs_house_agent, pod, consignee,
            created_by, updated_by, is_upload, booking_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, bookings2_data)

    conn.commit()
    conn.close()
    print("✅ booking_db.sqlite created with 'bookings' and 'bookings2' tables and mock data.")

if __name__ == "__main__":
    create_booking_db()
