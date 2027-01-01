import pytest

from src.database.setup import DEFAULT_USER_ID as USER
from src.services import application_service, company_service
from src.services import export_service as service


def load(session, text):
    return service.import_csv(session, USER, text.encode("utf-8"))


def test_good_rows_are_added_and_bad_rows_reported(session):
    added, problems = load(session, "company,job_title,status\nAcme,Analyst,Applied\n"
                                    "Beta,,Applied\nGamma,Dev,Maybe\nacme,analyst,Saved\n")
    assert added == 1
    assert len(problems) == 3
    # Bad rows must not leave empty companies behind.
    assert [c.name for c in company_service.list_companies(session, USER)] == ["Acme"]


def test_missing_columns(session):
    with pytest.raises(ValueError):
        load(session, "name,title\nA,B\n")


def test_unreadable_file(session):
    with pytest.raises(ValueError):
        service.import_csv(session, USER, b"\xff\xfe\x00bad")


def test_export_blocks_formulas_and_imports_back(session):
    load(session, "company,job_title\n=Acme,Analyst\n")
    text = service.export_csv(session, USER)
    assert "'=Acme" in text
    added, _ = load(session, text)
    assert added == 0  # recognised as the same application
    assert len(application_service.list_applications(session, USER)) == 1


def test_backup_is_a_database(db_engine):
    assert service.backup_database(db_engine).startswith(b"SQLite format 3")
