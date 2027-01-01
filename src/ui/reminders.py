"""Follow-up reminders: overdue, today and upcoming."""
from datetime import date, timedelta

import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import reminder_service as service
from src.ui.common import application_choices, flash, show_error, show_flash
from src.utils.validators import ReminderInput


def render(engine) -> None:
    st.title("Reminders")
    show_flash()
    with session_scope(engine) as session:
        applications = application_choices(session, USER)
        groups = {
            name: [(r.id, r.application_id, r.reminder_type, r.reminder_date) for r in items]
            for name, items in service.group_open_reminders(session, USER, date.today()).items()
        }
    if not applications:
        st.info("Add an application first.")
        return

    with st.form("add_reminder"):
        application_id = st.selectbox("Application *", applications, format_func=applications.get)
        kind = st.selectbox("Type", ["Follow-up", "Thank-you note", "Check status"])
        day = st.date_input("Remind me on", date.today() + timedelta(days=7))
        submitted = st.form_submit_button("Add reminder")
    if submitted:
        try:
            data = ReminderInput(application_id=application_id, reminder_date=day, reminder_type=kind)
            with session_scope(engine) as session:
                service.add_reminder(session, USER, data)
            flash("Reminder added.")
        except ValueError as error:
            show_error(error)

    for name, items in groups.items():
        st.subheader(f"{name} ({len(items)})")
        for reminder_id, application_id, kind, day in items:
            text, done, remove = st.columns([4, 1, 1])
            text.write(f"**{kind}**, {day:%d %b %Y}: {applications[application_id]}")
            if done.button("Done", key=f"done_{reminder_id}"):
                with session_scope(engine) as session:
                    service.complete_reminder(session, USER, reminder_id)
                flash("Reminder completed.")
            if remove.button("Delete", key=f"delete_{reminder_id}"):
                with session_scope(engine) as session:
                    service.delete_reminder(session, USER, reminder_id)
                flash("Reminder deleted.")
