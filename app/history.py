import sqlite3

DB_NAME = "history.db"


def create_table():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            company TEXT,

            risk_level TEXT,

            confidence TEXT,

            probability REAL,

            recommendation TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    conn.close()

def save_prediction(result):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions
        (company, risk_level, confidence, probability, recommendation)
        VALUES (?, ?, ?, ?, ?)
    """, (
        result["company_name"],
        result["risk_level"],
        result["confidence"],
        result["fraud_probability"],
        result["recommendation"]
    ))

    conn.commit()

    conn.close()

def get_history():

    conn = sqlite3.connect(DB_NAME)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY created_at DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]