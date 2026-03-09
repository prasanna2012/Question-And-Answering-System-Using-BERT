import sqlite3

conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

def create_history_table():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        username TEXT,
        question TEXT,
        answer TEXT
    )
    """)
    conn.commit()

def save_history(username, question, answer):
    cursor.execute(
        "INSERT INTO history VALUES (?, ?, ?)",
        (username, question, answer)
    )
    conn.commit()

def get_history(username):
    cursor.execute(
        "SELECT question, answer FROM history WHERE username=?",
        (username,)
    )
    return cursor.fetchall()
