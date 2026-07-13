"""
Database Initialization Script
Creates SQLite schemas and migrates existing CSV data into the relational database.
"""

import sqlite3
import pandas as pd
import os

DB_PATH = 'database/waha_saas.db'
CSV_PATH = 'database/stok.csv'

def init_database() -> None:
    """Initialize SQLite database, create schemas, and migrate CSV data."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomor_pengirim TEXT NOT NULL,
            role TEXT NOT NULL,
            pesan TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_nomor ON chat_sessions(nomor_pengirim)')
    print("Table 'chat_sessions' initialized successfully.")

    if os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH)
            df.to_sql('inventory', conn, if_exists='replace', index=False)
            print(f"Data from {CSV_PATH} migrated successfully to 'inventory' table.")
        except Exception as e:
            print(f"Failed to migrate CSV data: {e}")
    else:
        print(f"Warning: {CSV_PATH} not found. 'inventory' table not populated.")

    conn.commit()
    conn.close()
    print("Database setup completed.")

if __name__ == '__main__':
    init_database()