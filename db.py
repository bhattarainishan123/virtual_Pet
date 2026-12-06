import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
import random

DB_PATH = Path(__file__).parent / "database" / "pet.db"

def connect():
    # returns a database connection
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_species():
    # returns all the rows from the species table
    conn = connect()
    rows = conn.execute("SELECT * FROM Species ORDER BY id").fetchall()
    conn.close()
    return rows

def create_user(username, password):
    # tries to add a new user to the users table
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
    # checks if inputted login credentials match the database
    conn = connect()
    user = conn.execute(
        "SELECT * FROM User WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    if user and check_password_hash(user["password"], password):
        return user
    return None


def get_pet(owner_id):
    # get the pet that pertains to a specific owner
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
    # inserts into the pets table adoption data for a pet
    conn = connect()
    conn.execute(
        "INSERT INTO Pets (owner_id, species_id, name) VALUES (?, ?, ?)",
        (owner_id, species_id, name),
    )
    conn.commit()
    conn.close()

def update_pet(pet_id, hunger, happiness, energy, xp, level):
    # updates a pet with new stats
    conn = connect()
    conn.execute(
        "UPDATE Pets SET hunger = ?, happiness = ?, energy = ?, xp = ?, level = ? WHERE id = ?",
        (hunger, happiness, energy, xp, level, pet_id),
    )
    conn.commit()
    conn.close()

def add_activity(pet_id, action):
    # add user actions with a pet to the activity table
    conn = connect()
    conn.execute("INSERT INTO Activity (pet_id, action) VALUES (?, ?)", (pet_id, action),

    )
    conn.commit()
    conn.close()


def get_recent_activity(pet_id, limit=7):
    # returns past pet activities up to a certain number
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
    # returns all pet activities in the past week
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
    # pick 4 random species from the species table to pass to adoption page
    species = get_species() 
    adoptions = []
    for i in range(4):
        adoptions.append(species[random.randrange(len(species))])

    return adoptions
