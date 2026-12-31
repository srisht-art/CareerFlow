import pytest
from sqlalchemy import text

from config import Settings
from src.database.connection import build_engine, check_connection, session_scope


@pytest.fixture
def engine(tmp_path):
    """A throwaway database, so tests never touch your real data."""
    engine = build_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    yield engine
    engine.dispose()


def test_default_settings():
    settings = Settings(_env_file=None)
    assert settings.app_name == "CareerFlow"


def test_database_connects(engine):
    assert check_connection(engine)


def test_foreign_keys_are_on(engine):
    with engine.connect() as connection:
        assert connection.execute(text("PRAGMA foreign_keys")).scalar() == 1


def test_failed_session_is_rolled_back(engine):
    with session_scope(engine) as session:
        session.execute(text("CREATE TABLE item (name TEXT)"))

    with pytest.raises(RuntimeError):
        with session_scope(engine) as session:
            session.execute(text("INSERT INTO item VALUES ('x')"))
            raise RuntimeError("boom")

    with session_scope(engine) as session:
        assert session.execute(text("SELECT COUNT(*) FROM item")).scalar() == 0
