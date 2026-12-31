"""Database engine, sessions and health check."""
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import Engine, create_engine, event, make_url, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session

from config import BASE_DIR, get_settings


class Base(DeclarativeBase):
    """Parent class for all models (added in M1)."""


def build_engine(database_url: str, echo: bool = False) -> Engine:
    url = make_url(database_url)
    is_sqlite = url.get_backend_name() == "sqlite"

    # Anchor a relative SQLite path to the project folder, so the same
    # database is used no matter where the command is run from.
    if is_sqlite and url.database and url.database != ":memory:":
        path = Path(url.database)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.parent.mkdir(parents=True, exist_ok=True)
        url = url.set(database=str(path))

    engine = create_engine(url, echo=echo)

    if is_sqlite:
        # SQLite ignores foreign keys unless each connection enables them.
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(dbapi_connection, _record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


@contextmanager
def session_scope(engine: Engine) -> Iterator[Session]:
    """Commit if everything worked, roll back if anything failed."""
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def check_connection(engine: Engine) -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        return False


def get_engine() -> Engine:
    settings = get_settings()
    return build_engine(settings.database_url, settings.sql_echo)
