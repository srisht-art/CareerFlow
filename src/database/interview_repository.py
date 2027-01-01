"""Database queries for interviews."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import Application, Interview


def list_all(session: Session, user_id: int) -> list[Interview]:
    query = (
        select(Interview)
        .join(Application, Interview.application_id == Application.id)
        .where(Application.user_id == user_id)
        .order_by(Interview.interview_date)
    )
    return list(session.scalars(query))
