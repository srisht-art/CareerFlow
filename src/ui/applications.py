"""Add, search, filter, edit and delete job applications."""
import streamlit as st

from src.database.connection import session_scope
from src.database.models import STATUSES
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service as service
from src.services.company_service import list_companies
from src.ui.common import TABLE_COLUMNS, flash, show_error, show_flash
from src.utils.validators import ApplicationInput

FIELDS = ("company_id", "job_title", "job_url", "salary", "status", "applied_date")


def _form(key: str, current: dict, companies: dict, button: str, ask_duplicate: bool = False):
    ids = list(companies)
    with st.form(key):
        values = {
            "company_id": st.selectbox(
                "Company *", ids, format_func=companies.get,
                index=ids.index(current["company_id"]) if current else 0,
            ),
            "job_title": st.text_input("Job title *", current.get("job_title", "")),
            "job_url": st.text_input("Job link", current.get("job_url") or ""),
            "salary": st.text_input("Salary", current.get("salary") or ""),
            "status": st.selectbox(
                "Status", STATUSES, index=STATUSES.index(current.get("status", "Saved"))
            ),
            "applied_date": st.date_input("Applied date", current.get("applied_date")),
        }
        allow = st.checkbox("Save even if it is a duplicate") if ask_duplicate else False
        return (values, allow) if st.form_submit_button(button) else None


def render(engine) -> None:
    st.title("Applications")
    show_flash()
    with session_scope(engine) as session:
        companies = {c.id: c.name for c in list_companies(session, USER)}
    if not companies:
        st.info("Add a company first, on the Companies page.")
        return

    add_tab, list_tab = st.tabs(["Add", "View and edit"])
    with add_tab:
        result = _form("add_application", {}, companies, "Add application", ask_duplicate=True)
        if result:
            values, allow = result
            try:
                data = ApplicationInput(**values)
                with session_scope(engine) as session:
                    duplicate = service.find_duplicate(session, USER, data) is not None
                    if not duplicate or allow:
                        service.create_application(session, USER, data)
                if duplicate and not allow:
                    st.warning("You already have this job title at this company. "
                               "Tick the box to save it anyway.")
                else:
                    flash("Application added.")
            except ValueError as error:
                show_error(error)

    with list_tab:
        search = st.text_input("Search by job title or company")
        status = st.selectbox("Filter by status", ["All", *STATUSES])
        with session_scope(engine) as session:
            found = service.search_applications(
                session, USER, search, None if status == "All" else status
            )
            by_id = {
                a.id: {"company": a.company.name, **{f: getattr(a, f) for f in FIELDS}}
                for a in found
            }
        if not by_id:
            st.info("No matching applications.")
            return
        st.dataframe(
            list(by_id.values()), hide_index=True, column_config=TABLE_COLUMNS,
            column_order=("company", "job_title", "status", "applied_date", "salary", "job_url"),
        )
        chosen = st.selectbox(
            "Application to edit", by_id,
            format_func=lambda i: f"{by_id[i]['job_title']} at {by_id[i]['company']} (#{i})",
        )
        result = _form(f"edit_application_{chosen}", by_id[chosen], companies, "Save changes")
        if result:
            try:
                with session_scope(engine) as session:
                    service.update_application(session, USER, chosen, ApplicationInput(**result[0]))
                flash("Application updated.")
            except ValueError as error:
                show_error(error)
        sure = st.checkbox("I want to delete this application", key=f"sure_application_{chosen}")
        if st.button("Delete application", disabled=not sure):
            with session_scope(engine) as session:
                service.delete_application(session, USER, chosen)
            flash("Application deleted.")
