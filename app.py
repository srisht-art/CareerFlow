"""Entry point. Run with: streamlit run app.py"""
import streamlit as st

from config import get_settings
from src.database.connection import check_connection, get_engine
from src.database.setup import init_db
from src.ui import foundation


@st.cache_resource
def load_engine():
    """Create the engine once, not on every page rerun."""
    engine = get_engine()
    init_db(engine)
    return engine


def main() -> None:
    settings = get_settings()
    st.set_page_config(page_title=settings.app_name, page_icon="💼")
    foundation.render(settings, check_connection(load_engine()))


main()
