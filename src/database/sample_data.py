"""Fake data for the public demo. Every company and address here is invented."""
from datetime import date, datetime, timedelta

from sqlalchemy import Engine

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service, company_service
from src.services import interview_service, reminder_service
from src.utils.validators import ApplicationInput, CompanyInput, InterviewInput, ReminderInput

SAMPLES = (  # company, job title, status, days since applying
    ("Demo Analytics", "Data Analyst", "Interview", 20),
    ("Sample Systems", "Software Engineer", "Applied", 12),
    ("Example Labs", "Product Analyst", "Rejected", 25),
    ("Placeholder Tech", "Support Engineer", "Screening", 9),
    ("Mock Retail", "Operations Analyst", "Offer", 35),
    ("Fiction Works", "Junior Developer", "Saved", None),
    ("Test Logistics", "Business Analyst", "Applied", 3),
)


def seed_demo_data(engine: Engine) -> None:
    """Adds samples only when the database has no companies."""
    with session_scope(engine) as session:
        if company_service.list_companies(session, USER):
            return
        today = date.today()
        for company_name, title, status, days in SAMPLES:
            company = company_service.create_company(
                session, USER, CompanyInput(name=company_name)
            )
            application = application_service.create_application(session, USER, ApplicationInput(
                company_id=company.id, job_title=title, status=status,
                applied_date=today - timedelta(days=days) if days else None,
            ))
            if status == "Interview":
                interview_service.add_interview(session, USER, InterviewInput(
                    application_id=application.id, round_name="Technical round",
                    interview_date=datetime.combine(today + timedelta(days=3), datetime.min.time())
                    + timedelta(hours=11),
                ))
            if status == "Applied":
                reminder_service.add_reminder(session, USER, ReminderInput(
                    application_id=application.id, reminder_type="Follow-up",
                    reminder_date=today - timedelta(days=days - 7),
                ))
