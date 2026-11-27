import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).parent / "database" / "pet.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_species():
    conn = connect()
    rows = conn.execute("SELECT * FROM Species ORDER BY id").fetchall()
    conn.close()
    return rows

def create_user(username, password):
    conn = connect()
    try:
        cursor = conn.execute(
            "INSERT INTO User (username, password) VALUES (?, ?)",
            (username, generate_password_hash(password)),

        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()