from datetime import date

from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service, company_service
from src.services.analytics_service import summarize
from src.utils.validators import ApplicationInput, CompanyInput


def test_no_applications(session):
    summary = summarize(session, USER)
    assert (summary.total, summary.response_rate, summary.interview_rate) == (0, 0.0, 0.0)


def test_rates_match_a_hand_count(session):
    company = company_service.create_company(session, USER, CompanyInput(name="Acme"))
    day = date(2026, 12, 30)  # a Wednesday
    for number, status in enumerate(["Saved", "Applied", "Applied", "Rejected", "Interview"]):
        application_service.create_application(session, USER, ApplicationInput(
            company_id=company.id, job_title=f"Role {number}", status=status,
            applied_date=None if status == "Saved" else day,
        ))

    summary = summarize(session, USER)
    assert (summary.total, summary.submitted) == (5, 4)
    assert summary.response_rate == 50.0  # Rejected + Interview out of 4
    assert summary.interview_rate == 25.0  # Interview out of 4
    assert summary.by_week == {date(2026, 12, 28): 4}
