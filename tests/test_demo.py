from src.database.sample_data import SAMPLES, seed_demo_data
from src.database.setup import DEFAULT_USER_ID as USER
from src.database.connection import session_scope
from src.services import application_service


def count(engine):
    with session_scope(engine) as session:
        return len(application_service.list_applications(session, USER))


def test_demo_data_is_added_once(db_engine):
    seed_demo_data(db_engine)
    seed_demo_data(db_engine)
    assert count(db_engine) == len(SAMPLES)


def test_demo_mode_is_off_by_default(monkeypatch):
    from config import Settings

    monkeypatch.delenv("DEMO_MODE", raising=False)
    assert Settings(_env_file=None).demo_mode is False
