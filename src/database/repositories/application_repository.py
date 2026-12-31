"""Database queries for applications."""
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.database.models import Application


def add(session: Session, application: Application) -> Application:
    session.add(application)
    session.flush()
    return application


def get(session: Session, user_id: int, application_id: int) -> Application | None:
    query = select(Application).where(
        Application.id == application_id, Application.user_id == user_id
    )
    return session.scalar(query)


def list_all(session: Session, user_id: int) -> list[Application]:
    query = (
        select(Application)
        .options(selectinload(Application.company))
        .where(Application.user_id == user_id)
        .order_by(Application.id.desc())
    )
    return list(session.scalars(query))


def delete(session: Session, application: Application) -> None:
    session.delete(application)
