from __future__ import annotations

import json
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .agents.ats_agent import match_resume_to_job, optimize_bullets
from .agents.cover_letter_agent import generate_cover_letter
from .agents.github_agent import analyze_github
from .agents.interview_agent import evaluate_answer, generate_mock_interview
from .agents.job_search_agent import search_jobs
from .agents.resume_agent import analyze_resume, to_json
from .config import get_settings
from .database import Base, engine, get_db
from .models import Application, Job, Resume, User
from .schemas import (
    ApplicationCreate,
    ApplicationStatusUpdate,
    CoverLetterRequest,
    GitHubRequest,
    InterviewEvaluationRequest,
    InterviewRequest,
    JobSearchRequest,
    MatchRequest,
    OptimizeRequest,
    UserCreate,
)

settings = get_settings()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CareerPilot AI API",
    version="1.0.0",
    description="AI internship and job application agent backend.",
)

origins = ["*"] if settings.allowed_origins == "*" else [o.strip() for o in settings.allowed_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "ok", "product": "CareerPilot AI"}


@app.post("/users")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        return {
            "id": existing.id,
            "name": existing.name,
            "email": existing.email,
            "skills": existing.skills.split(",") if existing.skills else [],
            "preferred_roles": existing.preferred_roles.split(",") if existing.preferred_roles else [],
            "preferred_locations": existing.preferred_locations.split(",") if existing.preferred_locations else [],
        }
    user = User(
        name=payload.name,
        email=str(payload.email),
        skills=",".join(payload.skills),
        preferred_roles=",".join(payload.preferred_roles),
        preferred_locations=",".join(payload.preferred_locations),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "skills": payload.skills,
        "preferred_roles": payload.preferred_roles,
        "preferred_locations": payload.preferred_locations,
    }


@app.get("/dashboard/{user_id}")
def dashboard(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.id.desc()).first()
    apps = db.query(Application).filter(Application.user_id == user_id).all()
    resume_score = latest_resume.resume_score if latest_resume else 72
    github_score = 83
    ats_score = 88 if latest_resume else 70
    career_score = round((resume_score + github_score + ats_score) / 3, 1)
    statuses = {}
    for app_item in apps:
        statuses[app_item.status] = statuses.get(app_item.status, 0) + 1
    return {
        "name": user.name,
        "resume_score": resume_score,
        "github_score": github_score,
        "ats_score": ats_score,
        "career_score": career_score,
        "applications": len(apps),
        "status_counts": statuses,
        "recommended_actions": [
            "Add Docker/AWS keywords if they are truthful for your skills.",
            "Add deployment links to at least two projects.",
            "Apply to 5 high-match internships this week.",
        ],
    }


@app.post("/resume/analyze")
async def resume_analyze(user_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    result = analyze_resume(file.filename or "resume.pdf", content)
    resume = Resume(
        user_id=user_id,
        filename=file.filename or "resume",
        resume_text=result["text"],
        resume_score=result["score"],
        extracted_json=to_json(result["extracted"]),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return {
        "resume_id": resume.id,
        "resume_score": result["score"],
        "extracted": result["extracted"],
        "recommendations": result["recommendations"],
        "resume_text": result["text"],
    }


@app.get("/resume/latest/{user_id}")
def latest_resume(user_id: int, db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.id.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    return {
        "resume_id": resume.id,
        "filename": resume.filename,
        "resume_score": resume.resume_score,
        "extracted": json.loads(resume.extracted_json or "{}"),
        "resume_text": resume.resume_text,
    }


@app.post("/github/analyze")
def github_analyze(payload: GitHubRequest):
    return analyze_github(payload.github_url)


@app.post("/jobs/search")
def jobs_search(payload: JobSearchRequest, db: Session = Depends(get_db)):
    jobs = search_jobs(payload.role, payload.location, payload.experience, payload.limit)
    stored_jobs = []
    for item in jobs:
        job = Job(
            title=item["title"],
            company=item["company"],
            location=item.get("location", payload.location),
            salary=item.get("salary", "Not listed"),
            url=item.get("url", ""),
            description=item.get("description", ""),
            source=item.get("source", "demo"),
        )
        db.add(job)
        db.flush()
        stored_jobs.append({**item, "id": job.id, "match_score": item.get("match_score", 0)})
    db.commit()
    return {"count": len(stored_jobs), "jobs": stored_jobs}


@app.post("/ats/match")
def ats_match(payload: MatchRequest):
    return match_resume_to_job(payload.resume_text, payload.job_description)


@app.post("/ats/optimize")
def ats_optimize(payload: OptimizeRequest):
    return {"items": optimize_bullets(payload.resume_bullets, payload.job_description)}


@app.post("/cover-letter/generate")
def cover_letter(payload: CoverLetterRequest):
    return {"cover_letter": generate_cover_letter(payload.candidate_name, payload.role, payload.company, payload.resume_summary, payload.job_description)}


@app.post("/interview/questions")
def interview_questions(payload: InterviewRequest):
    return generate_mock_interview(payload.role, payload.skills, payload.difficulty)


@app.post("/interview/evaluate")
def interview_evaluate(payload: InterviewEvaluationRequest):
    return evaluate_answer(payload.question, payload.answer, payload.role)


@app.post("/applications")
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    job = Job(
        title=payload.job.title,
        company=payload.job.company,
        location=payload.job.location,
        salary=payload.job.salary,
        url=payload.job.url,
        description=payload.job.description,
        match_score=payload.job.match_score,
        source=payload.job.source,
    )
    db.add(job)
    db.flush()
    app_item = Application(user_id=payload.user_id, job_id=job.id, status=payload.status, notes=payload.notes)
    db.add(app_item)
    db.commit()
    db.refresh(app_item)
    return {"id": app_item.id, "status": app_item.status, "job": payload.job.model_dump()}


@app.get("/applications/{user_id}")
def list_applications(user_id: int, db: Session = Depends(get_db)):
    apps = db.query(Application).filter(Application.user_id == user_id).order_by(Application.id.desc()).all()
    return {
        "applications": [
            {
                "id": item.id,
                "status": item.status,
                "notes": item.notes,
                "job": {
                    "title": item.job.title,
                    "company": item.job.company,
                    "location": item.job.location,
                    "salary": item.job.salary,
                    "url": item.job.url,
                    "description": item.job.description,
                    "match_score": item.job.match_score,
                    "source": item.job.source,
                },
            }
            for item in apps
        ]
    }


@app.patch("/applications/{application_id}")
def update_application(application_id: int, payload: ApplicationStatusUpdate, db: Session = Depends(get_db)):
    app_item = db.query(Application).filter(Application.id == application_id).first()
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")
    app_item.status = payload.status
    app_item.notes = payload.notes
    db.commit()
    return {"id": app_item.id, "status": app_item.status, "notes": app_item.notes}
