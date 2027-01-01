"""Small helpers shared by the screens."""
import streamlit as st
from pydantic import ValidationError

from src.services.application_service import list_applications


def flash(message: str) -> None:
    """Show a success message after the page reloads."""
    st.session_state["flash"] = message
    st.rerun()


def show_flash() -> None:
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


def show_error(error: ValueError) -> None:
    if isinstance(error, ValidationError):
        for item in error.errors():
            st.error(f"{item['loc'][0]}: {item['msg']}")
    else:
        st.error(str(error))


def application_choices(session, user_id: int) -> dict[int, str]:
    return {
        a.id: f"{a.job_title} at {a.company.name} (#{a.id})"
        for a in list_applications(session, user_id)
    }
