import bcrypt
import sqlite3


# PASSWORDS


def hash(password):
    """Converts the password into a hash value and returns it"""
    BytePassword = password.encode("utf-8") # converts the password into bytes
    HashedPassword = bcrypt.hashpw(BytePassword, bcrypt.gensalt()) # Turns the password into a hash value and salts it
    return HashedPassword.decode("utf-8")

def CheckPassword(password, HashedPassword):
    """Checks if hash value of password entered matches that of the database and returns true or false"""
    result = bcrypt.checkpw(password.encode("utf-8"), HashedPassword.encode("utf-8")) # function compares entered password's hash with hashed value of existing password and returns true or false
    return result


# SQL DATABASE MANIPULATION


def AddUser(conn, username, HashedPassword, role="user"):
    """Inserts a user and Raises sqlite3.IntegrityError if the username is already taken."""
    cur = conn.cursor() # Creates a database cursor that allows execution of SQL commands and traversal of rows
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, HashedPassword, role),
    ) # execute function executes the SQL command passed
    conn.commit() # Saves the changes made to the database

def EnableTwoFactor(conn, secret, username):
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET otp_secret = ?, is_2fa = ? WHERE username = ?",
        (secret, 1, username),
    )
    conn.commit()

def DisableTwoFactor(conn, username):
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET otp_secret = NULL, is_2fa = 0 WHERE username = ?", (username,)
    )
    conn.commit()


def GetUser(conn, username):
    """selects all the data for a user, or None if data is missing."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,)) # Selects all fields from the row with the corresponding username 
    return cur.fetchone() # fetchone returns the next row in the database as a tuple from the query's result


def GetAllUsers(conn):
    """Selects every user's data from the database."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users") # selects all fields of all rows from the user's table
    return cur.fetchall() # fetchall returns all the rows in the database as a tuple from the query's result


def UpdateRole(conn, username, new_role):
    """Update's a user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username)) # updates the user table entering a value to the role field of the row with the corresponding usernam
    conn.commit()


def DeleteUser(conn, username):
    """Deletes a user from the database."""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,)) # deletes a row with the corresponding username from the users table
    conn.commit()


# REGISTRATION AND LOGIN



def RegisterUser(conn, username, password):
    """Registers a user into the database using the username and password."""
    username = username.strip()
    if username == "," in username: # checks if username contains a comma
        return False, "Username cannot contain a comma."
    if username == "" :  # checks if the username is left blank
        return False, "Username cannot be empty." 
    if len(username) > 16: # Checks if the length of the username is greater than 16
        return False, "Username character limit exceeded."
    if not username.isalnum(): # Checks if username has symbols
        return False, "Username cannot contain symbols"
    if len(username) < 3: # Checks if the length of the username is less than 3
        return False, "Username minimum number of characters not reached"
    if any(char == " " for char in username): # Checks if username has spaces
        return False, "Username cannot contain spaces"
    if len(password) < 8: # checks if the length of the password is less than 8 characters
        return False, "Password must contain at least 8 characters."
    if password.isalnum(): # checks if the password has no symbols
            return False, "Password must contain at least one symbol."
    if not any(char.isupper() for char in password): # checks if the password has uppercases
            return False, "Password must contain at least one uppercase."
    if not any(char.isdigit() for char in password): # checks if the password has numbers
            return False, "Password must contain at least one number."
    try:
        AddUser(conn, username, hash(password)) # checks if the username already exists
    except sqlite3.IntegrityError: # exception occurs if the username is already taken
        return False, "That username is already taken."
    return True, "Success, you can now login."


def login(conn, username, password,):
    """logs a user using by comparing credentials entered against the database"""
    user = GetUser(conn, username.strip())
    if user is not None and CheckPassword(password, user[2].strip()): # checks if user exists and if password for that user has been properly entered
        return True, "Welcome back!"
    return False, "Wrong credentials!"


def MigrateUsersFile(conn, path):
    """Copies the users from users.txt into the database and returns a count of how many were added."""
    if not path.exists(): # checks if the text file's path exists
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if GetUser(conn, name) is None: # checks if user exists in the database
                AddUser(conn, name, password_hash)
                added += 1
    return added