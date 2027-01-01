"""Write follow-up and thank-you drafts."""
import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import email_service as service
from src.ui.common import TABLE_COLUMNS, application_choices, flash, show_error, show_flash


def render(engine) -> None:
    st.title("Emails")
    st.caption("CareerFlow writes the draft. You check it and send it.")
    show_flash()
    with session_scope(engine) as session:
        applications = application_choices(session, USER)
        history = [
            {"application": applications[log.application_id], "type": log.email_type,
             "recipient": log.recipient, "sent": log.sent_at}
            for log in service.history(session, USER)
        ]
    if not applications:
        st.info("Add an application first.")
        return

    chosen = st.selectbox("Application", applications, format_func=applications.get)
    kind = st.selectbox("Template", list(service.TEMPLATES))
    name = st.text_input("Your name")
    contact = st.text_input("Recruiter name (optional)")
    recipient = st.text_input("Recruiter email")

    if not name.strip():
        st.info("Enter your name to see the draft.")
    else:
        with session_scope(engine) as session:
            subject, body = service.build_draft(session, USER, chosen, kind, name, contact)
        # A new key for new inputs makes the draft refresh when they change.
        key = f"{chosen}_{kind}_{name}_{contact}"
        subject = st.text_input("Subject", subject, key=f"subject_{key}")
        body = st.text_area("Message", body, height=260, key=f"body_{key}")
        st.link_button("Open in Gmail", service.gmail_link(recipient.strip(), subject, body))
        if st.button("I sent this email"):
            try:
                with session_scope(engine) as session:
                    service.log_sent(session, USER, chosen, kind, recipient)
                flash("Saved to email history.")
            except ValueError as error:
                show_error(error)

    st.subheader("History")
    if history:
        st.dataframe(history, hide_index=True, column_config=TABLE_COLUMNS)
    else:
        st.info("No emails recorded yet.")
