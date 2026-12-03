import streamlit as st

from rag_components.db_manager.account_db import AccountDB


def require_login():

    account_id = st.session_state.get(
        "account_id"
    )

    if not account_id:
        st.error(
            "You must be logged in to access this page."
        )
        st.stop()

    account = AccountDB.get_account_by_id(
        account_id
    )

    if account is None:
        st.error(
            "Account not found."
        )
        st.stop()

    return account