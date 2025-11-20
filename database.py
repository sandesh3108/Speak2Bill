import sqlite3

# Connect to SQLite (creates `bills.db` if not exists)
conn = sqlite3.connect("bill1.db")
cursor = conn.cursor()

# Create bills table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT NOT NULL,
        amount REAL NOT NULL,
        bill_date TEXT NOT NULL,
        status TEXT CHECK(status IN ('Paid', 'Unpaid')) NOT NULL
    )
""")

# Insert sample data into bills table
bills_data = [
    ("ram", 500.00, "2025-01-01", "Paid"),
    ("sham", 1200.50, "2025-01-05", "Unpaid"),
    ("sagar", 350.75, "2025-01-10", "Paid"),
    ("atharv", 999.99, "2025-01-15", "Unpaid"),
    ("emma", 250.00, "2025-01-20", "Paid")
]

cursor.executemany("INSERT INTO bills (customer_name, amount, bill_date, status) VALUES (?, ?, ?, ?)", bills_data)

conn.commit()
conn.close()

print("✅ Bills database created successfully with sample data!")
