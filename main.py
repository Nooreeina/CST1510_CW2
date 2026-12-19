"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st
import re

import qrcode

from app_model.otp import generate_otp_secret, generate_otp_uri
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, change_password


def check_password_strength(password):
    """counts the password requirements that are met"""
    score = 0

    #checks if the password contains at least 8 characters
    if len(password) >= 8:
        score += 1

    #checks if the password contains at least one letter
    if re.search(r"[a-zA-Z]", password):
        score += 1

    #checks if the password contains at least one number
    if re.search(r"[0-9]", password):
        score += 1

    #checks if the password contains at least one symbol
    if re.search(r"[^a-zA-Z0-9\s]", password):
        score += 1

    return score


st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("CST1510 Data App")

with st.expander("Test Authenticator QR Code"):

    if "demo_otp_secret" not in st.session_state:
        st.session_state["demo_otp_secret"] = generate_otp_secret()

    secret = st.session_state["demo_otp_secret"]

    uri = generate_otp_uri("demo_user", secret)

    qr_image = qrcode.make(uri)

    st.image(qr_image.get_image(), width=250)

    st.write("Scan this QR code using your authenticator app.")






if st.session_state.pop("password_changed", False):
    st.success("successfully changed password. You may now log in again")

#if st.session_state["logged_in"]:
    #st.success(f"You are logged in as {st.session_state['username']}.")

if st.session_state["logged_in"]:

    #get the userneme of the log in user
    username = st.session_state["username"]

    #display welcome username
    st.title(f"Welcome Back, {username}!")



    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()

    #display change password
    with st.expander("Change Password"):

        #create a form to change the password
        with st.form("change_password_form"):

            #ask for the current password
            old_password = st.text_input("Current password", type="password")

            #ask for a new password
            new_password = st.text_input("New password", type="password")

            #ask the user to confirm the new password
            confirm_password = st.text_input("Confirm new password", type="password")

            #changing the password
            change_submitted = st.form_submit_button("Change Password")

        if change_submitted:

            #check if the new passwords match
            if new_password != confirm_password:
                st.error("The new passwords do not match.")

            elif not old_password or not new_password:
                st.error("Please complete all password fields.")

            else:
                ok, message = change_password(
                    conn,
                    st.session_state["username"],
                    old_password,
                    new_password
                )

                if ok:
                    st.session_state["password_changed"] = True
                    log_out()
                    st.rerun()
                else:
                    st.error(message)



else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:

        #ask the user to choose a username
        new_name = st.text_input("Choose a username")

        #ask the user to create a password
        new_password = st.text_input(
            "Choose a password (8+ characters)",
            type="password"
        )

        #display password strength when a password is entered
        if new_password:

            #calculate how many requirements are met
            score = check_password_strength(new_password)

            #password strength indicator
            if score <= 2:
                strength = "Weak"
                color = "#e74c3c" 

            elif score == 3:
                strength = "Medium"
                color = "#f1c40f"

            else:
                strength = "Requirements met"
                color = "#27ae60"

            #display the coloured password strength bar
            st.markdown(
                f"""
                <div style="background-color: #ddd; border-radius: 10px;">
                    <div style="background-color: {color};
                                width: {score * 25}%;
                                height: 12px;
                                border-radius: 10px;">
                    </div>
                </div>
                <p>Password requirements: {strength}</p>
                """,
                unsafe_allow_html=True
            )

            #display how many requirements have been met
            st.caption(f"Requirements met: {score}/4")

            #display the password requirements
            st.write("Password requirements:")

            #is the password at least 8 characters
            if len(new_password) >= 8:
                st.write("✅ At least 8 characters")
            else:
                st.write("❌ At least 8 characters")

            #password contains at least one letter
            if re.search(r"[a-zA-Z]", new_password):
                st.write("✅ Contains a letter")
            else:
                st.write("❌ Contains a letter")

            #password contains at least one number
            if re.search(r"[0-9]", new_password):
                st.write("✅ Contains a number")
            else:
                st.write("❌ Contains a number")

            #password contains at least one symbol
            if re.search(r"[^a-zA-Z0-9\s]", new_password):
                st.write("✅ Contains a symbol")
            else:
                st.write("❌ Contains a symbol")

        #ask the user to confirm their password
        confirm = st.text_input("Confirm password", type="password")

        #register the new user
        registered = st.button("Register")

        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()