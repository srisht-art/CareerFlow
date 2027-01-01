"""Add, list, edit and delete companies."""
import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import company_service as service
from src.ui.common import TABLE_COLUMNS, flash, show_error, show_flash
from src.utils.validators import CompanyInput

FIELDS = ("name", "website", "location", "notes")


def _form(key: str, current: dict, button: str) -> CompanyInput | dict | None:
    with st.form(key):
        values = {
            "name": st.text_input("Company name *", current.get("name", "")),
            "website": st.text_input("Website (https://...)", current.get("website") or ""),
            "location": st.text_input("Location", current.get("location") or ""),
            "notes": st.text_area("Notes", current.get("notes") or ""),
        }
        return values if st.form_submit_button(button) else None


def render(engine) -> None:
    st.title("Companies")
    show_flash()
    with session_scope(engine) as session:
        # Copy into plain dictionaries so they stay usable after the session closes.
        rows = [
            {"id": c.id, **{f: getattr(c, f) for f in FIELDS}}
            for c in service.list_companies(session, USER)
        ]

    add_tab, list_tab = st.tabs(["Add", "View and edit"])
    with add_tab:
        values = _form("add_company", {}, "Add company")
        if values:
            try:
                with session_scope(engine) as session:
                    service.create_company(session, USER, CompanyInput(**values))
                flash("Company added.")
            except ValueError as error:
                show_error(error)

    with list_tab:
        if not rows:
            st.info("No companies yet.")
            return
        st.dataframe(rows, hide_index=True, column_config=TABLE_COLUMNS, column_order=FIELDS)
        by_id = {row["id"]: row for row in rows}
        chosen = st.selectbox("Company to edit", by_id, format_func=lambda i: by_id[i]["name"])
        values = _form(f"edit_company_{chosen}", by_id[chosen], "Save changes")
        if values:
            try:
                with session_scope(engine) as session:
                    service.update_company(session, USER, chosen, CompanyInput(**values))
                flash("Company updated.")
            except ValueError as error:
                show_error(error)
        sure = st.checkbox("I want to delete this company", key=f"sure_company_{chosen}")
        if st.button("Delete company", disabled=not sure):
            try:
                with session_scope(engine) as session:
                    service.delete_company(session, USER, chosen)
                flash("Company deleted.")
            except ValueError as error:
                show_error(error)
