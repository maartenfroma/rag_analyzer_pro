import streamlit as st
import secrets

from datetime import datetime, timedelta

from rag_components.db_manager.account_db import AccountDB
from rag_components.db_manager.pw_reset_repository import (
    PasswordResetRepository
)
from security.email_pw import EmailService

st.title("🔐 Forgot Password")

email = st.text_input(
    "Email Address"
)

if st.button(
    "Send Reset Link",
    type="primary",
    use_container_width=True
):

    account = AccountDB.get_account_by_email(
        email
    )

    if account:

        token = secrets.token_urlsafe(32)

        expires_at = (
            datetime.now()
            + timedelta(hours=1)
        )

        PasswordResetRepository.save_token(
            account_id=account.id,
            token=token,
            expires_at=expires_at
        )

        reset_link = (
                f"http://localhost:8502/reset_password?token={token}"
            )

        EmailService.send_password_reset(
            account.email,
            reset_link
        )

    st.success(
        """
        If an account exists with this email address,
        a password reset email has been sent.
        """
    )