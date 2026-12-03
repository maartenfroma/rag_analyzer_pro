import streamlit as st

st.session_state.clear()

st.success("You have been logged out.")

st.rerun()