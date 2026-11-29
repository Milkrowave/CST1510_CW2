import pandas as pd

Table = "records"

def LoadData(conn, csv_path):
    """Copies a CSV file into the records table and returns the number of rows."""
    df = pd.read_csv(csv_path) # reads the csv file and converts it to a pandas dataframe
    df.to_sql(Table, conn, if_exists="replace", index=False) # turns in the dataframe to the database
    return len(df)


def GetColumns(conn):
    """returns the column names of the records table."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {Table} LIMIT 0") # LIMIT 0 does not take the rows
    return [column[0] for column in cur.description] # description function returns a tuple of metadata about the column, indexed position 0 holds the column name

def GetAllRecords(conn):
    """Returns every row from the database table along with its id."""
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {Table}", conn) # selects all fields along with the rowid


def CountRecords(conn):
    """Returns a count of all rows in a table"""
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {Table}") # selects the count of all rows from the database 
    return cur.fetchone()[0] # returns only the count value which from the query is represented as a row and column


def CheckColumn(conn, column):
    """checks if name of column entered exists in the database table."""
    if column not in GetColumns(conn): # checks if the column exists in the database
        raise ValueError(f"Unknown column: {column}")


def SearchRecords(conn, column, text):
    """takes rows where a column contains specific text and returns them."""
    CheckColumn(conn, column)
    sql = f"SELECT rowid AS row_id, * FROM {Table} WHERE {column} LIKE ?" # selects all rows along with the column id where the specified column contains specified text
    return pd.read_sql(sql, conn, params=(f"%{text}%",)) # returns the result as a pandas dataframe


def AddRecord(conn, values):
    """inserts a new row into the database ('values' is a dictionary {column: value})."""
    for column in values: # loops through each keys(columns) in the values' dictionary
        CheckColumn(conn, column) # checks if each key in the values dictionary corresponds to the column names in the database
    names = ", ".join(values) # takes each key from the values dictionary, seperates them with ", " and stores them as a tuple
    DataValue = ", ".join("?" for _ in values) # takes each value from the values dictionary, seperates them with ", " and stores them as a tuple
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {Table} ({names}) VALUES ({DataValue})", tuple(values.values())) # adds a new row with values positionally corresponding to each specified field into the database
    conn.commit() 


def UpdateRecord(conn, row_id, column, value):
    """updates a value in one row and returns how many rows changed (0 if the row_id does not exist)."""
    CheckColumn(conn, column)
    cur = conn.cursor()
    cur.execute(f"UPDATE {Table} SET {column} = ? WHERE rowid = ?", (value, row_id)) # updates the value of a field in the column of choice, the row to be changed is selected by its id 
    conn.commit()
    return cur.rowcount() # returns a count of updated rows


def DeleteRecord(conn, row_id):
    """Deletes a row based on its id of choice from the database and returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {Table} WHERE rowid = ?", (row_id,)) # deletes a row from the database specified by its id
    conn.commit()
    return cur.rowcount() # returns a count of rows deleted
