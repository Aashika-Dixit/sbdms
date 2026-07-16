"""
init_db.py
------------------------------------------------------------
Initializes the SQLite database for the Smart Blood Donation
Management System (SBDMS).

Run this ONCE before starting the app for the first time:
    python init_db.py

It will:
  1. Delete any existing database.db (fresh start)
  2. Execute schema.sql to create all tables
  3. Insert a default admin account
       username: admin
       password: admin123
  4. Insert a few sample donor/recipient accounts for demo/testing
------------------------------------------------------------
"""

import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def init_db():
    # Remove old database file if it exists, for a clean re-run
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"[i] Removed existing database at {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Execute the schema (creates tables + seed inventory/hospitals)
    with open(SCHEMA_PATH, "r") as f:
        cursor.executescript(f.read())
    print("[i] Schema executed successfully. Tables created.")

    # Create default admin account
    admin_password_hash = generate_password_hash("admin123")
    cursor.execute(
        "INSERT INTO admin (username, password_hash) VALUES (?, ?)",
        ("admin", admin_password_hash)
    )
    print("[i] Default admin created -> username: admin | password: admin123")

    # Insert a few sample users for quick demo/testing purposes
    sample_users = [
        ("Rahul Sharma", "rahul.donor@example.com", "donor123", "O+", "9876500001", "Indore", "donor", "Available"),
        ("Priya Verma",  "priya.donor@example.com",  "donor123", "A+", "9876500002", "Indore", "donor", "Available"),
        ("Aman Gupta",   "aman.donor@example.com",   "donor123", "B-", "9876500003", "Bhopal", "donor", "Unavailable"),
        ("Sneha Rathore","sneha.recipient@example.com","recip123","O+","9876500004", "Indore", "recipient", "Available"),
    ]

    for name, email, pwd, bg, contact, city, role, avail in sample_users:
        pwd_hash = generate_password_hash(pwd)
        cursor.execute(
            """INSERT INTO users
               (name, email, password_hash, blood_group, contact_number, city, role, availability, is_approved, is_active)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, 1)""",
            (name, email, pwd_hash, bg, contact, city, role, avail)
        )
    print("[i] Sample donor/recipient accounts created (see README for credentials).")

    conn.commit()
    conn.close()
    print("[✓] Database initialization complete: database.db is ready.")


if __name__ == "__main__":
    init_db()
