import streamlit as st

from rag_components.db_manager.account_db import AccountDB
from security.password_hash import (
    hash_password,
    verify_password)
    
    
from rag_components.ui_streamlit.pages.require_login import require_login

# ------------------------------------------------
# LOGIN CHECK
# ------------------------------------------------

require_login()

account_id = st.session_state["account_id"]
# ------------------------------------------------
# LOAD ACCOUNT
# ------------------------------------------------




account = AccountDB.get_account_by_id(
    account_id
)


if not account:
    st.error("Account not found.")
    st.stop()

# ------------------------------------------------
# PAGE
# ------------------------------------------------

st.title(f"👤 {account.full_name}")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Account",
        account.role.title()
    )

with col2:
    st.metric(
        "Status",
        "Active"
    )

with col3:
    st.metric(
        "Account ID",
        account.id
    )

st.divider()

# ------------------------------------------------
# PROFILE INFO
# ------------------------------------------------

st.subheader("📄 Profile Information")

with st.form("profile_form"):

    full_name = st.text_input(
        "Full Name",
        value=account.full_name
    )

    email = st.text_input(
        "Email Address",
        value=account.email,
        disabled=True
    )

    save_profile = st.form_submit_button(
        "💾 Save Changes"
    )

if save_profile:

    AccountDB.update_name(
        account.id,
        full_name
    )

    st.success(
        "Profile updated successfully."
    )

# ------------------------------------------------
# ACCOUNT DETAILS
# ------------------------------------------------

st.divider()

st.subheader("🔐 Account Details")

col1, col2 = st.columns(2)

with col1:
    st.write(f"**Name:** {account.full_name}")
    st.write(f"**Email:** {account.email}")

with col2:
    st.write(f"**Role:** {account.role}")

    if hasattr(account, "created_at"):
        st.write(
            f"**Created:** {account.created_at}"
        )

# ------------------------------------------------
# CHANGE PASSWORD
# ------------------------------------------------

st.divider()

st.subheader("🔑 Change Password")

with st.form("password_form"):

    current_password = st.text_input(
        "Current Password",
        type="password"
    )

    new_password = st.text_input(
        "New Password",
        type="password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    change_password = st.form_submit_button(
        "Update Password"
    )

if change_password:

    if not verify_password(
        current_password,
        account.password_hash
    ):
        st.error(
            "Current password is incorrect."
        )

    elif len(new_password) < 8:
        st.error(
            "Password must be at least 8 characters."
        )

    elif new_password != confirm_password:
        st.error(
            "Passwords do not match."
        )

    else:

        new_hash = hash_password(
            new_password
        )

        AccountDB.update_password(
            account.id,
            new_hash
        )

        st.success(
            "Password updated successfully."
        )

# ------------------------------------------------
# SECURITY
# ------------------------------------------------

st.divider()

st.subheader("🛡️ Security")

st.info(
    """
    Password requirements:

    • Minimum 8 characters
    • At least 1 uppercase letter
    • At least 1 lowercase letter
    • At least 1 number
    • Special character recommended
    """
)

# ------------------------------------------------
# LOGOUT
# ------------------------------------------------

st.divider()

if st.button(
    "🚪 Logout",
    type="secondary",
    use_container_width=True
):
    st.session_state.clear()
    st.switch_page(
        "pages/login.py"
    )

# ------------------------------------------------
# DANGER ZONE
# ------------------------------------------------

st.divider()

with st.expander("⚠️ Danger Zone"):

    st.warning(
        "Deleting your account is permanent."
    )

    if st.button(
        "Delete Account",
        type="primary"
    ):
        st.error(
            "Implement account deletion logic."
        )
