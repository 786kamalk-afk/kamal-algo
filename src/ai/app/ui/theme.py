# src/ai/app/ui/theme.py
import streamlit as st

def apply_theme():
    st.set_page_config(
        page_title="SHARPE AI Terminal",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    st.markdown("""
    <style>
    body { background-color: #0b0f14; color: #e0e0e0; }
    .stApp { background-color: #0b0f14; }
    </style>
    """, unsafe_allow_html=True)
