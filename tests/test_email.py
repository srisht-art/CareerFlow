from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service, company_service
from src.services import email_service as service
from src.utils.validators import ApplicationInput, CompanyInput


@pytest.fixture
def application(session):
    company = company_service.create_company(session, USER, CompanyInput(name="R&D Labs"))
    data = ApplicationInput(
        company_id=company.id, job_title="Analyst", status="Applied",
        applied_date=date(2026, 12, 20),
    )
    return application_service.create_application(session, USER, data)


def test_draft_is_filled_in(session, application):
    subject, body = service.build_draft(session, USER, application.id, "Follow-up", "Asha")
    assert "Analyst" in subject
    assert "R&D Labs on 20 December 2026" in body
    assert "Dear Hiring Team" in body


def test_gmail_link_keeps_special_characters(application):
    link = service.gmail_link("a@b.com", "R&D", "Hello there")
    assert "su=R%26D" in link and "body=Hello%20there" in link


def test_only_valid_emails_are_logged(session, application):
    with pytest.raises(ValueError):
        service.log_sent(session, USER, application.id, "Follow-up", "wrong")
    service.log_sent(session, USER, application.id, "Follow-up", "hr@example.com")
    assert len(service.history(session, USER)) == 1


def _screen(path):
    from src.database.connection import build_engine
    from src.ui import emails

    emails.render(build_engine(f"sqlite:///{path}"))


def test_screen_shows_draft(session, db_engine, application):
    session.commit()
    path = db_engine.url.database.replace("\\", "/")
    screen = AppTest.from_function(_screen, args=(path,)).run(timeout=30)
    next(t for t in screen.text_input if t.label == "Your name").input("Asha").run()
    assert not screen.exception
    assert "R&D Labs" in screen.text_area[0].value
