"""
Suggests job roles the candidate's resume is well-suited for, and produces
resume improvement suggestions. Purely derived from extracted resume data —
never fabricates skills or promises outcomes.
"""
from app.services.skill_extractor import flat_skill_set, SKILL_TAXONOMY

ROLE_PROFILES: dict[str, set[str]] = {
    "Python Developer": {"python", "django", "flask", "fastapi", "sql", "git", "postgresql"},
    "Backend Developer": {"python", "java", "node.js", "fastapi", "express", "postgresql", "mongodb", "docker", "git"},
    "Frontend Developer": {"javascript", "typescript", "react", "vue", "angular", "tailwind", "bootstrap", "git"},
    "Full Stack Developer": {"javascript", "react", "node.js", "python", "sql", "mongodb", "postgresql", "git"},
    "Data Analyst": {"sql", "excel", "python", "power bi", "tableau", "pandas", "data analysis", "statistics"},
    "Data Scientist": {"python", "pandas", "numpy", "scikit-learn", "machine learning", "statistics", "sql"},
    "ML Engineer": {"python", "tensorflow", "pytorch", "machine learning", "deep learning", "scikit-learn", "docker"},
    "DevOps Engineer": {"docker", "kubernetes", "aws", "terraform", "jenkins", "linux", "ci/cd", "ansible"},
    "Cloud Engineer": {"aws", "azure", "gcp", "docker", "kubernetes", "terraform", "linux"},
    "Software Engineer": {"python", "java", "c++", "git", "sql", "docker"},
}


def recommend_roles(resume_text: str, top_n: int = 5) -> list[dict]:
    resume_skills = flat_skill_set(resume_text)
    scored = []
    for role, required in ROLE_PROFILES.items():
        if not required:
            continue
        overlap = resume_skills & required
        pct = round((len(overlap) / len(required)) * 100, 1)
        if pct <= 0:
            continue
        scored.append({
            "role": role,
            "match_percentage": pct,
            "matched_skills": sorted(overlap),
            "reason": (
                f"Your resume shows {len(overlap)} of the {len(required)} core skills typically "
                f"associated with this role ({', '.join(sorted(overlap)) or 'none yet'})."
            ),
        })
    scored.sort(key=lambda r: -r["match_percentage"])
    return scored[:top_n]


def generate_suggestions(resume_text: str, job_text: str, match_result: dict, ats_result: dict) -> dict:
    suggestions = {
        "content": [],
        "skills": [],
        "keywords": [],
        "projects": [],
        "formatting": [],
        "achievements": [],
    }

    missing = match_result.get("missing_skills", [])
    if missing:
        suggestions["skills"].append(
            f"The job description emphasizes {', '.join(missing[:5])}. If you have real experience with "
            "any of these, make sure it's explicitly listed in your Skills section."
        )

    partial = match_result.get("partial_skills", [])
    for p in partial:
        if p["level"] == "Basic":
            suggestions["skills"].append(
                f"Your resume mentions '{p['skill']}' only briefly. Consider adding a specific example "
                f"of how you used it, if your experience with it is genuine and substantial."
            )

    if match_result.get("keyword_score", 0) < 60:
        suggestions["keywords"].append(
            "Overall keyword overlap with the job description is low. Review the posting and mirror its "
            "terminology where it truthfully matches your background (e.g. exact tool/framework names)."
        )

    if not ats_result.get("checks", {}).get("has_measurable_results"):
        suggestions["achievements"].append(
            "Add measurable outcomes to your project/experience bullets — for example response-time "
            "reduction, number of users, dataset size, or accuracy improvement — where truthful."
        )

    if match_result.get("project_score", 0) < 50:
        suggestions["projects"].append(
            "Your listed projects don't closely align with this job description. Consider highlighting "
            "projects (or aspects of them) that are more relevant to the role's core requirements."
        )

    for problem in ats_result.get("problems", []):
        if "section heading" in problem:
            suggestions["formatting"].append("Use clear, standard section headings (Experience, Education, Skills) so ATS parsers can read your resume correctly.")
        if "short" in problem or "long" in problem:
            suggestions["formatting"].append(problem)

    if not suggestions["content"]:
        suggestions["content"].append(
            "Tailor your summary/objective (if present) to reference the specific role and 2-3 of its "
            "top requirements, using only skills and experience you actually have."
        )

    # Drop empty categories
    return {k: v for k, v in suggestions.items() if v}
