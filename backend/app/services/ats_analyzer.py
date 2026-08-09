"""
ATS-style structural/keyword analysis of the resume, independent of the
job-matching score. Flags real, checkable issues only.
"""
import re
from app.services.skill_extractor import count_action_verbs, extract_keywords, flat_skill_set

REQUIRED_SECTIONS = ["experience", "education", "skills"]
CONTACT_CHECKS = ["email", "phone"]


def analyze_ats(resume_text: str, job_text: str, parsed_data: dict) -> dict:
    problems: list[str] = []
    checks: dict[str, bool] = {}
    score = 100.0

    low = resume_text.lower()

    # Contact info
    personal = parsed_data.get("personal_info", {})
    has_email = bool(personal.get("email"))
    has_phone = bool(personal.get("phone"))
    checks["has_email"] = has_email
    checks["has_phone"] = has_phone
    if not has_email:
        problems.append("No email address detected — recruiters and ATS systems rely on this to contact you.")
        score -= 10
    if not has_phone:
        problems.append("No phone number detected in the resume.")
        score -= 5

    # Section headings
    section_markers = {
        "experience": ["experience", "employment"],
        "education": ["education", "academic"],
        "skills": ["skills"],
    }
    missing_sections = []
    for section, markers in section_markers.items():
        if not any(m in low for m in markers):
            missing_sections.append(section)
    if missing_sections:
        problems.append(f"Missing standard section heading(s): {', '.join(missing_sections)}.")
        score -= 8 * len(missing_sections)

    # Keyword coverage vs job description
    job_skills = flat_skill_set(job_text)
    resume_skills = flat_skill_set(resume_text)
    missing_keywords = sorted(job_skills - resume_skills)
    if missing_keywords:
        preview = ", ".join(missing_keywords[:5])
        problems.append(f"Missing {len(missing_keywords)} important keyword(s) from the job description, e.g. {preview}.")
        score -= min(len(missing_keywords) * 2, 20)

    # Job title match
    job_keywords = extract_keywords(job_text, top_n=10)
    title_hint = job_keywords[0] if job_keywords else ""
    title_in_resume = title_hint in low if title_hint else True
    checks["title_alignment"] = title_in_resume
    if not title_in_resume:
        problems.append("The resume does not clearly reference the target job title or its core terminology.")
        score -= 5

    # Length check
    word_count = len(resume_text.split())
    checks["word_count"] = word_count
    if word_count < 150:
        problems.append("Resume content looks very short — ATS and recruiters may read this as incomplete.")
        score -= 10
    elif word_count > 1200:
        problems.append("Resume content is quite long; consider trimming to 1-2 pages of focused content.")
        score -= 5

    # Action verbs
    verb_count = count_action_verbs(resume_text)
    checks["action_verb_count"] = verb_count
    if verb_count < 3:
        problems.append("Few strong action verbs detected (e.g. built, led, optimized) — bullet points may read as passive.")
        score -= 5

    # Measurable results
    has_numbers = bool(re.search(r"\d+%|\$\d+|\b\d{2,}\b", resume_text))
    checks["has_measurable_results"] = has_numbers
    if not has_numbers:
        problems.append("Project/experience descriptions lack measurable results (numbers, percentages, metrics).")
        score -= 8

    # Excessive formatting artifacts that often break ATS parsing
    weird_chars = len(re.findall(r"[│┤┌┐└┘▪●◆★]", resume_text))
    if weird_chars > 5:
        problems.append("Resume text contains graphical characters/tables that some ATS parsers cannot read reliably.")
        score -= 5

    score = max(0.0, min(100.0, round(score, 1)))

    suggestions = []
    if missing_keywords:
        suggestions.append(
            f"If you genuinely have experience with {', '.join(missing_keywords[:3])}, add them explicitly — "
            "otherwise consider whether they're worth learning before applying."
        )
    if not has_numbers:
        suggestions.append("Quantify achievements where truthful — e.g. response-time reduction, users served, dataset size, or accuracy improvements.")
    if verb_count < 3:
        suggestions.append("Start bullet points with strong action verbs (built, led, optimized, automated).")
    if not has_email or not has_phone:
        suggestions.append("Make sure contact details are in plain text near the top of the resume, not inside an image or header/footer.")

    return {
        "score": score,
        "problems": problems,
        "suggestions": suggestions,
        "checks": checks,
        "missing_keywords": missing_keywords,
    }
