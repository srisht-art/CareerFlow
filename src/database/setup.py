"""Creates missing tables and the single default user."""
from sqlalchemy import Engine

from src.database.connection import Base, session_scope
from src.database.models import User

DEFAULT_USER_ID = 1


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(engine)  # does nothing for tables that already exist
    with session_scope(engine) as session:
        if session.get(User, DEFAULT_USER_ID) is None:
            session.add(User(id=DEFAULT_USER_ID, name="Local User", email="local@careerflow.invalid"))
