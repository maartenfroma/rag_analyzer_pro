import streamlit as st

from rag_components.db_manager.settings_db import SettingsDB
from rag_components.ui_streamlit.pages.require_login import require_login
from rag_components.helpers.settings_implementation import ApplyAccountSettings

st.title("⚙️ Settings")

# Login requirement
require_login()

# Get the current account ID from the session state
account_id = st.session_state["account_id"]

# Retrieve the settings for the current account from the database
settings = SettingsDB.get_settings_by_account_id(account_id)
if not settings:
    st.error("Settings not found")
    st.stop()

# Store the retrieved settings in the session state
st.session_state["settings"] = settings

app_settings = ApplyAccountSettings(
    dark_mode=bool(settings.get("dark_mode", False)),
    compact_mode=bool(settings.get("compact_mode", False)),
    model=settings.get("default_model"),
    temperature=settings.get("temperature", 0.7),
    max_chunks=settings.get("max_chunks", 5),
    reranking=settings.get("reranking", True),
    max_upload_size=settings.get("max_upload_size", 100),
    email_notifications=settings.get("email_notifications", True),
    upload_notifications=settings.get("upload_notifications", True),
    analysis_notifications=settings.get("analysis_notifications", True),
    system_notifications=settings.get("system_notifications", True),
)
app_settings.apply_all()

# Event-melding tonen na rerun
if st.session_state.pop("settings_saved", False):
    st.success("✅ Settings saved successfully")

MODELS = ["Gemini"]
current_model = settings.get("default_model", "Gemini")
model_index = MODELS.index(current_model) if current_model in MODELS else 0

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
    
    # Dark mode toggle for the appearance settings
    dark_mode = st.toggle(
        "Enable Dark Mode",
        value=bool(settings["dark_mode"]),
        key="dark_mode"
    )
    
    # Compact layout toggle for the appearance settings
    compact_mode = st.toggle(
        "Compact Layout",
        value=bool(settings["compact_mode"]),
        key="compact_mode"
    )

# ==================================================
# AI
# ==================================================
with tab2:
    st.subheader("AI Settings")
    model = st.selectbox(
        "Default Model",
        MODELS,
        index=model_index,
        key="default_model"
    )
    # Temperature setting for the AI model
    temperature = st.slider(
        "Temperature",
        0.0,
        1.0,
        float(settings["temperature"]),
        key="temperature"
    )
    # Maximum number of chunks to retrieve for the AI model
    max_chunks = st.slider(
        "Retrieved Chunks",
        1,
        20,
        int(settings["max_chunks"]),
        key="max_chunks"
    )
    # Toggle for enabling reranking in the AI model
    reranking = st.toggle(
        "Use Reranking",
        value=bool(settings["reranking"]),
        key="reranking"
    )

# ==================================================
# Documents
# ==================================================
with tab3:
    st.subheader("Documents")
    # Maximum upload size for documents
    max_upload_size = st.number_input(
        "Maximum Upload Size (MB)",
        min_value=1,
        max_value=500,
        value=int(settings["max_upload_size"]),
        key="max_upload_size"
    )

# ==================================================
# Notifications
# ==================================================
with tab4:
    st.subheader("Notifications")
    email_notifications = st.toggle(
        "Email Notifications",
        value=bool(settings["email_notifications"]),
        key="email_notifications"
    )
    upload_notifications = st.toggle(
        "Document Upload Alerts",
        value=bool(settings["upload_notifications"]),
        key="upload_notifications"
    )
    analysis_notifications = st.toggle(
        "Analysis Complete Alerts",
        value=bool(settings["analysis_notifications"]),
        key="analysis_notifications"
    )
    system_notifications = st.toggle(
        "System Updates",
        value=bool(settings["system_notifications"]),
        key="system_notifications"
    )

# ==================================================
# Save All (Event Callback)
# ==================================================
def save_settings():
    settings_data = {
        "dark_mode": st.session_state["dark_mode"],
        "compact_mode": st.session_state["compact_mode"],
        "default_model": st.session_state["default_model"],
        "temperature": st.session_state["temperature"],
        "max_chunks": st.session_state["max_chunks"],
        "reranking": st.session_state["reranking"],
        "max_upload_size": st.session_state["max_upload_size"],
        "email_notifications": st.session_state["email_notifications"],
        "upload_notifications": st.session_state["upload_notifications"],
        "analysis_notifications": st.session_state["analysis_notifications"],
        "system_notifications": st.session_state["system_notifications"],
    }
   

    SettingsDB.update_settings(account_id, settings_data)
    st.session_state["settings"] = settings_data
    st.session_state["settings_saved"] = True

st.divider()

st.button(
    "💾 Save All Settings",
    type="primary",
    use_container_width=True,
    on_click=save_settings
)