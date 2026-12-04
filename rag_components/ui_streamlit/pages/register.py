import streamlit as st

from rag_components.models.account import Account
from rag_components.db_manager.account_db import AccountDB
from rag_components.db_manager.settings_db import SettingsDB

from security.password_hash import hash_password

st.title("📝 Register")

# Registration form for new users
with st.form("register_form"):

    # Input field for full name
    full_name = st.text_input("Full name")

    # Input field for email address
    email_address = st.text_input("Email")

    # Input field for password
    password = st.text_input(
        "Password",
        type="password"
    )

    # Input field for confirming password
    confirm_password = st.text_input(
        "Confirm password",
        type="password"
    )

    submitted = st.form_submit_button(
        "Register"
    )

# Handle form submission and validation 
if submitted:

    if not full_name:
        st.error("Please enter your name.")
        st.stop()

    if not email_address:
        st.error("Please enter your email.")
        st.stop()

    if not password:
        st.error("Please enter a password.")
        st.stop()

    if password != confirm_password:
        st.error("Passwords do not match.")
        st.stop()

    if len(password) < 8:
        st.error(
            "Password must be at least 8 characters."
        )
        st.stop()

    # Check if an account with the provided email already exists    
    existing_account = AccountDB.get_account_by_email(
        email_address
    )
    # If an existing account is found, display an error message
    if existing_account:
        st.error(
            "Email already exists."
        )
        st.stop()

    # Hash the password before storing it in the database
    password_hash = hash_password(password)

    account = Account(
        email=email_address,
        full_name=full_name,
        password_hash=password_hash
    )

    account_id = AccountDB.create_account(
        account
    )
    
    if account_id:
        # Initialize default settings for the new account
        SettingsDB.create_default_settings(account_id)  

        st.success("Account created successfully!")
        
        st.session_state["account_id"] = account_id
        st.session_state["full_name"] = full_name
        
        st.rerun()
       
       
    else:
        st.error(
            "Account creation failed."
        )   