import sqlite3

DB_FILE = "feedback.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            label TEXT NOT NULL,
            score INTEGER NOT NULL,
            theme TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def save_feedback(text: str, label: str, score: int, theme: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO feedback (text, label, score, theme) VALUES (?, ?, ?, ?)",
        (text, label, score, theme),
    )
    conn.commit()
    conn.close()


def load_history():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT text, label, score, theme FROM feedback ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows
