# CareerFlow: project guide

## 1. What you are building
A local web app that tracks job applications, interviews and follow-ups, shows statistics,
and later drafts follow-up emails.

## 2. Tools (all free to use for this project)

| Tool | What it does here |
|---|---|
| Python 3.12+ | the language |
| VS Code | editor |
| GitHub Copilot Free | coding assistant, with a limited monthly allowance (optional) |
| Git + GitHub | version history and public portfolio |
| venv + pip | keeps this project's packages separate |
| Streamlit | web interface in pure Python |
| SQLite | database in one file, nothing to install |
| SQLAlchemy | talks to the database from Python |
| Pydantic / pydantic-settings, python-dotenv | validation and settings |
| Pytest | automated tests |
| Plotly (M3) | charts |
| Gmail API (M5, optional) | email drafts; free within Google's quotas |
| Streamlit Community Cloud (M7) | free hosting |

Two limits to know early:
- Free cloud hosting does not reliably keep a SQLite file. For M7 we either deploy a demo with
  sample data, or move to a free-tier PostgreSQL (Neon or Supabase). Never put real job data in a public demo.
- A Google OAuth app left in "Testing" mode needs you to sign in again about every 7 days.

## 3. Full folder structure (final)
The label shows the milestone that creates each item.

```
CareerFlow/
├── app.py                         M0
├── config.py                      M0
├── requirements.txt               M0
├── pytest.ini                     M0
├── README.md                      M0
├── .env.example                   M0
├── .env                           M0 (you create it; never committed)
├── .gitignore                     M0
├── .streamlit/config.toml         M0
├── data/.gitkeep                  M0 (careerflow.db appears here)
├── docs/
│   ├── PROJECT_GUIDE.md           M0
│   ├── PRD.md                     M0
│   ├── ARCHITECTURE.md            M0
│   ├── DATABASE_DESIGN.md         M0
│   ├── TEST_PLAN.md               M0
│   └── screenshots/               M7
├── src/
│   ├── __init__.py                M0
│   ├── database/
│   │   ├── __init__.py            M0
│   │   ├── connection.py          M0
│   │   ├── models.py              M1
│   │   └── repositories/
│   │       ├── __init__.py                 M1
│   │       ├── application_repository.py   M1
│   │       ├── company_repository.py       M1
│   │       ├── interview_repository.py     M4
│   │       ├── reminder_repository.py      M4
│   │       └── email_log_repository.py     M5
│   ├── services/
│   │   ├── __init__.py                     M1
│   │   ├── application_service.py          M1
│   │   ├── company_service.py              M1
│   │   ├── analytics_service.py            M3
│   │   ├── interview_service.py            M4
│   │   ├── reminder_service.py             M4
│   │   ├── email_service.py                M5
│   │   └── export_service.py               M6
│   ├── integrations/
│   │   ├── __init__.py                     M5
│   │   └── gmail_client.py                 M5
│   ├── ui/
│   │   ├── __init__.py            M0
│   │   ├── foundation.py          M0 (removed in M3)
│   │   ├── applications.py        M2
│   │   ├── companies.py           M2
│   │   ├── dashboard.py           M3
│   │   ├── interviews.py          M4
│   │   ├── reminders.py           M4
│   │   └── settings.py            M6
│   └── utils/
│       ├── __init__.py            M1
│       ├── validators.py          M1
│       └── helpers.py             when first needed
└── tests/
    ├── test_foundation.py         M0
    ├── test_companies.py          M1
    ├── test_applications.py       M1
    ├── test_analytics.py          M3
    ├── test_interviews.py         M4
    ├── test_reminders.py          M4
    ├── test_email.py              M5
    └── test_export.py             M6
```

## 4. Roadmap

