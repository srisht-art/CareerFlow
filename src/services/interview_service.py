"""Rules for interviews."""
from sqlalchemy.orm import Session

from src.database.models import Interview
from src.database.repositories import application_repository
from src.database.repositories import interview_repository as repo
from src.utils.validators import InterviewInput


def add_interview(session: Session, user_id: int, data: InterviewInput) -> Interview:
    if application_repository.get(session, user_id, data.application_id) is None:
        raise ValueError("Application not found.")
    interview = Interview(**data.model_dump())
    session.add(interview)
    session.flush()
    return interview


def list_interviews(session: Session, user_id: int) -> list[Interview]:
    return repo.list_all(session, user_id)


def _require(session: Session, user_id: int, interview_id: int) -> Interview:
    for interview in repo.list_all(session, user_id):
        if interview.id == interview_id:
            return interview
    raise ValueError("Interview not found.")


def update_interview(
    session: Session, user_id: int, interview_id: int, data: InterviewInput
) -> None:
    interview = _require(session, user_id, interview_id)
    # The application an interview belongs to does not change.
    for field, value in data.model_dump(exclude={"application_id"}).items():
        setattr(interview, field, value)


def delete_interview(session: Session, user_id: int, interview_id: int) -> None:
    session.delete(_require(session, user_id, interview_id))
