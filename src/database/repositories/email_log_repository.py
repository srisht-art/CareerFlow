"""Database queries for the email history."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import Application, EmailLog


def list_all(session: Session, user_id: int) -> list[EmailLog]:
    query = (
        select(EmailLog)
        .join(Application, EmailLog.application_id == Application.id)
        .where(Application.user_id == user_id)
        .order_by(EmailLog.sent_at.desc())
    )
    return list(session.scalars(query))
