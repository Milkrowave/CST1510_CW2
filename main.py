import streamlit as st

from app_model.db import ConnectDatabase
from app_model.schema import CreateUserTable
from app_model.users import GetUser, login, RegisterUser, DeleteUser
from app_model.session import LoginStatus, logout, InitSession



st.set_page_config(page_title="CST1510 Data App", layout="wide")
InitSession()
    
SS = st.session_state

if "Delete" not in SS:
    SS.Delete = False
conn = ConnectDatabase()

CreateUserTable(conn)

st.title("CST1510 Data App")
def Access():
    st.success(f"You are logged in as {SS.Username}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Log out"):
            logout()
            st.rerun()
    with col2:
        if st.button(":red[Delete account]"):
           SS.Delete = True
    if SS.Delete: 
        st.warning(":red[Are you sure you want to delete this account?]")
        

        
        if st.button(":green[YES]"):
            DeleteUser(conn, SS.Username)
            st.success(":red[ACCOUNT DELETED]")
            SS.Delete = False
            SS.LoggedIn = False
        if st.button(":red[NO]"):
            SS.Delete = False
            st.rerun()


def Login():
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login(conn, username, password)
            if ok:
                user = GetUser(conn, username.strip())
                LoginStatus(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = RegisterUser(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

if SS.LoggedIn:
    Access()
else:
    Login()
    
conn.close()

