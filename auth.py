import bcrypt
from pathlib import Path

UsersFile = Path(__file__).parent / "DATA" / "users.txt"

# FUNCTIONS

def hash(password):
    """Converts the password into a hash value and returns it"""
    BytePassword = password.encode("utf-8") # converts the password into bytes
    HashedPassword = bcrypt.hashpw(BytePassword, bcrypt.gensalt()) # Turns the password into a hash value and salts it
    return HashedPassword.decode("utf-8") 


def CheckPassword(password, HashedPassword):
    """Checks if hash value of password entered matches that of the database and returns true or false"""
    result = bcrypt.checkpw(password.encode("utf-8"), HashedPassword.encode("utf-8"))
    return result

def UserExists(username, path = UsersFile):
    """Checks if the username is already in the database, returns true or false."""
    if not path.exists(): # Checks if the user's file exists
        return False
    with open(path, "r") as f:
        for line in f:
            StoredUser,_ = line.strip().split(",", 1) # stores the username part of the file line into a variable and the hashed password is discarded into an unused variable
            if StoredUser.lower() == username.lower(): # checks if the username exists by comparing the 
                return True
            else:
                return False


def RegisterUser(username, password, path = UsersFile):
    """Registers a user into the database using the username and password."""
    username = username.strip()
    if username == "," in username: # checks if username contains a comma
        return False, "Username cannot contain a comma."
    if username == "" :  # checks if the username is left blank
        return False, "Username cannot be empty."
    if any(char == " " for char in username):
        return False, "Username cannot contain spaces"
    if len(password) < 8: # checks if the length of the password is less than 8 characters
        return False, "Password must contain at least 8 characters."
    if password.isalnum(): # checks if the password has symbols
            return False, "Password must contain at least one symbol."
    if not any(char.isupper() for char in password): # checks if the password has uppercases
            return False, "Password must contain at least one uppercase."
    if not any(char.isdigit() for char in password): # checks if the password has numbers
            return False, "Password must contain at least one number."
    if UserExists(username, path): # checks if the username already exists
        return False, "That username is already taken."
    
    path.parent.mkdir(exist_ok = True)
    with open(path, "a") as f: # opens file in append mode
         f.write(f"{username}, {hash(password)}\n") # writes the user's registration data into the file
    return True, "Registered, you can now log in."


def login(username, password, path = UsersFile):
     """logs a user using by comparing credentials entered against the database"""
     if path.exists():
        with open(path, "r") as f: # opens the file in read mode
            for line in f: # goes through each line of the file
                StoredName, StoredHash = line.split(",", 1) # take the username and password hash from the file and stores them in 2 variables
                if StoredName.lower() == username.strip().lower(): # checks if the username exists or not
                    if CheckPassword(password, StoredHash.strip()): # checks if password for that username matches thaat of the database
                        return True, "Welcome back!"
                    break
        return False, "Wrong credentials."


def main():
    """menu to try out the codes"""
    while True:
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")
        if choice == "3":
            print("Goodbye!")
            break
        if choice in ("1", "2"):
            name = input("Username: ")
            password = input("Password: ")
            if choice == "1":
                ok, message = RegisterUser(name, password)
            else:
                ok, message = login(name, password)
            print(("OK: " if ok else "NO: ") + message)


if __name__ == "__main__":
    main()