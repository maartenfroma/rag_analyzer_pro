import streamlit as st

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from rag_components.db_manager.account_db import AccountDB

from security.password_hash import verify_password


st.title("🔐 Login")

email = st.text_input("Email")

password = st.text_input(
    "Password",
    type="password"
)


if st.button("Login"):

    if not email:
        st.error("Please enter your email.")
        st.stop()

    if not password:
        st.error("Please enter your password.")
        st.stop()

    account = AccountDB.get_account_by_email(
        email
    )
    
    st.write("Fetched account:", account)

    if account is None:
        st.error("Invalid email or password.")
        st.stop()
        
    if account.status != "active":
        st.error("Your account is not active.")
        st.stop()   

    if not verify_password(
        password,
        account.password_hash
    ):
        st.error("Invalid email or password.")
        st.stop()

    AccountDB.update_last_login(
        account.id
    )

    st.session_state["logged_in"] = True
    st.session_state["account_id"] = account.id
    st.session_state["email"] = account.email
    st.session_state["role"] = account.role

    st.success("Successfully logged in.")

    st.rerun()