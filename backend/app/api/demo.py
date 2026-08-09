"""
Demo mode: returns a bundled sample resume + job description so recruiters
can see the app's capabilities without uploading a real file. No auth
required for the sample-content endpoint itself.
"""
from fastapi import APIRouter
from app.services.resume_parser import parse_resume
from app.services.matching_engine import compute_match
from app.services.ats_analyzer import analyze_ats
from app.services.recommendation_engine import recommend_roles, generate_suggestions

router = APIRouter(prefix="/api/demo", tags=["demo"])

SAMPLE_RESUME_TEXT = """Aditi Sharma
aditi.sharma@example.com | +91 98765 43210
linkedin.com/in/aditisharma | github.com/aditisharma

EDUCATION
M.Sc. Computer Science, University of Leeds, 2025
CGPA: 3.7
B.Sc. Computer Science, Delhi University, 2023

SKILLS
Python, SQL, Git, FastAPI, PostgreSQL, Pandas, Scikit-learn, Docker, REST API

EXPERIENCE
Software Engineering Intern
BrightTech Solutions
Jun 2024 - Sep 2024
Built and maintained REST APIs using FastAPI and PostgreSQL for an internal analytics tool.
Automated a nightly ETL pipeline with Python, reducing manual reporting time by 6 hours per week.
Wrote unit tests with pytest, increasing backend test coverage from 40% to 78%.

PROJECTS
Resume Job Matcher
A Python/FastAPI web app that compares resumes against job descriptions using TF-IDF and cosine similarity.
Implemented skill-gap detection covering 80+ technical skills across 9 categories.

Student Attendance Predictor
Built a scikit-learn classification model to predict at-risk students from attendance and grade data with 84% accuracy on held-out test data.

CERTIFICATIONS
AWS Certified Cloud Practitioner
"""

SAMPLE_JOB_TITLE = "Python Backend Developer"
SAMPLE_JOB_COMPANY = "Nimbus Systems"
SAMPLE_JOB_DESCRIPTION = """We are looking for a Python Backend Developer to join our engineering team.

Requirements:
- 1+ years of experience building REST APIs with Python (FastAPI or Django)
- Strong SQL skills, ideally with PostgreSQL
- Experience with Docker and containerized deployments
- Familiarity with AWS or another cloud provider
- Experience with Kubernetes is a plus
- Bachelor's degree in Computer Science or related field
- Comfortable writing unit tests and working in a CI/CD environment
"""


@router.get("/sample")
def get_demo_sample():
    return {
        "resume_text": SAMPLE_RESUME_TEXT,
        "job_title": SAMPLE_JOB_TITLE,
        "job_company": SAMPLE_JOB_COMPANY,
        "job_description": SAMPLE_JOB_DESCRIPTION,
    }


@router.get("/analyze")
def demo_analyze():
    """Runs a full analysis on the bundled sample resume/job with no auth
    required, so the 'Try Demo' button on the landing page works instantly."""
    parsed = parse_resume(SAMPLE_RESUME_TEXT)
    match_result = compute_match(SAMPLE_RESUME_TEXT, SAMPLE_JOB_DESCRIPTION)
    ats_result = analyze_ats(SAMPLE_RESUME_TEXT, SAMPLE_JOB_DESCRIPTION, parsed)
    roles = recommend_roles(SAMPLE_RESUME_TEXT)
    suggestions = generate_suggestions(SAMPLE_RESUME_TEXT, SAMPLE_JOB_DESCRIPTION, match_result, ats_result)

    return {
        "job_title": SAMPLE_JOB_TITLE,
        "job_company": SAMPLE_JOB_COMPANY,
        "parsed_resume": parsed,
        "match": match_result,
        "ats": ats_result,
        "recommended_roles": roles,
        "suggestions": suggestions,
    }
