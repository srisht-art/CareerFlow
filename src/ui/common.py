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


# Readable table headings, shared by every table.
TABLE_COLUMNS = {
    "name": "Company", "website": st.column_config.LinkColumn("Website"),
    "location": "Location", "notes": "Notes", "company": "Company",
    "job_title": "Job title", "status": "Status",
    "applied_date": st.column_config.DateColumn("Applied", format="DD MMM YYYY"),
    "salary": "Salary", "job_url": st.column_config.LinkColumn("Job link", display_text="Open"),
    "application": "Application", "round_name": "Round",
    "interview_date": st.column_config.DatetimeColumn("When", format="DD MMM YYYY, HH:mm"),
    "outcome": "Outcome", "type": "Type", "recipient": "Recipient",
    "sent": st.column_config.DatetimeColumn("Sent", format="DD MMM YYYY, HH:mm"),
}
