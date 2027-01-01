"""Database queries for reminders."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import Application, Reminder


def list_all(session: Session, user_id: int) -> list[Reminder]:
    query = (
        select(Reminder)
        .join(Application, Reminder.application_id == Application.id)
        .where(Application.user_id == user_id)
        .order_by(Reminder.reminder_date)
    )
    return list(session.scalars(query))
