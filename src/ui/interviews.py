"""Schedule interviews and record results."""
from datetime import datetime, time

import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import interview_service as service
from src.ui.common import TABLE_COLUMNS, application_choices, flash, show_error, show_flash
from src.utils.validators import InterviewInput

OUTCOMES = ("Pending", "Passed", "Failed", "Cancelled")
FIELDS = ("application_id", "round_name", "interview_date", "outcome", "notes")


def _form(key: str, current: dict, applications: dict, button: str) -> dict | None:
    when = current.get("interview_date")
    with st.form(key):
        if current:
            application_id = current["application_id"]
        else:
            application_id = st.selectbox("Application *", applications, format_func=applications.get)
        round_name = st.text_input("Round name *", current.get("round_name", ""))
        day = st.date_input("Date", when.date() if when else None)
        clock = st.time_input("Time", when.time() if when else time(10, 0))
        outcome = st.selectbox(
            "Outcome", OUTCOMES, index=OUTCOMES.index(current.get("outcome") or "Pending")
        )
        notes = st.text_area("Notes and feedback", current.get("notes") or "")
        if not st.form_submit_button(button):
            return None
    return {
        "application_id": application_id,
        "round_name": round_name,
        "interview_date": datetime.combine(day, clock) if day else None,
        "outcome": outcome,
        "notes": notes,
    }


def render(engine) -> None:
    st.title("Interviews")
    show_flash()
    with session_scope(engine) as session:
        applications = application_choices(session, USER)
        by_id = {
            i.id: {f: getattr(i, f) for f in FIELDS}
            for i in service.list_interviews(session, USER)
        }
    if not applications:
        st.info("Add an application first.")
        return

    add_tab, list_tab = st.tabs(["Add", "View and edit"])
    with add_tab:
        values = _form("add_interview", {}, applications, "Add interview")
        if values:
            try:
                with session_scope(engine) as session:
                    service.add_interview(session, USER, InterviewInput(**values))
                flash("Interview added.")
            except ValueError as error:
                show_error(error)

    with list_tab:
        if not by_id:
            st.info("No interviews yet.")
            return
        st.dataframe(
            [{"application": applications[r["application_id"]], **r} for r in by_id.values()],
            hide_index=True, column_config=TABLE_COLUMNS,
            column_order=("application", "round_name", "interview_date", "outcome", "notes"),
        )
        chosen = st.selectbox(
            "Interview to edit", by_id,
            format_func=lambda i: f"{by_id[i]['round_name']}: {applications[by_id[i]['application_id']]}",
        )
        values = _form(f"edit_interview_{chosen}", by_id[chosen], applications, "Save changes")
        if values:
            try:
                with session_scope(engine) as session:
                    service.update_interview(session, USER, chosen, InterviewInput(**values))
                flash("Interview updated.")
            except ValueError as error:
                show_error(error)
        sure = st.checkbox("I want to delete this interview", key=f"sure_interview_{chosen}")
        if st.button("Delete interview", disabled=not sure):
            with session_scope(engine) as session:
                service.delete_interview(session, USER, chosen)
            flash("Interview deleted.")
