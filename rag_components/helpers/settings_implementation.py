
import streamlit as st  


class ApplyAccountSettings:
    
    
    def __init__(self, dark_mode:bool=False, compact_mode:bool=False, model=None, temperature:float=0.7, max_chunks:int=5, 
                 reranking:bool=True, max_upload_size:int=100, email_notifications:bool=True, upload_notifications:bool=True, 
                 analysis_notifications:bool=True, system_notifications:bool=True):
        
        
        self.dark_mode = dark_mode
        self.compact_mode = compact_mode
        self.model = model
        self.temperature = temperature
        self.max_chunks = max_chunks
        self.reranking = reranking
        self.max_upload_size = max_upload_size
        self.email_notifications = email_notifications
        self.upload_notifications = upload_notifications
        self.analysis_notifications = analysis_notifications
        self.system_notifications = system_notifications



    
    def apply_dark_mode(self):
        if self.dark_mode:
            st.markdown(
                """
                <style>
                .stApp {
                    background-color: #0f172a;
                    color: #f8fafc;
                }
                section[data-testid="stSidebar"] {
                    background-color: #1e293b;
                }
                section[data-testid="stSidebar"] * {
                    color: #f8fafc !important;
                }
                section[data-testid="stSidebar"] a:hover {
                    background-color: #334155;
                }
                div[data-testid="stMetric"] {
                    background-color: #1e293b;
                    border: 1px solid #334155;
                    border-radius: 12px;
                    padding: 20px;
                }
                div[data-testid="stMetric"] label,
                div[data-testid="stMetricValue"],
                div[data-testid="stMetricDelta"] {
                    color: #f8fafc !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <style>
                .stApp {
                    background-color: #ffffff;
                    color: #0f172a;
                }
                section[data-testid="stSidebar"] {
                    background-color: #f8fafc;
                }
                section[data-testid="stSidebar"] * {
                    color: #0f172a !important;
                }
                section[data-testid="stSidebar"] a:hover {
                    background-color: #e2e8f0;
                }
                div[data-testid="stMetric"] {
                    background-color: #f1f5f9;
                    border: 1px solid #cbd5e1;
                    border-radius: 12px;
                    padding: 20px;
                }
                div[data-testid="stMetric"] label,
                div[data-testid="stMetricValue"],
                div[data-testid="stMetricDelta"] {
                    color: #0f172a !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
    def apply_compact_mode(self):

        if self.compact_mode:
            
            st.markdown(
                """
                <style>
                .block-container {
                    padding-top: 1rem !important;
                    padding-bottom: 1rem !important;
                }
                div[data-testid="stVerticalBlock"] > div {
                    gap: 0.4rem !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )

    def get_model(self):
        return self.model
    
    
    def get_temperature(self):
        return self.temperature
    
    def get_max_chunks(self):
        return self.max_chunks
    
    def get_reranking(self):
        return self.reranking
    
    def get_max_upload_size(self):
        return self.max_upload_size

    def get_email_notifications(self):
        return self.email_notifications

    def get_upload_notifications(self):
        return self.upload_notifications

    def get_analysis_notifications(self):
        return self.analysis_notifications

    def get_system_notifications(self):
        return self.system_notifications


    def get_settings_data(self):
        return {
                    "dark_mode": self.dark_mode,
                    "compact_mode": self.compact_mode,

                    "default_model": self.model,
                    "temperature": self.temperature,
                    "max_chunks": self.max_chunks,
                    "reranking": self.reranking,

                    "max_upload_size": self.max_upload_size,

                    "email_notifications": self.email_notifications,
                    "upload_notifications": self.upload_notifications,
                    "analysis_notifications": self.analysis_notifications,
                    "system_notifications": self.system_notifications
                }
        
    def apply_all(self)->None:
        
        self.apply_dark_mode()
        self.apply_compact_mode()
        
        st.session_state["dark_mode"] = self.dark_mode
        st.session_state["compact_mode"] = self.compact_mode
        st.session_state["temperature"] = self.temperature
        st.session_state["max_chunks"] = self.max_chunks
        st.session_state["reranking"] = self.reranking
        st.session_state["model"] = self.model
        st.session_state["max_upload_size"] = self.max_upload_size
        st.session_state["email_notifications"] = self.email_notifications
        st.session_state["upload_notifications"] = self.upload_notifications
        st.session_state["analysis_notifications"] = self.analysis_notifications
        st.session_state["system_notifications"] = self.system_notifications


    def __str__(self):
        return str(self.get_settings_data())