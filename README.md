# CareerFlow

Intelligent job application tracker. Status: **M1 (data layer)**.

## Run (Windows PowerShell)

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    Copy-Item .env.example .env
    .venv\Scripts\python -m pytest
    .venv\Scripts\python -m streamlit run app.py

Full instructions: [docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md)