| Milestone | Build | You learn | Done when |
|---|---|---|---|
| M0 Foundation | environment, config, database connection, Git | project setup | tests pass, app opens, code is on GitHub |
| M1 Data layer | models, CRUD, validation | ORM, relationships | records can be saved and read in tests |
| M2 Applications | forms, list, edit, delete, search, duplicates | Streamlit, business rules | you can manage real applications |
| M3 Dashboard | counts, charts, rates | data analysis | numbers match a hand count |
| M4 Interviews and reminders | scheduling, overdue list | date logic | overdue items show correctly |
| M5 Email | templates, drafts, Gmail OAuth | APIs, secrets | nothing sends without your approval |
| M6 Quality | errors, edge cases, CSV, backup | reliability | bad input never crashes the app |
| M7 Portfolio | deploy, README, screenshots, video | presentation | someone else can try it |

Your plan gave this project weeks 1-2: M0-M2 in week 1, M3-M7 in week 2. M5 is the one to drop if time runs short.

## 5. How every milestone works
1. I give you a small task or files.
2. You (or Copilot) add them.
3. You read the changes and ask about anything unclear.
4. You run the tests and the app.
5. You send me the output.
6. We fix problems, then you commit.

## 6. M0 step by step (Windows)

**Step 1: Install** Python 3.12 or newer (python.org, tick "Add python.exe to PATH"), Git (git-scm.com)
and VS Code with the Python extension.
Why: these run, version and edit the code.
Check in a new terminal: `py --version` and `git --version`.

**Step 2: Unzip and open.** Extract the zip, then in VS Code use File > Open Folder > `CareerFlow`
(the folder that directly contains `app.py`). Open Terminal > New Terminal.
Why: all commands assume you are in this folder.

**Step 3: Create a virtual environment.** `py -m venv .venv`
Why: a private set of packages, so other projects cannot break this one.

**Step 4: Install packages.** `.venv\Scripts\python -m pip install -r requirements.txt`
Why: installs the exact versions listed, so your setup matches mine.
(Calling Python by this path means you never need to "activate" anything.)
In VS Code: Ctrl+Shift+P > Python: Select Interpreter > the one in `.venv`.

**Step 5: Create your settings file.** `Copy-Item .env.example .env`
Why: `.env` holds your own values and stays off GitHub.

**Step 6: Test.** `.venv\Scripts\python -m pytest`
Why: proves the foundation works. Expect `4 passed`.

**Step 7: Run.** `.venv\Scripts\python -m streamlit run app.py`
Why: starts the local web app, normally at http://localhost:8501. Expect a green
"Database connection is working." Press Ctrl+C in the terminal to stop.
If Streamlit asks for an email, press Enter.

**Step 8: Read the code** in this order: `config.py`, `connection.py`, `foundation.py`, `app.py`,
`test_foundation.py`. Copilot prompt if stuck:
> Explain this file line by line to a beginner. Do not change any code.

**Step 9: Save with Git.**
```
git init
git add .
git status
git commit -m "M0: project foundation"
```
Why: a safe point to return to. Before committing, check `git status` does not list `.env` or `.venv`.
If Git asks who you are: `git config --global user.name "Your Name"` and
`git config --global user.email "you@example.com"`, then commit again.

**Step 10: Push to GitHub.** Create an empty repository named `careerflow` (no README), then:
```
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/careerflow.git
git push -u origin main
```
Why: backup, and recruiters can see it.

## 7. What each M0 file does

| File | Purpose |
|---|---|
| app.py | starts the app and connects the pieces |
| config.py | all settings in one place |
| src/database/connection.py | database engine, safe sessions, health check |
| src/ui/foundation.py | temporary status screen |
| tests/test_foundation.py | four checks on the above |
| pytest.ini | tells Pytest where tests and code are |
| requirements.txt | packages and versions |
| .env.example | template for settings |
| .gitignore | keeps secrets and local data off GitHub |
| .streamlit/config.toml | turns off Streamlit usage statistics |
| data/.gitkeep | keeps the empty data folder in Git |
| `__init__.py` files | mark folders as Python packages |

## 8. Common errors

| Error | Fix |
|---|---|
| `py` is not recognized | reinstall Python with PATH ticked, open a new terminal |
| `No module named ...` | use the `.venv\Scripts\python` commands; repeat step 4 |
| `requirements.txt` not found | you opened the wrong folder |
| port already in use | add `--server.port 8502` to the run command |
