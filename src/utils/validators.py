"""Checks input before it reaches the database."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.database.models import STATUSES


class _Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("website", "job_url", check_fields=False)
    @classmethod
    def web_address(cls, value: str | None) -> str | None:
        if not value:
            return None
        if not value.startswith(("http://", "https://")):
            raise ValueError("must start with http:// or https://")
        return value


class CompanyInput(_Input):
    name: str = Field(min_length=1, max_length=150)
    website: str | None = Field(default=None, max_length=300)
    location: str | None = Field(default=None, max_length=150)
    notes: str | None = None


class ApplicationInput(_Input):
    company_id: int
    job_title: str = Field(min_length=1, max_length=150)
    job_url: str | None = Field(default=None, max_length=500)
    salary: str | None = Field(default=None, max_length=100)
    status: str = "Saved"
    applied_date: date | None = None

    @field_validator("status")
    @classmethod
    def known_status(cls, value: str) -> str:
        if value not in STATUSES:
            raise ValueError(f"must be one of: {', '.join(STATUSES)}")
        return value


class InterviewInput(_Input):
    application_id: int
    round_name: str = Field(min_length=1, max_length=100)
    interview_date: datetime | None = None
    outcome: Literal["Pending", "Passed", "Failed", "Cancelled"] = "Pending"
    notes: str | None = None


class ReminderInput(_Input):
    application_id: int
    reminder_date: date
    reminder_type: str = Field(min_length=1, max_length=50)
