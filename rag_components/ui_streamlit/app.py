import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from rag_components.db_manager.table_manager import DBCreateTable

# Create necessary database tables if they do not exist
DBCreateTable.create_table_accounts()
DBCreateTable.create_table_documents()
DBCreateTable.create_table_chat()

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


if st.session_state.get("account_id"):

    pg = st.navigation([
        rag_page,
        logout_page,
    
    ])

else:

    pg = st.navigation([
        login_page,
        register_page
    ])

pg.run()