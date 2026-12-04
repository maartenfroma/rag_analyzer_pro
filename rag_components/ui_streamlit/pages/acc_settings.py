import streamlit as st

from rag_components.db_manager.settings_db import SettingsDB
from rag_components.ui_streamlit.pages.require_login import require_login

st.title("⚙️ Settings")

# Login requirement
require_login()
account_id = st.session_state["account_id"]



settings = SettingsDB.get_settings_by_account_id(account_id)

st.session_state["settings"] = settings

if not settings:
    st.error("Settings not found")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs([
    "🎨 Appearance",
    "🤖 AI Settings",
    "📄 Document Settings",
    "🔔 Notifications"
])

# ==================================================
# Appearance
# ==================================================

with tab1:

    st.subheader("Theme")

    dark_mode = st.toggle(
        "Enable Dark Mode",
        value=settings["dark_mode"]
    )

    compact_mode = st.toggle(
        "Compact Layout",
        value=settings["compact_mode"]
    )


# ==================================================
# AI
# ==================================================

with tab2:

    st.subheader("AI Settings")

    model = st.selectbox(
        "Default Model",
        [
            "GPT-4o",
            "GPT-4.1",
            "Claude",
            "Gemini"
        ],
        index=[
            "GPT-4o",
            "GPT-4.1",
            "Claude",
            "Gemini"
        ].index(
            settings["default_model"]
        )
    )

    temperature = st.slider(
        "Temperature",
        0.0,
        1.0,
        float(settings["temperature"])
    )

    max_chunks = st.slider(
        "Retrieved Chunks",
        1,
        20,
        settings["max_chunks"]
    )

    reranking = st.toggle(
        "Use Reranking",
        value=settings["reranking"]
    )

# ==================================================
# Documents
# ==================================================

with tab3:

    st.subheader("Documents")

    max_upload_size = st.number_input(
        "Maximum Upload Size (MB)",
        min_value=1,
        max_value=500,
        value=settings["max_upload_size"]
    )



# ==================================================
# Notifications
# ==================================================

with tab4:

    st.subheader("Notifications")

    email_notifications = st.toggle(
        "Email Notifications",
        value=settings["email_notifications"]
    )

    upload_notifications = st.toggle(
        "Document Upload Alerts",
        value=settings["upload_notifications"]
    )

    analysis_notifications = st.toggle(
        "Analysis Complete Alerts",
        value=settings["analysis_notifications"]
    )

    system_notifications = st.toggle(
        "System Updates",
        value=settings["system_notifications"]
    )

# ==================================================
# Save All
# ==================================================

st.divider()

if st.button(
    "💾 Save All Settings",
    type="primary",
    use_container_width=True
):

    settings_data = {
        "dark_mode": dark_mode,
        "compact_mode": compact_mode,
     

        "default_model": model,
        "temperature": temperature,
        "max_chunks": max_chunks,
        "reranking": reranking,

        "max_upload_size": max_upload_size,
       

        "email_notifications": email_notifications,
        "upload_notifications": upload_notifications,
        "analysis_notifications": analysis_notifications,
        "system_notifications": system_notifications
    }

    SettingsDB.update_settings(
        account_id,
        settings_data
    )

    
    st.success(
        "✅ Settings saved successfully"
    )
    
    
    
    st.rerun()  
