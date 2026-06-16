from backend.agents.ats_agent import match_resume_to_job


def test_match_resume_to_job_basic():
    resume = "Python FastAPI Git Machine Learning project with REST API"
    jd = "Need Python, FastAPI, Docker, AWS, Git, REST APIs"
    result = match_resume_to_job(resume, jd)
    assert result["match_score"] > 50
    assert "Docker" in result["missing_skills"]
