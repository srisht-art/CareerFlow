import pytest
from streamlit.testing.v1 import AppTest

from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service as apps
from src.services import company_service as companies
from src.utils.validators import ApplicationInput, CompanyInput


@pytest.fixture
def data(session):
    company = companies.create_company(session, USER, CompanyInput(name="Acme"))
    item = ApplicationInput(company_id=company.id, job_title="Data Analyst")
    apps.create_application(session, USER, item)
    return company, item


def test_duplicate_ignores_capitals(session, data):
    company, _ = data
    again = ApplicationInput(company_id=company.id, job_title="data analyst")
    assert apps.find_duplicate(session, USER, again)


def test_search_and_filter(session, data):
    assert len(apps.search_applications(session, USER, "acme")) == 1
    assert apps.search_applications(session, USER, "zzz") == []
    assert apps.search_applications(session, USER, status="Offer") == []


def test_company_with_applications_is_kept(session, data):
    with pytest.raises(ValueError):
        companies.delete_company(session, USER, data[0].id)


def _screen(path):
    from src.database.connection import build_engine
    from src.database.setup import init_db
    from src.ui import applications, companies

    engine = build_engine(f"sqlite:///{path}")
    init_db(engine)
    applications.render(engine)
    companies.render(engine)


def test_screens_load(db_engine):
    screen = AppTest.from_function(_screen, args=(db_engine.url.database.replace("\\", "/"),))
    assert not screen.run(timeout=30).exception
