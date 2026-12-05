import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
import random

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


def check_login(username, password):
    conn = connect()
    user = conn.execute(
        "SELECT * FROM User WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    if user and check_password_hash(user["password"], password):
        return user
    return None


def get_pet(owner_id):
    conn = connect()
    pet = conn.execute(
        """
        SELECT Pets.*, Species.name AS species, Species.emoji, Species.xp_multiplier,
               Species.hunger_rate, Species.happiness_rate, Species.energy_rate
        FROM Pets
        JOIN Species ON Pets.species_id = Species.id
        WHERE Pets.owner_id = ?
        """,
        (owner_id,),
    ).fetchone()
    conn.close()
    return pet


def adopt_pet(owner_id, species_id, name):
    conn = connect()
    conn.execute(
        "INSERT INTO Pets (owner_id, species_id, name) VALUES (?, ?, ?)",
        (owner_id, species_id, name),
    )
    conn.commit()
    conn.close()

def update_pet(pet_id, hunger, happiness, energy, xp, level):
    conn = connect()
    conn.execute(
        "UPDATE Pets SET hunger = ?, happiness = ?, energy = ?, xp = ?, level = ? WHERE id = ?",
        (hunger, happiness, energy, xp, level, pet_id),
    )
    conn.commit()
    conn.close()

def add_activity(pet_id, action):
    conn = connect()
    conn.execute("INSERT INTO Activity (pet_id, action) VALUES (?, ?)", (pet_id, action),

    )
    conn.commit()
    conn.close()


def get_recent_activity(pet_id, limit=7 ):
    conn = connect()
    rows = conn.execute(
    """ 
    SELECT action, created_at FROM Activity
    WHERE pet_id = ?
    ORDER BY created_at DESC, id DESC
    LIMIT ?
    """,
    (pet_id, limit),
    ).fetchall()
    conn.close()
    return rows

def get_care_counts(pet_id):
    conn = connect()
    df = pd.read_sql_query(
        """
        SELECT action FROM Activity
        WHERE pet_id = ? AND created_at >= datetime('now', '-7 days')
        """,
        conn,
        params=(pet_id,),

    )
    conn.close()
    counts = df["action"].value_counts()
    return {action: int(counts.get(action, 0)) for action in["Feed", "Play", "Sleep"] }

def adoption_candidates():
    species = get_species() 
    adoptions = []
    for i in range(4):
        adoptions.append(species[random.randrange(len(species))])

    return adoptions
