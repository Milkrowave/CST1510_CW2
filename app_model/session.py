import streamlit as st
SS = st.session_state # stores st.session_state in variable SS so "SS" can be written instead making code shorter



def InitSession():
    """Initialises the current session"""
    if "LoggedIn" not in SS:
        SS.LoggedIn = False
        SS.Username = ""
        SS.Role = ""


def LoginStatus(username, role):
    """Takes the login details and updates the login status"""
    SS.LoggedIn = True
    SS.Username = username
    SS.Role = role


def logout():
    """Resets the login status, username and role if user logs out"""
    SS.LoggedIn = False
    SS.Username = ""
    SS.Role = ""


def RequiredLogin():
    """Verifies if user is logged in."""
    InitSession()
    if not SS.LoggedIn:
        st.warning(
           "Please login on the home page to gain access to this page.",
           icon = ":material/warning:",
           title = "**:red[LOGGED OUT]**") # Creates a warning box with a bold red title, a warning icon and a relevant message.
        st.stop()
    st.sidebar.write(f"logged in as: **:green[{SS.Username}]**!")
