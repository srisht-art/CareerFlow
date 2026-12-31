import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from src.database.models import Application
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service as service
from src.services.company_service import create_company
from src.utils.validators import ApplicationInput, CompanyInput


@pytest.fixture
def company(session):
    return create_company(session, USER, CompanyInput(name="Acme"))


def make(company_id, **changes):
    return ApplicationInput(company_id=company_id, job_title="Analyst", **changes)


def test_create_update_delete(session, company):
    application = service.create_application(session, USER, make(company.id))
    assert application.status == "Saved"

    service.update_application(session, USER, application.id, make(company.id, status="Applied"))
    assert service.list_applications(session, USER)[0].status == "Applied"

    service.delete_application(session, USER, application.id)
    assert service.list_applications(session, USER) == []


def test_unknown_company(session):
    with pytest.raises(ValueError):
        service.create_application(session, USER, make(999))


def test_unknown_status(company):
    with pytest.raises(ValidationError):
        make(company.id, status="Maybe")


def test_database_also_rejects_bad_status(session, company):
    session.add(Application(user_id=USER, company_id=company.id, job_title="x", status="Maybe"))
    with pytest.raises(IntegrityError):
        session.flush()
    session.rollback()
