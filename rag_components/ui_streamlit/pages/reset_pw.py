import streamlit as st
from datetime import datetime

from rag_components.db_manager.pw_reset_repository import (
    PasswordResetRepository
)

st.title("🔐 Reset Password")

token = st.query_params.get("token")
st.error(f"TOKEN IN APP.PY = {token}")

if not token:
    st.error("No reset token provided.")
    st.stop()

st.success("Reset token received.")

st.write(f"Token gevonden: {token}")

reset_record = PasswordResetRepository.get_by_token(token)

st.write(f"Reset record: {reset_record}")

if not reset_record:
    st.error("Invalid reset link.")
    st.stop()

if reset_record.expires_at < datetime.now():
    st.error("This reset link has expired.")
    st.stop()

new_password = st.text_input(
    "New Password",
    type="password"
)

confirm_password = st.text_input(
    "Confirm Password",
    type="password"
)

if st.button(
    "Reset Password",
    type="primary"
):

    if not new_password:
        st.error("Please enter a password.")

    elif new_password != confirm_password:
        st.error("Passwords do not match.")

    else:
        st.success(
            "Password reset logic can now be executed."
        )