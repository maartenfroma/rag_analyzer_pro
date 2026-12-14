import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from rag_components.db_manager.table_manager import DBCreateTable
from rag_components.db_manager.settings_db import SettingsDB

# Create necessary database tables if they do not exist

DBCreateTable.create_table_accounts()
DBCreateTable.create_table_acc_settings()
DBCreateTable.create_table_password_reset_tokens()
DBCreateTable.create_table_documents()
DBCreateTable.create_table_chat()

# Get the password reset token from the query parameters
token=st.query_params.get("token")  



login_page = st.Page(
    "pages/login.py",
    title="Login",
    icon="🔑"
)


register_page = st.Page(
    "pages/register.py",
    title="Register",
    icon="📝"
)

logout_page = st.Page(
    "pages/logout.py",
    title="Logout",
    icon="🚪"
)

rag_page = st.Page(
    "pages/show_rag.py",
    title="RAG Analyzer",
    icon="📄"
)

account_page=st.Page(
    "pages/account_info.py",
    title="My Account",
    icon="👤"
)

settings_page = st.Page(
    "pages/acc_settings.py",
    title="Settings",
    icon="⚙️"
)

forgot_pw_page= st.Page(
    "pages/forgot_pw.py",
    title="Forgot Password",
    icon="🔐"
)

reset_pw_page = st.Page(
    "pages/reset_pw.py",
    title="Reset Password",
    icon="🔑"
)


if token:

    st.title("Reset Password")  
    st.write(f"Token found: {token}")
    st.stop()
    
if st.session_state.get("account_id"):
    
    account_id = st.session_state["account_id"]
    
    if "settings" not in st.session_state:
        st.session_state["settings"] = SettingsDB.get_settings_by_account_id(account_id)
   

    pg = st.navigation([
        rag_page,
        account_page,
        settings_page,
        logout_page,
    
    ])

else:

    pg = st.navigation([
        login_page,
        register_page,
        forgot_pw_page,
        
    ])

pg.run()