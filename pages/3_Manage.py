import pandas as pd
import streamlit as st

from app_model.users import GetUser, GetAllUsers, DeleteUser, UpdateRole
from app_model.db import ConnectDatabase
from app_model.records import AddRecord, DeleteRecord, GetAllRecords, GetColumns, UpdateRecord
from app_model.session import RequiredLogin


st.set_page_config(page_title="Manage", layout="wide")
RequiredLogin()



st.title("Manage the data")
conn = ConnectDatabase()

if GetUser(conn, st.session_state.Username)[3] == "Admin":
    
    st.write(GetUser(conn, st.session_state.Username)[3])
    df = GetAllRecords(conn)
    if df.empty:
        st.info("The database is empty. Run `python load_data.py` in the terminal first.")
        st.stop()

    columns = GetColumns(conn)
    is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

    add_tab, edit_tab, delete_tab, Manage_users = st.tabs(["Add a row", "Edit a value", "Delete a row", "Manage users"])

    with add_tab:
        with st.form("add_form"):
            values = {}
            for column in columns:
                if is_number[column]:
                    values[column] = st.number_input(column, value=0.0)
                else:
                    values[column] = st.text_input(column)
            if st.form_submit_button("Add row"):
                AddRecord(conn, values)
                st.success("Row added.")

    with edit_tab:
        row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Column to change", columns, key="edit_col")
        if is_number[column]:
            new_value = st.number_input("New value", value=0.0, key="edit_number")
        else:
            new_value = st.text_input("New value", key="edit_text")
        if st.button("Save change"):
            if UpdateRecord(conn, int(row_id), column, new_value):
                st.success("Updated.")
            else:
                st.error("No row has that id.")

    with delete_tab:
        delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
        sure = st.checkbox("Yes, delete it for good")
        if st.button("Delete row", disabled=not sure):
            if DeleteRecord(conn, int(delete_id)):
                st.success("Deleted.")
            else:
                st.error("No row has that id.")
    with Manage_users:
        st.write(":green[List of users:]")
        col1, col2, col3 = st.columns(3)
        names = []
        for i in range(len(GetAllUsers(conn))):
            col1.write(GetAllUsers(conn)[i][0])
            col2.write(GetAllUsers(conn)[i][1])
            col3.write(GetAllUsers(conn)[i][3])
            names.append(GetAllUsers(conn)[i][1])
        c1,c2 = st.columns(2)
        User = st.selectbox("User to edit:", options=names)
        Role = st.selectbox("Role: ", ["user","Admin"])
        with c1:
            if st.button(":red[Delete]"):
                DeleteUser(conn,User)
                st.rerun()
        with c2:
            if st.button(":green[Give role]"):
                UpdateRole(conn,User,Role)
                st.rerun()
else:
    st.warning("This page is restricted to :red[ADMINISTRATORS] only")
conn.close()