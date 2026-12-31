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
