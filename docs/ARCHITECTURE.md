# Architecture

    UI (src/ui)  ->  Services (src/services)  ->  Repositories  ->  SQLAlchemy  ->  SQLite

- UI only displays and collects input.
- Services hold the rules (duplicates, follow-up dates, statistics).
- Repositories are the only place that queries the database.

Why: each part can be tested alone, and Streamlit can later be swapped for FastAPI
without rewriting the rules.

Decisions: no login in the MVP; settings come from .env; secrets are never committed;
deploy only after local validation.
