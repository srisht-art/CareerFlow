"""Temporary M0 status page. The dashboard replaces it in M3."""
import streamlit as st

from config import Settings


def render(settings: Settings, database_ok: bool) -> None:
    st.title(settings.app_name)
    st.caption("Track applications. Automate follow-ups. Make better career decisions.")
    st.write(f"Environment: **{settings.app_env}**")
    if database_ok:
        st.success("Database connection is working.")
    else:
        st.error("Database connection failed. Check DATABASE_URL in .env.")
    st.info("Use the sidebar to manage companies and applications. The dashboard arrives in M3.")
