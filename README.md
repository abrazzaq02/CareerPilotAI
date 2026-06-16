# CareerPilot AI

AI-powered internship and job application agent with resume analysis, GitHub intelligence, job discovery, ATS matching, cover letter generation, interview coaching, and application tracking.

This is a portfolio-grade MVP designed to look like a real SaaS product, not a tutorial clone.

## Features

- Resume upload and parsing from PDF/DOCX/TXT
- Candidate profile extraction
- GitHub portfolio analysis with GitHub API or demo fallback
- Job discovery with API-ready structure and demo fallback
- Resume-job ATS matching
- Resume bullet optimization
- Cover letter generation
- Interview question generation and answer evaluation
- Application tracker
- Streamlit premium UI with animations
- FastAPI backend with SQLAlchemy database

## Tech Stack

- Frontend: Streamlit
- Backend: FastAPI
- Database: SQLite by default, PostgreSQL-ready through `DATABASE_URL`
- AI: OpenAI API-ready, with offline fallback responses
- APIs: GitHub API, JSearch/Adzuna placeholders

## Quick Start

### 1. Create environment

```bash
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Add API keys later. The project works in demo mode without keys.

### 3. Run backend

```bash
uvicorn backend.main:app --reload --port 8000
```

Open backend docs:

```text
http://localhost:8000/docs
```

### 4. Run frontend

Open a second terminal:

```bash
streamlit run frontend/app.py
```

## Folder Structure

```text
CareerPilotAI/
├── backend/
│   ├── agents/
│   ├── services/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── frontend/
│   └── app.py
├── assets/
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Portfolio Notes

To make this project internship-winning, record a 2-minute demo showing:

1. Upload resume
2. Analyze GitHub
3. Discover jobs
4. Match resume to a job
5. Generate cover letter
6. Track application

Add screenshots to the README after running it locally.

## Production Upgrade Ideas

- Add real user authentication pages
- Switch SQLite to PostgreSQL
- Add LangGraph orchestration
- Add background jobs with Celery/RQ
- Add Gmail API integration for draft emails
- Add browser automation only where terms of service allow it
- Add tests for agents and API endpoints
