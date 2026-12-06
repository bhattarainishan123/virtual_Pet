import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "pet.db"

# all the basic table create statements
SQL_User = '''CREATE TABLE IF NOT EXISTS User (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  username        TEXT NOT NULL UNIQUE,
  password        TEXT NOT NULL,
  created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
)'''

SQL_Species = '''CREATE TABLE IF NOT EXISTS Species (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  name    TEXT NOT NULL,
  emoji   TEXT NOT NULL,
  hunger_rate       INTEGER NOT NULL CHECK (hunger_rate >= 0),
  happiness_rate    INTEGER NOT NULL CHECK (happiness_rate >= 0),
  energy_rate       INTEGER NOT NULL CHECK (energy_rate >= 0),
  xp_multiplier     REAL NOT NULL CHECK (xp_multiplier > 0)
)'''

SQL_Pets = '''CREATE TABLE IF NOT EXISTS Pets (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  owner_id      INTEGER NOT NULL,
  species_id    INTEGER NOT NULL,
  name          TEXT NOT NULL,
  hunger        INTEGER NOT NULL DEFAULT 100 CHECK (hunger BETWEEN 0 AND 100),
  happiness     INTEGER NOT NULL DEFAULT 100 CHECK (happiness BETWEEN 0 AND 100),
  energy        INTEGER NOT NULL DEFAULT 100 CHECK (energy BETWEEN 0 AND 100),
  xp            INTEGER NOT NULL DEFAULT 0 CHECK (xp >= 0),
  level         INTEGER NOT NULL DEFAULT 1 CHECK (level >= 1),
  last_updated  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  born_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (owner_id) REFERENCES User(id),
  FOREIGN KEY (species_id) REFERENCES Species(id)
)'''

SQL_Pets_Update_Trigger = '''
CREATE TRIGGER pets_update_timestamp
AFTER UPDATE ON Pets
FOR EACH ROW
WHEN NEW.last_updated = OLD.last_updated
BEGIN
  UPDATE Pets SET last_updated = CURRENT_TIMESTAMP WHERE id = NEW.id;
  END;
  '''


SQL_Activity = '''CREATE TABLE IF NOT EXISTS Activity (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  pet_id      INTEGER NOT NULL,
  action      TEXT NOT NULL CHECK (action IN ('Feed', 'Play', 'Sleep')),
  created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (pet_id) REFERENCES Pets(id) ON DELETE CASCADE
)'''

# all of the pet species with their associated stats + emojis
SPECIES = [
    ("Cat",     "🐱", 2, 1, 1, 1.1),
    ("Dog",     "🐶", 3, 2, 2, 1.2),
    ("Rabbit",  "🐰", 2, 2, 3, 1.0),
    ("Hamster", "🐹", 1, 1, 2, 0.9),
    ("Parrot",  "🦜", 2, 3, 2, 1.1),
    ("Turtle",  "🐢", 1, 1, 1, 0.8),
    ("Fox",     "🦊", 2, 3, 2, 1.2),
    ("Bear",    "🐻", 3, 2, 1, 1.3),
    ("Panda",   "🐼", 2, 3, 1, 1.1),
    ("Lion",    "🦁", 3, 3, 2, 1.4),
    ("Tiger",   "🐯", 3, 2, 3, 1.3),
    ("Monkey",  "🐵", 2, 3, 3, 1.2),
    ("Koala",   "🐨", 1, 2, 1, 0.9),
    ("Penguin", "🐧", 2, 2, 2, 1.0),
    ("Frog",    "🐸", 1, 2, 3, 1.0),
    ("Owl",     "🦉", 1, 3, 2, 1.1),
    ("Elephant","🐘", 3, 2, 1, 1.3),
    ("Giraffe", "🦒", 2, 2, 1, 1.1),
    ("Zebra",   "🦓", 2, 2, 3, 1.1),
    ("Deer",    "🦌", 2, 3, 2, 1.0),
    ("Hedgehog","🦔", 1, 2, 2, 0.9),
    ("Bat",     "🦇", 1, 2, 3, 1.0),
    ("Dolphin", "🐬", 2, 3, 3, 1.2),
    ("Whale",   "🐳", 3, 2, 1, 1.3),
    ("Octopus", "🐙", 2, 3, 2, 1.2),
    ("Crab",    "🦀", 1, 2, 2, 0.9),
    ("Lizard",  "🦎", 1, 1, 3, 1.0),
    ("Snake",   "🐍", 1, 2, 2, 1.0),
    ("Unicorn", "🦄", 2, 3, 3, 0.5),
    ("Dragon",  "🐉", 3, 3, 3, 0.4),
    ("Phoenix", "🐦‍🔥", 2, 3, 3, 0.5)
]

def main():
    DB_PATH.parent.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    # drop tables
    for table in ["Activity", "Pets", "User", "Species"]:
    	conn.execute(f"DROP TABLE IF EXISTS {table}")

    # create all the tables
    conn.execute(SQL_User)
    conn.execute(SQL_Species)
    conn.execute(SQL_Pets)
    conn.execute(SQL_Activity)
    conn.execute(SQL_Pets_Update_Trigger)

    # add the species to the species table
    conn.executemany(
        "INSERT INTO Species (name, emoji, hunger_rate, happiness_rate, energy_rate, xp_multiplier)"
        "VALUES (?, ?, ?, ?, ?, ?)",
        SPECIES,
    )

    # commit and close everything
    conn.commit()
    conn.close()
    print(f"Database created at {DB_PATH}")
    print(f"Added {len(SPECIES)} species.")

if __name__ == "__main__":
    main()
