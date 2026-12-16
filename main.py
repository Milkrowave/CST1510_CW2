import streamlit as st
import subprocess
import sys
import pyotp
import qrcode as qr

from app_model.db import ConnectDatabase
from app_model.schema import CreateUserTable
from app_model.users import GetUser, login, RegisterUser, DeleteUser, EnableTwoFactor, DisableTwoFactor
from app_model.session import LoginStatus, logout, InitSession

@st.cache_resource
def LoadData():
    subprocess.run([sys.executable,"load_data.py"], check = True)


st.set_page_config(page_title="CST1510 Data App", layout="wide")
InitSession()
    
SS = st.session_state

if "Delete" not in SS:
    SS.Delete = False
if "verified" not in SS:
    SS.verified = False
if "PendingLogin" not in SS:
    SS.PendingLogin = False
conn = ConnectDatabase()


CreateUserTable(conn)

st.title("CST1510 Data App") 
def Access():
    home_tab, security_tab = st.tabs(["Home", "Account security"])
    with home_tab:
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
    with security_tab:
        st.write(":red[WARNING IF 2fa IS TO BE DISABLED PLEASE DISABLE HERE FIRST OR YOU MAY BE LOCKED OUT OF YOUR ACCOUNT]")
        if GetUser(conn, SS.Username)[5] == 0:
            if st.button(":green[Enable Two-factor authentication]"):
                
                
                if not SS.get("PendingSecret"):
                    SS.PendingSecret = pyotp.random_base32()

            if SS.get("PendingSecret"):

                totp = pyotp.TOTP(SS.PendingSecret)

                uri = totp.provisioning_uri(
                    name=SS.Username,
                    issuer_name="CST1510 Data App"
                    )

                qrcode = qr.make(uri)
                qrcode.save("qr.png")
                st.image("qr.png")

                
                
                verified = None
                otp = st.text_input("otp", max_chars=6)
                
                if st.button("verify"):
                    verified = totp.verify(otp)
                    if verified == True:
                        EnableTwoFactor(conn, SS.PendingSecret, SS.Username)

                        SS.PendingSecret = None

                        st.success("2fa successfuly enabled.")
                    if verified == False:
                        st.error("Invalid code. Please try again.")
                        
        if GetUser(conn, SS.Username)[5] == 1:
            if st.button(":red[Disable two-factor authentication]"):
                DisableTwoFactor(conn, SS.Username)
                st.success(f"Disabled 2fa for {SS.Username}, :red[Please remove this app from your authenticator]")
def Login():
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        if SS.PendingLogin == False:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")
            if submitted:
                ok, message = login(conn, username, password)
                user = GetUser(conn, username)
                if ok:
                    if user[5] == 0:
                        LoginStatus(user[1], user[3])          # the username and role stored in the database
                        st.rerun()
                    else:
                        LoginStatus(user[1], user[3])
                        SS.PendingLogin = True
                        SS.LoggedIn = False
                        st.rerun()
                        
                else:
        
                    st.error(message)
        else:
            otp = st.text_input("Enter the 6-digit code from your authenticator app", max_chars=6)
            
            if st.button("Verify OTP"):
                totp = pyotp.TOTP(GetUser(conn,SS.Username)[4])
            
                if totp.verify(otp):
                    SS.PendingLogin = False
                    SS.LoggedIn = True
                    st.rerun()
                else:
                    st.error("Invalid OTP. Please try again.")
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
    LoadData()
    Access()
else:
    Login()
        
conn.close()

