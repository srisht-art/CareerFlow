# Product requirements

**Problem:** job seekers lose track of applications and forget follow-ups.
**User (MVP):** one person, on their own computer. No login.

## Must have
- Add, edit, delete, search and filter applications
- Companies, interviews and follow-up reminders
- Duplicate application warning
- Dashboard: status counts, timeline, response and interview rates
- CSV import and export

## Later
- Email drafts and Gmail (sent only after the user approves)
- Cloud deployment, login, FastAPI + PostgreSQL

## Statuses
Saved, Applied, Screening, Interview, Offer, Rejected, Withdrawn

## Rate definitions
- Response rate = applications with any employer reply / applications submitted
- Interview rate = applications with at least one interview / applications submitted

## Done when
A user can manage the whole lifecycle, tests pass, and a stranger can run it from the README.
