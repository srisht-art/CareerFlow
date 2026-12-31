"""Database queries for companies."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.database.models import Company


def add(session: Session, company: Company) -> Company:
    session.add(company)
    session.flush()  # sends the insert now, so company.id is filled in
    return company


def get(session: Session, user_id: int, company_id: int) -> Company | None:
    query = select(Company).where(Company.id == company_id, Company.user_id == user_id)
    return session.scalar(query)


def find_by_name(session: Session, user_id: int, name: str) -> Company | None:
    query = select(Company).where(
        Company.user_id == user_id, func.lower(Company.name) == name.lower()
    )
    return session.scalars(query).first()


def list_all(session: Session, user_id: int) -> list[Company]:
    query = select(Company).where(Company.user_id == user_id).order_by(Company.name)
    return list(session.scalars(query))


def delete(session: Session, company: Company) -> None:
    session.delete(company)
