# CareerFlow

A job application tracker built with Python, Streamlit and SQLite.

## Features
- Companies and applications with search, status filter and duplicate warning
- Dashboard: status chart, weekly timeline, response and interview rates
- Interview rounds and follow-up reminders with an overdue list
- Follow-up and thank-you email drafts that open in Gmail (you press Send)
- CSV import and export, database backup

## Architecture
    Streamlit screens -> services (rules) -> repositories (queries) -> SQLAlchemy -> SQLite

Six tables: users, companies, applications, interviews, reminders, email_logs.

## Run locally (Windows PowerShell)
    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    Copy-Item .env.example .env
    .venv\Scripts\python -m pytest
    .venv\Scripts\python -m streamlit run app.py

## Limitations
- Single user, no login
- Reminders appear inside the app only
- No Gmail API integration
- The hosted demo uses fake data and may reset at any time
