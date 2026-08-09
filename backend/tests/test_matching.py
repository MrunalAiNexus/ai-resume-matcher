from app.services.matching_engine import compute_match
from app.services.skill_extractor import extract_skills, flat_skill_set
from app.services.ats_analyzer import analyze_ats
from app.services.resume_parser import parse_resume


RESUME = """
John Doe
john@example.com | +1 555 123 4567

SKILLS
Python, FastAPI, PostgreSQL, Docker, Git

EXPERIENCE
Backend Developer
Acme Corp
2022 - 2024
Built REST APIs with FastAPI serving 10,000 requests per day.
Reduced query latency by 40% through PostgreSQL index tuning.
"""

JOB = """
We need a Backend Developer with Python and FastAPI experience.
Must know PostgreSQL and Docker. Kubernetes is a plus.
Bachelor's degree required. 2+ years of experience.
"""


def test_skill_extraction_finds_known_skills():
    skills = flat_skill_set(RESUME)
    assert "python" in skills
    assert "fastapi" in skills
    assert "postgresql" in skills


def test_skill_extraction_no_false_positive_substring():
    # "java" should not match inside "javascript" incorrectly (word boundary)
    skills = flat_skill_set("I know javascript well")
    assert "java" not in skills
    assert "javascript" in skills


def test_compute_match_returns_all_subscores():
    result = compute_match(RESUME, JOB)
    for key in ["overall_score", "skill_score", "experience_score", "education_score", "keyword_score", "project_score", "certification_score"]:
        assert key in result
        assert 0 <= result[key] <= 100


def test_compute_match_identifies_missing_skill():
    result = compute_match(RESUME, JOB)
    assert "kubernetes" in result["missing_skills"]


def test_compute_match_weights_sum_to_one():
    result = compute_match(RESUME, JOB)
    total = sum(result["weights"].values())
    assert abs(total - 1.0) < 0.001


def test_empty_job_description_does_not_crash():
    result = compute_match(RESUME, "")
    assert result["overall_score"] >= 0


def test_ats_analyzer_flags_missing_contact_info():
    parsed = parse_resume("Some resume with no email or phone number at all, just text.")
    result = analyze_ats("Some resume with no email or phone number at all, just text.", JOB, parsed)
    assert result["score"] < 100
    assert len(result["problems"]) > 0


def test_ats_analyzer_rewards_good_resume():
    parsed = parse_resume(RESUME)
    result = analyze_ats(RESUME, JOB, parsed)
    assert result["checks"]["has_email"] is True
    assert result["checks"]["has_phone"] is True
