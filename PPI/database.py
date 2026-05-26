import sqlite3

def connect():
    return sqlite3.connect("notes.db")


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    # користувачі
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        language TEXT DEFAULT 'ua'
    )
    """)

    # нотатки
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER,
        user_id INTEGER,
        text TEXT,
        category TEXT
    )
    """)

    conn.commit()
    conn.close()


def get_or_create_user(tg_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (tg_id,))
    user = cursor.fetchone()

    if user:
        conn.close()
        return user[0]

    cursor.execute("INSERT INTO users (telegram_id) VALUES (?)", (tg_id,))
    conn.commit()

    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_language(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT language FROM users WHERE id = ?", (user_id,))
    lang = cursor.fetchone()[0]

    conn.close()
    return lang


def set_language(user_id, lang):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("UPDATE users SET language = ? WHERE id = ?", (lang, user_id))

    conn.commit()
    conn.close()


def add_note(user_id, text, category="General"):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT MAX(id) FROM notes WHERE user_id = ?", (user_id,))
    max_id = cursor.fetchone()[0]

    new_id = 1 if max_id is None else max_id + 1

    cursor.execute(
        "INSERT INTO notes (id, user_id, text, category) VALUES (?, ?, ?, ?)",
        (new_id, user_id, text, category)
    )

    conn.commit()
    conn.close()


def get_notes(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, text, category FROM notes WHERE user_id = ? ORDER BY id",
        (user_id,)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows


def clear_notes(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM notes WHERE user_id = ?", (user_id,))

    conn.commit()
    conn.close()