import pytest
from pydantic import ValidationError

from src.database.setup import DEFAULT_USER_ID as USER, init_db
from src.services import company_service
from src.utils.validators import CompanyInput


def test_create_and_list(session):
    company_service.create_company(session, USER, CompanyInput(name="  Acme "))
    assert [c.name for c in company_service.list_companies(session, USER)] == ["Acme"]


def test_same_name_is_rejected(session):
    company_service.create_company(session, USER, CompanyInput(name="Acme"))
    with pytest.raises(ValueError):
        company_service.create_company(session, USER, CompanyInput(name="ACME"))


def test_bad_input_is_rejected():
    with pytest.raises(ValidationError):
        CompanyInput(name="   ")
    with pytest.raises(ValidationError):
        CompanyInput(name="Acme", website="acme.com")


def test_init_db_can_run_twice(db_engine):
    init_db(db_engine)
