"""
Core, explainable matching engine. Produces the overall resume<->job score
programmatically from weighted sub-scores. No LLM is used to invent a
percentage — every number here is derived from TF-IDF/cosine similarity,
skill-set overlap, or rule-based checks, per the required transparency.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings
from app.services.skill_extractor import flat_skill_set, skill_proficiency, extract_keywords

settings = get_settings()


def _cosine_score(text_a: str, text_b: str) -> float:
    if not text_a.strip() or not text_b.strip():
        return 0.0
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform([text_a, text_b])
        sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(sim) * 100, 1)
    except ValueError:
        return 0.0


def _skill_match(resume_text: str, job_text: str) -> tuple[float, list[str], list[str], list[dict]]:
    resume_skills = flat_skill_set(resume_text)
    job_skills = flat_skill_set(job_text)

    if not job_skills:
        return 100.0, sorted(resume_skills), [], []

    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    partial = []
    for skill in matched:
        level = skill_proficiency(resume_text, skill)
        if level != "Strong":
            partial.append({"skill": skill, "level": level})

    score = round((len(matched) / len(job_skills)) * 100, 1) if job_skills else 100.0
    return score, matched, missing, partial


def _experience_match(resume_text: str, job_text: str) -> float:
    """Compares years-of-experience signal and role-keyword overlap."""
    import re
    resume_years = re.findall(r"(\d+)\+?\s*years?", resume_text.lower())
    job_years = re.findall(r"(\d+)\+?\s*years?", job_text.lower())

    years_score = 70.0
    if job_years:
        required = max(int(y) for y in job_years)
        candidate = max((int(y) for y in resume_years), default=0)
        if candidate >= required:
            years_score = 100.0
        elif required > 0:
            years_score = round(min(candidate / required, 1.0) * 100, 1)

    keyword_overlap = _cosine_score(resume_text, job_text)
    return round((years_score * 0.5) + (keyword_overlap * 0.5), 1)


def _education_match(resume_text: str, job_text: str) -> float:
    degree_terms = ["bachelor", "master", "phd", "b.tech", "m.tech", "msc", "bsc", "mba", "b.sc", "m.sc"]
    job_low = job_text.lower()
    requires_degree = any(t in job_low for t in degree_terms)
    resume_low = resume_text.lower()
    has_degree = any(t in resume_low for t in degree_terms)

    if not requires_degree:
        return 100.0
    return 100.0 if has_degree else 40.0


def _project_relevance(resume_text: str, job_text: str) -> float:
    return _cosine_score(resume_text, job_text)


def _certification_match(resume_text: str, job_text: str) -> float:
    job_keywords = set(extract_keywords(job_text, top_n=40))
    cert_markers = ["certified", "certification", "certificate"]
    if not any(m in job_text.lower() for m in cert_markers):
        return 100.0
    resume_keywords = set(extract_keywords(resume_text, top_n=60))
    overlap = job_keywords & resume_keywords
    return round(min(len(overlap) / 5, 1.0) * 100, 1)


def compute_match(resume_text: str, job_text: str) -> dict:
    skill_score, matched_skills, missing_skills, partial_skills = _skill_match(resume_text, job_text)
    experience_score = _experience_match(resume_text, job_text)
    education_score = _education_match(resume_text, job_text)
    keyword_score = _cosine_score(resume_text, job_text)
    project_score = _project_relevance(resume_text, job_text)
    certification_score = _certification_match(resume_text, job_text)

    overall = (
        settings.weight_skills * skill_score
        + settings.weight_experience * experience_score
        + settings.weight_education * education_score
        + settings.weight_keywords * keyword_score
        + settings.weight_projects * project_score
        + settings.weight_certifications * certification_score
    )

    return {
        "overall_score": round(overall, 1),
        "skill_score": skill_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "keyword_score": keyword_score,
        "project_score": project_score,
        "certification_score": certification_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "partial_skills": partial_skills,
        "weights": {
            "skills": settings.weight_skills,
            "experience": settings.weight_experience,
            "education": settings.weight_education,
            "keywords": settings.weight_keywords,
            "projects": settings.weight_projects,
            "certifications": settings.weight_certifications,
        },
    }
