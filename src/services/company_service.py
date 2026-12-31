"""Rules for companies."""
from sqlalchemy.orm import Session

from src.database.models import Company
from src.database.repositories import company_repository as repo
from src.utils.validators import CompanyInput


def create_company(session: Session, user_id: int, data: CompanyInput) -> Company:
    if repo.find_by_name(session, user_id, data.name):
        raise ValueError(f"Company '{data.name}' already exists.")
    return repo.add(session, Company(user_id=user_id, **data.model_dump()))


def list_companies(session: Session, user_id: int) -> list[Company]:
    return repo.list_all(session, user_id)


def _require(session: Session, user_id: int, company_id: int) -> Company:
    company = repo.get(session, user_id, company_id)
    if company is None:
        raise ValueError("Company not found.")
    return company


def update_company(session: Session, user_id: int, company_id: int, data: CompanyInput) -> Company:
    company = _require(session, user_id, company_id)
    same_name = repo.find_by_name(session, user_id, data.name)
    if same_name and same_name.id != company_id:
        raise ValueError(f"Company '{data.name}' already exists.")
    for field, value in data.model_dump().items():
        setattr(company, field, value)
    session.flush()
    return company


def delete_company(session: Session, user_id: int, company_id: int) -> None:
    company = _require(session, user_id, company_id)
    if company.applications:
        raise ValueError("Delete this company's applications first.")
    repo.delete(session, company)
