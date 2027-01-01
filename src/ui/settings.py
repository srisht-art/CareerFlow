"""Export, import and backup."""
from datetime import date

import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import export_service as service
from src.ui.common import show_error


def render(engine) -> None:
    st.title("Settings and data")

    st.subheader("Export")
    with session_scope(engine) as session:
        data = service.export_csv(session, USER)
    # The BOM (utf-8-sig) lets Excel show non-English letters correctly.
    st.download_button(
        "Download applications (CSV)", data.encode("utf-8-sig"),
        f"applications_{date.today()}.csv", "text/csv",
    )

    st.subheader("Import")
    st.caption("Columns: " + ", ".join(service.COLUMNS) + ". Dates as YYYY-MM-DD.")
    upload = st.file_uploader("CSV file", type="csv")
    if upload and st.button("Import"):
        try:
            with session_scope(engine) as session:
                added, problems = service.import_csv(session, USER, upload.getvalue())
            st.success(f"Added {added} application(s).")
            for problem in problems:
                st.warning(problem)
        except ValueError as error:
            show_error(error)

    st.subheader("Backup")
    st.caption("Contains all your data. Keep it private and never upload it to GitHub.")
    st.download_button(
        "Download database backup", service.backup_database(engine),
        f"careerflow_backup_{date.today()}.db",
    )
