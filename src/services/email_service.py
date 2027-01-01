"""Email templates, drafts and history. Nothing here sends email."""
import re
from datetime import datetime
from urllib.parse import quote, urlencode

from sqlalchemy.orm import Session

from src.database.models import EmailLog
from src.database.repositories import application_repository
from src.database.repositories import email_log_repository as repo

TEMPLATES = {
    "Follow-up": (
        "Following up on my {job} application",
        "Dear {contact},\n\nI applied for the {job} role at {company}{when} and wanted to "
        "ask about the status of my application. I remain very interested.\n\n"
        "Thank you for your time.\n\nRegards,\n{name}",
    ),
    "Thank-you": (
        "Thank you: {job} interview",
        "Dear {contact},\n\nThank you for taking the time to speak with me about the {job} "
        "role at {company}. I enjoyed the conversation and remain very interested.\n\n"
        "Regards,\n{name}",
    ),
}


def build_draft(
    session: Session, user_id: int, application_id: int, kind: str, name: str, contact: str = ""
) -> tuple[str, str]:
    application = application_repository.get(session, user_id, application_id)
    if application is None:
        raise ValueError("Application not found.")
    if not name.strip():
        raise ValueError("Enter your name.")
    applied = application.applied_date
    values = {
        "job": application.job_title,
        "company": application.company.name,
        "contact": contact.strip() or "Hiring Team",
        "name": name.strip(),
        "when": f" on {applied:%d %B %Y}" if applied else "",
    }
    subject, body = TEMPLATES[kind]
    return subject.format(**values), body.format(**values)


def gmail_link(recipient: str, subject: str, body: str) -> str:
    """Opens a filled-in Gmail compose window. The user presses Send."""
    query = {"view": "cm", "fs": "1", "to": recipient, "su": subject, "body": body}
    return "https://mail.google.com/mail/?" + urlencode(query, quote_via=quote)


def log_sent(session: Session, user_id: int, application_id: int, kind: str, recipient: str) -> None:
    if application_repository.get(session, user_id, application_id) is None:
        raise ValueError("Application not found.")
    recipient = recipient.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", recipient):
        raise ValueError("Enter a valid recipient email address.")
    session.add(EmailLog(
        application_id=application_id, email_type=kind, recipient=recipient,
        sent_at=datetime.now(), status="Sent by user",
    ))
    session.flush()


def history(session: Session, user_id: int) -> list[EmailLog]:
    return repo.list_all(session, user_id)
