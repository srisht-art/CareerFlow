# Database design (tables are built in M1)

| Table | Fields |
|---|---|
| users | id, name, email (unique), created_at |
| companies | id, user_id, name, website, location, notes, created_at |
| applications | id, user_id, company_id, job_title, job_url, salary, status, applied_date, created_at, updated_at |
| interviews | id, application_id, round_name, interview_date, outcome, notes |
| reminders | id, application_id, reminder_date, reminder_type, is_completed |
| email_logs | id, application_id, email_type, recipient, sent_at, status |

- One company has many applications.
- One application has many interviews, reminders and email logs.
- user_id exists now (one default user) so login can be added later.
- status is limited to the list in PRD.md.
