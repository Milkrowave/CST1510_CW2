def CreateUserTable(conn):
    """Creates the users table if it does not exist."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    cur.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cur.fetchall()]

    if "otp_secret" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN otp_secret TEXT DEFAULT NULL")

    if "is_2fa" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN is_2fa INTEGER DEFAULT 0")
        
    conn.commit()