"""Entry point. Run with: streamlit run app.py"""
import logging

import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

from config import get_settings
from src.database.connection import get_engine
from src.database.sample_data import seed_demo_data
from src.database.setup import init_db
from src.ui import applications, companies, dashboard, emails, interviews, reminders, settings as settings_ui


@st.cache_resource
def load_engine():
    """Create the engine once, not on every page rerun."""
    engine = get_engine()
    init_db(engine)
    if get_settings().demo_mode:
        seed_demo_data(engine)
    return engine


def main() -> None:
    settings = get_settings()
    st.set_page_config(page_title=settings.app_name, page_icon="💼")
    engine = load_engine()
    if settings.demo_mode:
        st.warning("Public demo with fake data. Anyone can see what you type here, "
                   "so do not enter real information.")

    def home():
        dashboard.render(engine)

    def applications_page():
        applications.render(engine)

    def companies_page():
        companies.render(engine)

    def interviews_page():
        interviews.render(engine)

    def reminders_page():
        reminders.render(engine)

    def emails_page():
        emails.render(engine)

    def settings_page():
        settings_ui.render(engine)

    def page_for(view, title, icon, path=None, default=False):
        return st.Page(view, title=title, icon=f":material/{icon}:", url_path=path, default=default)

    page = st.navigation({
        "": [page_for(home, "Dashboard", "space_dashboard", default=True)],
        "Track": [
            page_for(applications_page, "Applications", "work", "applications"),
            page_for(companies_page, "Companies", "apartment", "companies"),
            page_for(interviews_page, "Interviews", "event", "interviews"),
            page_for(reminders_page, "Reminders", "notifications", "reminders"),
        ],
        "Tools": [
            page_for(emails_page, "Emails", "mail", "emails"),
            page_for(settings_page, "Settings", "settings", "settings"),
        ],
    })
    try:
        page.run()
    except SQLAlchemyError:
        logging.exception("Database error")
        st.error("The database could not complete that. Your last change was not saved. "
                 "Details are in the terminal.")


main()