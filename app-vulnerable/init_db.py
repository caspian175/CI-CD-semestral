"""Crea la base de datos SQLite (database.db) a partir de schema.sql."""
import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "database.db")
SCHEMA = os.path.join(BASE, "schema.sql")

def main():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    with open(SCHEMA, encoding="utf-8") as f:
        con.executescript(f.read())
    con.commit()
    con.close()
    print(f"Base de datos creada en {DB}")

if __name__ == "__main__":
    main()
