import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "password_manager.db")


def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def _connection():
    """Open a connection, commit on success, roll back on error, always close."""
    conn = connect_db()
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def create_database():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    with _connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS passwords(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)


# ---------- Users ----------

def register_user(username, email, password_hash, salt):
    """Returns False if the username or email is already taken."""
    try:
        with _connection() as conn:
            conn.execute(
                "INSERT INTO users(username, email, password_hash, salt) VALUES (?, ?, ?, ?)",
                (username, email, password_hash, salt),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def get_user(username):
    with _connection() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()


# ---------- Password entries (every query is scoped to user_id) ----------

def add_entry(user_id, website, username, enc_password, enc_notes):
    with _connection() as conn:
        conn.execute(
            """INSERT INTO passwords(user_id, website, username, password, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, website, username, enc_password, enc_notes),
        )


def get_entries(user_id, search=""):
    pattern = f"%{search}%"
    with _connection() as conn:
        return conn.execute(
            """SELECT id, website, username FROM passwords
               WHERE user_id = ? AND (website LIKE ? OR username LIKE ?)
               ORDER BY website COLLATE NOCASE""",
            (user_id, pattern, pattern),
        ).fetchall()


def get_entry(user_id, entry_id):
    with _connection() as conn:
        return conn.execute(
            "SELECT * FROM passwords WHERE id = ? AND user_id = ?",
            (entry_id, user_id),
        ).fetchone()


def update_entry(user_id, entry_id, website, username, enc_password, enc_notes):
    with _connection() as conn:
        conn.execute(
            """UPDATE passwords SET website = ?, username = ?, password = ?, notes = ?
               WHERE id = ? AND user_id = ?""",
            (website, username, enc_password, enc_notes, entry_id, user_id),
        )


def delete_entry(user_id, entry_id):
    with _connection() as conn:
        conn.execute(
            "DELETE FROM passwords WHERE id = ? AND user_id = ?",
            (entry_id, user_id),
        )
