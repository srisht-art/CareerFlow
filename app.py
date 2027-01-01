"""Entry point. Run with: streamlit run app.py"""
import streamlit as st

from config import get_settings
from src.database.connection import get_engine
from src.database.setup import init_db
from src.ui import applications, companies, dashboard, emails, interviews, reminders


@st.cache_resource
def load_engine():
    """Create the engine once, not on every page rerun."""
    engine = get_engine()
    init_db(engine)
    return engine


def main() -> None:
    settings = get_settings()
    st.set_page_config(page_title=settings.app_name, page_icon="💼")
    engine = load_engine()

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

    st.navigation([
        st.Page(home, title="Dashboard", default=True),
        st.Page(applications_page, title="Applications", url_path="applications"),
        st.Page(companies_page, title="Companies", url_path="companies"),
        st.Page(interviews_page, title="Interviews", url_path="interviews"),
        st.Page(reminders_page, title="Reminders", url_path="reminders"),
        st.Page(emails_page, title="Emails", url_path="emails"),
    ]).run()


main()