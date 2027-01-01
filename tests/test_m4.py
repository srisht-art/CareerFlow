from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service, company_service, interview_service, reminder_service
from src.utils.validators import ApplicationInput, CompanyInput, InterviewInput, ReminderInput

TODAY = date(2027, 1, 1)


@pytest.fixture
def application(session):
    company = company_service.create_company(session, USER, CompanyInput(name="Acme"))
    data = ApplicationInput(company_id=company.id, job_title="Analyst", status="Applied")
    return application_service.create_application(session, USER, data)


def remind(session, application_id, days):
    data = ReminderInput(
        application_id=application_id,
        reminder_date=TODAY + timedelta(days=days),
        reminder_type="Follow-up",
    )
    return reminder_service.add_reminder(session, USER, data)


def test_reminders_are_grouped(session, application):
    old = remind(session, application.id, -1)
    remind(session, application.id, 0)
    remind(session, application.id, 5)
    groups = reminder_service.group_open_reminders(session, USER, TODAY)
    assert [len(items) for items in groups.values()] == [1, 1, 1]

    reminder_service.complete_reminder(session, USER, old.id)
    assert reminder_service.group_open_reminders(session, USER, TODAY)["Overdue"] == []


def test_deleting_application_removes_its_interviews(session, application):
    data = InterviewInput(application_id=application.id, round_name="HR")
    interview_service.add_interview(session, USER, data)
    application_service.delete_application(session, USER, application.id)
    session.flush()
    assert interview_service.list_interviews(session, USER) == []


def test_unknown_application_is_rejected(session):
    with pytest.raises(ValueError):
        remind(session, 999, 0)


def _screens(path):
    from src.database.connection import build_engine
    from src.ui import interviews, reminders

    engine = build_engine(f"sqlite:///{path}")
    interviews.render(engine)
    reminders.render(engine)


def test_screens_load_with_data(session, db_engine, application):
    interview_service.add_interview(
        session, USER, InterviewInput(application_id=application.id, round_name="HR")
    )
    remind(session, application.id, -1)
    session.commit()
    path = db_engine.url.database.replace("\\", "/")
    screen = AppTest.from_function(_screens, args=(path,)).run(timeout=30)
    assert not screen.exception
