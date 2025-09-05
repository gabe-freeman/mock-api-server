# db_setup.py
import sqlite3

def init_db(db_name="mock_api.db"):
    conn = sqlite3.connect(db_name)
    c = conn.cursor()

    # Table for APIs
    c.execute("""
    CREATE TABLE IF NOT EXISTS apis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        base_url TEXT NOT NULL
    )
    """)

    # Table for endpoints
    c.execute("""
    CREATE TABLE IF NOT EXISTS endpoints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        api_id INTEGER NOT NULL,
        method TEXT NOT NULL,
        path TEXT NOT NULL,
        status INTEGER NOT NULL,
        response TEXT NOT NULL,
        FOREIGN KEY (api_id) REFERENCES apis (id)
    )
    """)

    conn.commit()
    conn.close()
    print("Database initialized!")

if __name__ == "__main__":
    init_db()
