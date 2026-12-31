"""Shared test setup: a fresh temporary database for each test."""
import pytest

from src.database.connection import build_engine, session_scope
from src.database.setup import init_db


@pytest.fixture
def db_engine(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'm1.db').as_posix()}")
    init_db(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(db_engine):
    with session_scope(db_engine) as session:
        yield session
