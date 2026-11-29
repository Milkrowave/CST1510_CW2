import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def ConnectDatabase(path=DB_PATH):
    """Opens the database file, it is created if it does not exist and returns the connection."""
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)