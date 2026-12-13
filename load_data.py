from pathlib import Path

from app_model.db import ConnectDatabase
from app_model.records import CountRecords, LoadData
from app_model.schema import CreateUserTable
from app_model.users import MigrateUsersFile

DATA_FOLDER = Path(__file__).resolve().parent / "DATA"

if __name__ == "__main__":
    conn = ConnectDatabase()
    CreateUserTable(conn)

    csv_file = DATA_FOLDER / "raw.csv"
    if csv_file.exists(): # checks if the csv file path exists
        LoadData(conn, csv_file)
        print(f"Loaded {CountRecords(conn)} rows into the records table.")
    else:
        print("DATA/raw.csv not found - run fetch_data.py first.")

    moved = MigrateUsersFile(conn, DATA_FOLDER / "users.txt") # migrates the user file into the database
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    conn.close() # closes the database connection
