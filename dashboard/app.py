"""Streamlit Dashboard — Financial Market Intelligence Platform."""

import streamlit as st

st.set_page_config(
    page_title="Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE = st.sidebar.text_input("API URL", value="http://api:8000/api/v1")

st.sidebar.title("📊 Market Intel")
page = st.sidebar.radio("Navigate", ["News", "Insights", "Chat"])

if page == "News":
    from pages import news
    news.render(API_BASE)
elif page == "Insights":
    from pages import insights
    insights.render(API_BASE)
elif page == "Chat":
    from pages import chat
    chat.render(API_BASE)
