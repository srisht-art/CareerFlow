"""Numbers for the dashboard. No Streamlit here, so it is easy to test."""
from collections import Counter
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import STATUSES, Interview
from src.database.repositories import application_repository

REPLIED = {"Screening", "Interview", "Offer", "Rejected"}
REACHED_INTERVIEW = {"Interview", "Offer"}


@dataclass
class Summary:
    total: int
    submitted: int
    response_rate: float  # percentage of submitted applications
    interview_rate: float  # percentage of submitted applications
    by_status: dict[str, int]
    by_week: dict  # Monday of the week -> number of applications
    missing_date: int


def _percent(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def summarize(session: Session, user_id: int) -> Summary:
    applications = application_repository.list_all(session, user_id)
    interviewed_ids = set(session.scalars(select(Interview.application_id)))

    # "Saved" was never sent. "Withdrawn" counts only if it has an applied date.
    submitted = [
        a for a in applications
        if a.status != "Saved" and (a.status != "Withdrawn" or a.applied_date)
    ]
    replied = [a for a in submitted if a.status in REPLIED or a.id in interviewed_ids]
    interviewed = [
        a for a in submitted if a.status in REACHED_INTERVIEW or a.id in interviewed_ids
    ]

    counts = Counter(a.status for a in applications)
    weeks = Counter(
        a.applied_date - timedelta(days=a.applied_date.weekday())
        for a in submitted if a.applied_date
    )
    return Summary(
        total=len(applications),
        submitted=len(submitted),
        response_rate=_percent(len(replied), len(submitted)),
        interview_rate=_percent(len(interviewed), len(submitted)),
        by_status={s: counts[s] for s in STATUSES},
        by_week=dict(sorted(weeks.items())),
        missing_date=sum(1 for a in submitted if not a.applied_date),
    )
