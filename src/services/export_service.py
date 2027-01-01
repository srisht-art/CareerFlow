"""CSV export and import, and database backup."""
import csv
import io
import sqlite3
import tempfile
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from src.services import application_service, company_service
from src.utils.validators import ApplicationInput, CompanyInput

COLUMNS = ("company", "job_title", "job_url", "salary", "status", "applied_date")
RISKY = ("=", "+", "-", "@")  # spreadsheets may run these as formulas
MAX_ROWS = 1000


def _safe(value) -> str:
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(RISKY) else text


def _restore(value: str | None) -> str:
    value = (value or "").strip()
    return value[1:] if value.startswith("'") and value[1:].startswith(RISKY) else value


def export_csv(session: Session, user_id: int) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(COLUMNS)
    for a in application_service.list_applications(session, user_id):
        row = (a.company.name, a.job_title, a.job_url, a.salary, a.status, a.applied_date)
        writer.writerow([_safe(value) for value in row])
    return output.getvalue()


def import_csv(session: Session, user_id: int, content: bytes) -> tuple[int, list[str]]:
    """Returns how many rows were added and why others were skipped."""
    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        rows = list(reader)
    except (UnicodeDecodeError, csv.Error):
        raise ValueError("Could not read the file. Save it as 'CSV UTF-8' and try again.")
    if not {"company", "job_title"} <= set(reader.fieldnames or []):
        raise ValueError("The file needs 'company' and 'job_title' columns.")
    if len(rows) > MAX_ROWS:
        raise ValueError(f"Import at most {MAX_ROWS} rows at a time.")

    ids = {c.name.casefold(): c.id for c in company_service.list_companies(session, user_id)}
    added, problems = 0, []
    for number, row in enumerate(rows, start=2):  # row 1 is the header
        values = {column: _restore(row.get(column)) for column in COLUMNS}
        try:
            # Check the whole row before creating anything.
            company = CompanyInput(name=values.pop("company"))
            values["status"] = values["status"] or "Saved"
            values["applied_date"] = values["applied_date"] or None
            data = ApplicationInput(company_id=0, **values)
        except ValidationError as error:
            first = error.errors()[0]
            problems.append(f"Row {number}: {first['loc'][0]}: {first['msg']}")
            continue
        key = company.name.casefold()
        if key not in ids:
            ids[key] = company_service.create_company(session, user_id, company).id
        data.company_id = ids[key]
        if application_service.find_duplicate(session, user_id, data):
            problems.append(f"Row {number}: already saved, skipped")
            continue
        application_service.create_application(session, user_id, data)
        added += 1
    return added, problems


def backup_database(engine: Engine) -> bytes:
    """A consistent copy of the SQLite database."""
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "backup.db"
        source = engine.raw_connection()
        copy = sqlite3.connect(target)
        try:
            source.driver_connection.backup(copy)
        finally:
            copy.close()
            source.close()
        return target.read_bytes()
