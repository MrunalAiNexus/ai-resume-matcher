"""
Parses raw resume text out of PDF/DOCX bytes and extracts structured
information (contact info, education, experience, projects, certifications).
"""
import io
import re
from pypdf import PdfReader
from docx import Document


class ResumeParseError(Exception):
    pass


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:
                raise ResumeParseError("The PDF is password-protected and cannot be read.")
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return text.strip()
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError(f"Could not read PDF file: {exc}")


def extract_text_from_docx(file_bytes: bytes) -> str:
    try:
        doc = Document(io.BytesIO(file_bytes))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
        return "\n".join(parts).strip()
    except Exception as exc:
        raise ResumeParseError(f"Could not read DOCX file: {exc}")


EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_/]+", re.I)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-_/]+", re.I)
CGPA_RE = re.compile(r"(?:cgpa|gpa)[:\s]*([0-4]?\.\d{1,2}|\d{1,2}\.\d{1,2})", re.I)
PERCENT_EDU_RE = re.compile(r"(\d{2}(?:\.\d{1,2})?)\s?%")
YEAR_RE = re.compile(r"(19|20)\d{2}")

DEGREE_KEYWORDS = [
    "b.sc", "bsc", "bachelor", "b.tech", "btech", "b.e", "be ",
    "m.sc", "msc", "master", "m.tech", "mtech", "mba", "phd", "ph.d",
    "associate degree", "diploma",
]

SECTION_HEADERS = {
    "experience": ["experience", "work experience", "employment history", "professional experience"],
    "education": ["education", "academic background", "qualifications"],
    "projects": ["projects", "personal projects", "academic projects"],
    "certifications": ["certifications", "certificates", "licenses"],
    "skills": ["skills", "technical skills", "core competencies"],
}


def _find_sections(text: str) -> dict[str, str]:
    """Splits resume text into rough sections based on common headings."""
    lines = text.split("\n")
    sections: dict[str, list[str]] = {}
    current = "other"
    sections[current] = []

    for line in lines:
        stripped = line.strip().lower().strip(":")
        matched_section = None
        for key, headers in SECTION_HEADERS.items():
            if stripped in headers or (len(stripped) < 40 and any(stripped == h for h in headers)):
                matched_section = key
                break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


def extract_personal_info(text: str) -> dict:
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    name = lines[0] if lines and len(lines[0].split()) <= 5 and not EMAIL_RE.search(lines[0]) else None

    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)

    return {
        "name": name,
        "email": email.group(0) if email else None,
        "phone": phone.group(0) if phone else None,
        "linkedin": linkedin.group(0) if linkedin else None,
        "github": github.group(0) if github else None,
        "location": None,
    }


def extract_education(section_text: str) -> list[dict]:
    if not section_text:
        return []
    entries = []
    blocks = re.split(r"\n\s*\n", section_text)
    for block in blocks:
        low = block.lower()
        if not any(k in low for k in DEGREE_KEYWORDS):
            continue
        cgpa_match = CGPA_RE.search(block)
        pct_match = PERCENT_EDU_RE.search(block)
        year_matches = YEAR_RE.findall(block)
        degree_line = next((l.strip() for l in block.split("\n") if any(k in l.lower() for k in DEGREE_KEYWORDS)), block.split("\n")[0].strip())
        entries.append({
            "degree": degree_line,
            "institution": None,
            "graduation_year": year_matches[-1] if year_matches else None,
            "score": cgpa_match.group(1) if cgpa_match else (f"{pct_match.group(1)}%" if pct_match else None),
        })
    return entries


def extract_experience(section_text: str) -> list[dict]:
    if not section_text:
        return []
    blocks = [b.strip() for b in re.split(r"\n\s*\n", section_text) if b.strip()]
    entries = []
    for block in blocks:
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        title_line = lines[0]
        years = YEAR_RE.findall(block)
        duration = None
        if len(years) >= 2:
            duration = f"{years[0]} - {years[-1]}"
        elif years:
            duration = years[0]
        entries.append({
            "title": title_line,
            "company": lines[1] if len(lines) > 1 else None,
            "duration": duration,
            "responsibilities": lines[2:] if len(lines) > 2 else [],
        })
    return entries[:10]


def extract_projects(section_text: str) -> list[dict]:
    if not section_text:
        return []
    blocks = [b.strip() for b in re.split(r"\n\s*\n", section_text) if b.strip()]
    entries = []
    for block in blocks:
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        entries.append({
            "name": lines[0],
            "description": " ".join(lines[1:]) if len(lines) > 1 else "",
        })
    return entries[:15]


def extract_certifications(section_text: str) -> list[str]:
    if not section_text:
        return []
    lines = [l.strip("-• \t") for l in section_text.split("\n") if l.strip()]
    return [l for l in lines if len(l) > 3][:15]


def parse_resume(text: str) -> dict:
    from app.services.skill_extractor import extract_skills

    sections = _find_sections(text)
    return {
        "personal_info": extract_personal_info(text),
        "education": extract_education(sections.get("education", "")),
        "skills": extract_skills(text),
        "experience": extract_experience(sections.get("experience", "")),
        "projects": extract_projects(sections.get("projects", "")),
        "certifications": extract_certifications(sections.get("certifications", "")),
    }
