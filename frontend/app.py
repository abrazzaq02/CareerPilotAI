from __future__ import annotations

import os
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(42,58,92,0.45), transparent 32%),
                radial-gradient(circle at top right, rgba(26,42,71,0.55), transparent 28%),
                linear-gradient(180deg, #0f1e3d 0%, #1a2a47 100%);
            color: #e0e0e0;
        }
        section[data-testid="stSidebar"] {
            background: rgba(26,42,71,0.95);
            border-right: 1px solid #3a4a6c;
            box-shadow: 8px 0 30px rgba(0,0,0,0.3);
        }
        .hero {
            position: relative;
            overflow: hidden;
            padding: 34px 36px;
            border-radius: 30px;
            background: rgba(42,58,92,0.6);
            border: 1px solid rgba(58,74,108,0.8);
            box-shadow: 0 24px 80px rgba(0,0,0,0.3);
            animation: fadeUp 0.7s ease both;
        }
        .hero:before {
            content: "";
            position: absolute;
            top: -90px;
            right: -90px;
            width: 280px;
            height: 280px;
            border-radius: 100%;
            background: linear-gradient(135deg, rgba(90,122,172,0.15), rgba(26,42,71,0));
            animation: floatOrb 7s ease-in-out infinite;
        }
        .eyebrow {
            color: #a0b8d8;
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }
        .hero-title {
            font-size: 46px;
            line-height: 1.05;
            font-weight: 850;
            letter-spacing: -0.045em;
            color: #ffffff;
            margin: 10px 0 12px;
        }
        .hero-subtitle {
            color: #d0d8e8;
            font-size: 17px;
            max-width: 760px;
            line-height: 1.65;
        }
        .metric-card {
            padding: 22px;
            border-radius: 24px;
            background: rgba(42,58,92,0.5);
            border: 1px solid rgba(58,74,108,0.8);
            box-shadow: 0 20px 50px rgba(0,0,0,0.3);
            transition: transform .25s ease, box-shadow .25s ease;
            animation: fadeUp 0.75s ease both;
        }
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 28px 70px rgba(0,0,0,0.4);
        }
        .metric-label { color: #a0b8d8; font-size: 13px; font-weight: 700; }
        .metric-value { color: #ffffff; font-size: 35px; font-weight: 850; margin-top: 8px; letter-spacing: -0.04em; }
        .soft-card {
            padding: 24px;
            border-radius: 24px;
            background: rgba(42,58,92,0.55);
            border: 1px solid rgba(58,74,108,0.8);
            box-shadow: 0 18px 55px rgba(0,0,0,0.3);
            animation: fadeUp 0.6s ease both;
        }
        .job-card {
            padding: 22px 24px;
            border-radius: 22px;
            background: rgba(42,58,92,0.4);
            border: 1px solid rgba(58,74,108,0.8);
            margin-bottom: 14px;
            box-shadow: 0 14px 35px rgba(0,0,0,0.2);
            transition: all .22s ease;
        }
        .job-card:hover { transform: translateY(-3px); border-color: #5a7aac; }
        .pill {
            display: inline-block;
            padding: 7px 11px;
            margin: 4px 5px 4px 0;
            border-radius: 999px;
            background: rgba(58,74,108,0.6);
            border: 1px solid rgba(90,122,172,0.7);
            color: #d0d8e8;
            font-size: 12px;
            font-weight: 650;
        }
        .status-dot {
            width: 10px; height: 10px; border-radius: 50%; background: #5a7aac; display: inline-block; margin-right: 8px;
            animation: pulse 1.8s ease-in-out infinite;
        }
        .section-title {
            font-size: 24px;
            font-weight: 820;
            color: #ffffff;
            letter-spacing: -0.03em;
            margin-bottom: 8px;
        }
        .muted { color: #a0b8d8; font-size: 14px; }
        div.stButton > button {
            border-radius: 14px;
            border: 1px solid #5a7aac;
            background: linear-gradient(135deg, #1a3a5c 0%, #2a4a7c 100%);
            color: #ffffff;
            font-weight: 750;
            padding: 0.65rem 1.1rem;
            box-shadow: 0 12px 30px rgba(26,58,92,0.4);
            transition: all .2s ease;
        }
        div.stButton > button:hover { transform: translateY(-2px); background: linear-gradient(135deg, #2a4a7c 0%, #3a5a9c 100%); color: #fff; border-color: #7a9acc; }
        div[data-testid="stFileUploader"] section {
            border-radius: 22px !important;
            border: 1.5px dashed #5a7aac !important;
            background: rgba(42,58,92,0.3) !important;
        }
        input, textarea, [data-baseweb="input"] { border-radius: 14px !important; }
        @keyframes fadeUp { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes floatOrb { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-16px,18px) scale(1.08); } }
        @keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .4; transform: scale(.8); } }
        </style>
        """,
        unsafe_allow_html=True,
    )


def api(method: str, path: str, **kwargs: Any) -> Any:
    try:
        response = requests.request(method, f"{BACKEND_URL}{path}", timeout=40, **kwargs)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        st.error(f"Backend connection failed: {exc}")
        st.info("Run backend first: uvicorn backend.main:app --reload --port 8000")
        return None


def score_ring(score: float, title: str) -> go.Figure:
    fig = go.Figure(
        data=[go.Pie(values=[score, 100 - score], hole=0.74, textinfo="none", sort=False)]
    )
    fig.update_layout(
        height=220,
        margin=dict(l=10, r=10, t=20, b=20),
        showlegend=False,
        annotations=[dict(text=f"<b>{score:.0f}</b><br><span style='font-size:12px'>{title}</span>", x=0.5, y=0.5, showarrow=False)],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def metric_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="muted">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def soft_header(title: str, subtitle: str = "") -> None:
    st.markdown(f"<div class='section-title'>{title}</div><div class='muted'>{subtitle}</div>", unsafe_allow_html=True)


def init_state() -> None:
    st.session_state.setdefault("user_id", 1)
    st.session_state.setdefault("name", "Raza")
    st.session_state.setdefault("resume_text", "")
    st.session_state.setdefault("resume_summary", "Python, FastAPI, Machine Learning, LangChain, GitHub projects")
    st.session_state.setdefault("jobs", [])
    st.session_state.setdefault("selected_job", None)


inject_css()
init_state()

with st.sidebar:
    st.markdown("### ✦ CareerPilot AI")
    st.caption("AI Career Copilot Platform")
    st.divider()
    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Resume Analyzer",
            "GitHub Intelligence",
            "Internship Discovery",
            "ATS Optimizer",
            "Cover Letter Studio",
            "Interview Coach",
            "Application Tracker",
            "Settings",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("<span class='status-dot'></span>Backend target", unsafe_allow_html=True)
    st.caption(BACKEND_URL)


if page == "Dashboard":
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">AI-Powered Career Copilot</div>
            <div class="hero-title">Welcome back, {st.session_state.name} 👋</div>
            <div class="hero-subtitle">Find internships, improve your resume, match jobs, create cover letters, and track applications from one calm professional workspace.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    data = api("GET", f"/dashboard/{st.session_state.user_id}") or {
        "resume_score": 91,
        "ats_score": 88,
        "github_score": 83,
        "career_score": 87,
        "applications": 0,
        "recommended_actions": ["Upload resume", "Analyze GitHub", "Search internships"],
    }
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Resume Score", f"{data['resume_score']:.0f}/100", "Structure and impact")
    with c2: metric_card("ATS Score", f"{data['ats_score']:.0f}/100", "Keyword readiness")
    with c3: metric_card("GitHub Score", f"{data['github_score']:.0f}/100", "Portfolio quality")
    with c4: metric_card("Career Score", f"{data['career_score']:.0f}/100", "Overall readiness")

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("<div class='soft-card'>", unsafe_allow_html=True)
        soft_header("Recommended Actions", "Do these before applying to serious companies.")
        for item in data.get("recommended_actions", []):
            st.markdown(f"✓ {item}")
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown("<div class='soft-card'>", unsafe_allow_html=True)
        soft_header("Career Readiness")
        st.plotly_chart(score_ring(float(data["career_score"]), "Career Score"), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "Settings":
    soft_header("Candidate Profile", "Create or update the user profile used by the agents.")
    with st.form("profile"):
        name = st.text_input("Name", value=st.session_state.name)
        email = st.text_input("Email", value="raza@example.com")
        skills = st.text_area("Skills", value="Python, FastAPI, LangChain, Machine Learning")
        roles = st.text_area("Preferred Roles", value="AI Engineer Intern, Machine Learning Intern")
        locations = st.text_input("Preferred Locations", value="Remote")
        submitted = st.form_submit_button("Save Profile")
    if submitted:
        payload = {
            "name": name,
            "email": email,
            "skills": [s.strip() for s in skills.split(",") if s.strip()],
            "preferred_roles": [s.strip() for s in roles.split(",") if s.strip()],
            "preferred_locations": [s.strip() for s in locations.split(",") if s.strip()],
        }
        result = api("POST", "/users", json=payload)
        if result:
            st.session_state.user_id = result["id"]
            st.session_state.name = result["name"]
            st.success("Profile saved.")

elif page == "Resume Analyzer":
    soft_header("Resume Analyzer", "Upload a resume and extract skills, projects, education, score, and improvement actions.")
    uploaded = st.file_uploader("Drop resume here", type=["pdf", "docx", "txt"])
    if uploaded and st.button("Analyze Resume"):
        files = {"file": (uploaded.name, uploaded.getvalue(), uploaded.type)}
        result = api("POST", f"/resume/analyze?user_id={st.session_state.user_id}", files=files)
        if result:
            st.session_state.resume_text = result.get("resume_text", "")
            extracted = result.get("extracted", {})
            st.session_state.resume_summary = str(extracted)[:1200]
            st.success("Resume analyzed.")
            c1, c2 = st.columns([0.7, 1.3])
            with c1:
                st.plotly_chart(score_ring(result["resume_score"], "Resume"), use_container_width=True)
            with c2:
                st.markdown("#### Skills Detected")
                skills = extracted.get("skills", [])
                st.markdown(" ".join([f"<span class='pill'>{skill}</span>" for skill in skills]), unsafe_allow_html=True)
                st.markdown("#### Recommendations")
                for rec in result.get("recommendations", []):
                    st.markdown(f"- {rec}")
            with st.expander("Extracted Information"):
                st.json(extracted)

elif page == "GitHub Intelligence":
    soft_header("GitHub Intelligence", "Analyze portfolio quality, repositories, documentation, languages, and weak points.")
    github_url = st.text_input("GitHub URL", value="https://github.com/raza-dev")
    if st.button("Analyze GitHub"):
        result = api("POST", "/github/analyze", json={"github_url": github_url})
        if result:
            c1, c2, c3, c4 = st.columns(4)
            with c1: metric_card("Repositories", str(result["repositories"]), "Public projects")
            with c2: metric_card("Stars", str(result["stars"]), "Social proof")
            with c3: metric_card("README Quality", f"{result['readme_quality']}/100", "Documentation")
            with c4: metric_card("GitHub Score", f"{result['portfolio_score']}/100", "Portfolio readiness")
            left, right = st.columns(2)
            with left:
                st.markdown("#### Strengths")
                for item in result["strengths"]:
                    st.markdown(f"✓ {item}")
            with right:
                st.markdown("#### Weaknesses")
                for item in result["weaknesses"]:
                    st.markdown(f"✗ {item}")
            st.markdown("#### Languages")
            st.markdown(" ".join([f"<span class='pill'>{x}</span>" for x in result["languages"]]), unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(result.get("recent_repositories", [])), use_container_width=True)

elif page == "Internship Discovery":
    soft_header("Internship Discovery", "Search internships and save strong opportunities to your tracker.")
    col1, col2, col3 = st.columns(3)
    role = col1.text_input("Role", value="AI Engineer Intern")
    location = col2.text_input("Location", value="Remote")
    experience = col3.selectbox("Experience", ["Internship", "Entry Level", "Junior"])
    if st.button("Find Internships"):
        result = api("POST", "/jobs/search", json={"role": role, "location": location, "experience": experience, "limit": 10})
        if result:
            st.session_state.jobs = result["jobs"]
            st.success(f"Found {result['count']} matching opportunities.")

    for idx, job in enumerate(st.session_state.jobs):
        st.markdown(
            f"""
            <div class="job-card">
                <div style="font-size:21px;font-weight:820;color:#161616;">{job['title']}</div>
                <div class="muted">{job['company']} · {job['location']} · {job.get('salary','Not listed')}</div>
                <div style="margin-top:12px;color:#555;">{job['description'][:260]}...</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        b1, b2, b3 = st.columns([0.18, 0.18, 0.64])
        if b1.button("Use for ATS", key=f"ats_{idx}"):
            st.session_state.selected_job = job
            st.success("Selected for ATS Optimizer.")
        if b2.button("Save", key=f"save_{idx}"):
            payload = {"user_id": st.session_state.user_id, "job": job, "status": "Saved", "notes": "Saved from discovery"}
            api("POST", "/applications", json=payload)
            st.success("Saved to tracker.")

elif page == "ATS Optimizer":
    soft_header("ATS Optimizer", "Compare your resume with a job description and rewrite bullets for stronger matching.")
    selected = st.session_state.selected_job or {}
    resume_text = st.text_area("Resume Text", value=st.session_state.resume_text, height=220)
    job_description = st.text_area("Job Description", value=selected.get("description", "Paste job description here"), height=220)
    if st.button("Calculate ATS Match"):
        result = api("POST", "/ats/match", json={"resume_text": resume_text, "job_description": job_description})
        if result:
            c1, c2 = st.columns([0.6, 1.4])
            with c1:
                st.plotly_chart(score_ring(result["match_score"], "ATS Match"), use_container_width=True)
            with c2:
                st.markdown("#### Found Skills")
                st.markdown(" ".join([f"<span class='pill'>{x}</span>" for x in result["found_skills"]]), unsafe_allow_html=True)
                st.markdown("#### Missing Skills")
                st.markdown(" ".join([f"<span class='pill'>{x}</span>" for x in result["missing_skills"]]), unsafe_allow_html=True)
                st.markdown("#### Recommendations")
                for rec in result["recommendations"]:
                    st.markdown(f"- {rec}")

    st.divider()
    st.markdown("### Bullet Rewriter")
    bullets = st.text_area("Paste resume bullets, one per line", value="Built a chatbot.\nCreated a web application.", height=140)
    if st.button("Optimize Bullets"):
        result = api("POST", "/ats/optimize", json={"resume_bullets": bullets.splitlines(), "job_description": job_description})
        if result:
            for item in result["items"]:
                st.markdown("**Before**")
                st.code(item["before"])
                st.markdown("**After**")
                st.success(item["after"])

elif page == "Cover Letter Studio":
    soft_header("Cover Letter Studio", "Generate a tailored cover letter from your resume summary and selected job.")
    selected = st.session_state.selected_job or {"title": "AI Engineer Intern", "company": "NovaMind Labs", "description": "Python, FastAPI, AI APIs"}
    candidate = st.text_input("Candidate Name", value=st.session_state.name)
    role = st.text_input("Role", value=selected.get("title", "AI Engineer Intern"))
    company = st.text_input("Company", value=selected.get("company", "Company"))
    resume_summary = st.text_area("Resume Summary", value=st.session_state.resume_summary, height=120)
    jd = st.text_area("Job Description", value=selected.get("description", ""), height=160)
    if st.button("Generate Cover Letter"):
        result = api("POST", "/cover-letter/generate", json={"candidate_name": candidate, "role": role, "company": company, "resume_summary": resume_summary, "job_description": jd})
        if result:
            st.text_area("Generated Letter", value=result["cover_letter"], height=420)
            st.download_button("Download TXT", data=result["cover_letter"], file_name=f"{company}_{role}_cover_letter.txt")

elif page == "Interview Coach":
    soft_header("Interview Coach", "Generate mock interview questions and get feedback on your answer.")
    role = st.selectbox("Position", ["AI Engineer", "Machine Learning Intern", "Data Scientist", "Software Engineer"])
    skills = st.text_input("Skills", value="Python, FastAPI, Machine Learning, LangChain")
    if st.button("Generate Mock Interview"):
        result = api("POST", "/interview/questions", json={"role": role, "skills": [s.strip() for s in skills.split(",")], "difficulty": "Internship"})
        if result:
            st.session_state.questions = result["questions"]
    for i, q in enumerate(st.session_state.get("questions", []), 1):
        st.markdown(f"**Question {i}:** {q}")
    question = st.text_input("Question to evaluate", value=(st.session_state.get("questions", [""])[0] if st.session_state.get("questions") else "Explain your strongest AI project."))
    answer = st.text_area("Your Answer", height=150)
    if st.button("Evaluate Answer") and answer:
        result = api("POST", "/interview/evaluate", json={"question": question, "answer": answer, "role": role})
        if result:
            c1, c2, c3, c4 = st.columns(4)
            with c1: metric_card("Technical", f"{result['technical_accuracy']}/10")
            with c2: metric_card("Communication", f"{result['communication']}/10")
            with c3: metric_card("Confidence", f"{result['confidence']}/10")
            with c4: metric_card("Overall", f"{result['overall']}/10")
            st.info(result["feedback"])
            st.success(result["better_answer"])

elif page == "Application Tracker":
    soft_header("Application Tracker", "Kanban-style tracking for saved and submitted applications.")
    result = api("GET", f"/applications/{st.session_state.user_id}") or {"applications": []}
    apps = result["applications"]
    statuses = ["Saved", "Applied", "Interview Scheduled", "Assessment Pending", "Rejected", "Offer Received"]
    cols = st.columns(3)
    for idx, status in enumerate(statuses):
        with cols[idx % 3]:
            st.markdown(f"### {status}")
            for app_item in [a for a in apps if a["status"] == status]:
                job = app_item["job"]
                st.markdown(
                    f"""
                    <div class="job-card">
                        <b>{job['title']}</b><br>
                        <span class="muted">{job['company']} · {job['location']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                new_status = st.selectbox("Move to", statuses, index=statuses.index(status), key=f"move_{app_item['id']}")
                if st.button("Update", key=f"update_{app_item['id']}"):
                    api("PATCH", f"/applications/{app_item['id']}", json={"status": new_status, "notes": app_item.get("notes", "")})
                    st.rerun()
