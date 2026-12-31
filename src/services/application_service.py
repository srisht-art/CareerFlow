"""Rules for job applications."""
from sqlalchemy.orm import Session

from src.database.models import Application
from src.database.repositories import application_repository as repo
from src.database.repositories import company_repository
from src.utils.validators import ApplicationInput


def _require_company(session: Session, user_id: int, company_id: int) -> None:
    if company_repository.get(session, user_id, company_id) is None:
        raise ValueError("Company not found.")


def _require_application(session: Session, user_id: int, application_id: int) -> Application:
    application = repo.get(session, user_id, application_id)
    if application is None:
        raise ValueError("Application not found.")
    return application


def create_application(session: Session, user_id: int, data: ApplicationInput) -> Application:
    _require_company(session, user_id, data.company_id)
    return repo.add(session, Application(user_id=user_id, **data.model_dump()))


def update_application(
    session: Session, user_id: int, application_id: int, data: ApplicationInput
) -> Application:
    application = _require_application(session, user_id, application_id)
    _require_company(session, user_id, data.company_id)
    for field, value in data.model_dump().items():
        setattr(application, field, value)
    session.flush()
    return application


def list_applications(session: Session, user_id: int) -> list[Application]:
    return repo.list_all(session, user_id)


def delete_application(session: Session, user_id: int, application_id: int) -> None:
    repo.delete(session, _require_application(session, user_id, application_id))
