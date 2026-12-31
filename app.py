"""Entry point. Run with: streamlit run app.py"""
import streamlit as st

from config import get_settings
from src.database.connection import check_connection, get_engine
from src.database.setup import init_db
from src.ui import applications, companies, foundation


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
        foundation.render(settings, check_connection(engine))

    def applications_page():
        applications.render(engine)

    def companies_page():
        companies.render(engine)

    st.navigation([
        st.Page(home, title="Home", default=True),
        st.Page(applications_page, title="Applications", url_path="applications"),
        st.Page(companies_page, title="Companies", url_path="companies"),
    ]).run()


main()
