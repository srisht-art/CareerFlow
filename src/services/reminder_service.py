"""Rules for follow-up reminders."""
from datetime import date

from sqlalchemy.orm import Session

from src.database.models import Reminder
from src.database.repositories import application_repository
from src.database.repositories import reminder_repository as repo
from src.utils.validators import ReminderInput


def add_reminder(session: Session, user_id: int, data: ReminderInput) -> Reminder:
    if application_repository.get(session, user_id, data.application_id) is None:
        raise ValueError("Application not found.")
    reminder = Reminder(**data.model_dump())
    session.add(reminder)
    session.flush()
    return reminder


def group_open_reminders(session: Session, user_id: int, today: date) -> dict[str, list[Reminder]]:
    groups = {"Overdue": [], "Due today": [], "Upcoming": []}
    for reminder in repo.list_all(session, user_id):
        if reminder.is_completed:
            continue
        if reminder.reminder_date < today:
            groups["Overdue"].append(reminder)
        elif reminder.reminder_date == today:
            groups["Due today"].append(reminder)
        else:
            groups["Upcoming"].append(reminder)
    return groups


def _require(session: Session, user_id: int, reminder_id: int) -> Reminder:
    for reminder in repo.list_all(session, user_id):
        if reminder.id == reminder_id:
            return reminder
    raise ValueError("Reminder not found.")


def complete_reminder(session: Session, user_id: int, reminder_id: int) -> None:
    _require(session, user_id, reminder_id).is_completed = True


def delete_reminder(session: Session, user_id: int, reminder_id: int) -> None:
    session.delete(_require(session, user_id, reminder_id))
