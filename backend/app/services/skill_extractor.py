"""
Deterministic skill dictionary + extraction logic.
This module is intentionally rule-based (no LLM call) so the application
works fully offline and gives explainable, reproducible results.
"""
import re

SKILL_TAXONOMY: dict[str, list[str]] = {
    "Programming Languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "c",
        "go", "golang", "rust", "ruby", "php", "swift", "kotlin", "scala",
        "r", "matlab", "sql", "bash", "shell", "perl", "dart",
    ],
    "Frameworks": [
        "react", "angular", "vue", "next.js", "nextjs", "django", "flask",
        "fastapi", "spring", "spring boot", "express", "express.js",
        "node.js", "nodejs", ".net", "asp.net", "laravel", "rails",
        "svelte", "redux", "tailwind", "tailwind css", "bootstrap",
    ],
    "Databases": [
        "postgresql", "postgres", "mysql", "mongodb", "sqlite", "redis",
        "oracle", "cassandra", "dynamodb", "elasticsearch", "mariadb",
        "sql server", "firebase",
    ],
    "Cloud": [
        "aws", "azure", "gcp", "google cloud", "amazon web services",
        "ec2", "s3", "lambda", "cloudformation", "heroku", "vercel",
        "netlify", "digitalocean",
    ],
    "DevOps": [
        "docker", "kubernetes", "k8s", "jenkins", "ci/cd", "github actions",
        "gitlab ci", "terraform", "ansible", "nginx", "linux", "git",
        "prometheus", "grafana",
    ],
    "AI/ML": [
        "machine learning", "deep learning", "tensorflow", "pytorch",
        "keras", "scikit-learn", "sklearn", "nlp", "natural language processing",
        "computer vision", "opencv", "llm", "large language model",
        "transformers", "hugging face", "huggingface", "generative ai",
        "reinforcement learning", "neural network",
    ],
    "Data Science": [
        "pandas", "numpy", "matplotlib", "seaborn", "power bi", "powerbi",
        "tableau", "data visualization", "data analysis", "statistics",
        "excel", "spark", "hadoop", "etl", "airflow", "data warehousing",
    ],
    "Cybersecurity": [
        "penetration testing", "network security", "owasp", "burp suite",
        "wireshark", "siem", "cryptography", "ethical hacking",
        "vulnerability assessment", "iso 27001",
    ],
    "Tools": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence",
        "postman", "figma", "vs code", "visual studio code", "slack",
        "notion", "trello",
    ],
}

# Flat lookup: normalized skill -> category
_ALL_SKILLS: dict[str, str] = {
    skill: category
    for category, skills in SKILL_TAXONOMY.items()
    for skill in skills
}

ACTION_VERBS = [
    "built", "developed", "designed", "implemented", "led", "created",
    "optimized", "improved", "automated", "deployed", "architected",
    "reduced", "increased", "launched", "engineered", "managed",
    "analyzed", "delivered", "migrated", "refactored",
]


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def extract_skills(text: str) -> dict[str, list[str]]:
    """Return skills grouped by category, found via word-boundary matching."""
    norm = _normalize(text)
    found: dict[str, set[str]] = {cat: set() for cat in SKILL_TAXONOMY}

    for skill, category in _ALL_SKILLS.items():
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, norm):
            found[category].add(skill)

    return {cat: sorted(skills) for cat, skills in found.items() if skills}


def flat_skill_set(text: str) -> set[str]:
    grouped = extract_skills(text)
    result = set()
    for skills in grouped.values():
        result.update(skills)
    return result


def skill_proficiency(text: str, skill: str) -> str:
    """Rough heuristic proficiency estimate based on surrounding context
    and frequency of mentions — Strong / Intermediate / Basic."""
    norm = _normalize(text)
    occurrences = len(re.findall(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", norm))

    strong_markers = ["expert", "advanced", "extensive experience", "proficient", "strong"]
    basic_markers = ["basic", "familiar", "exposure to", "beginner", "learning"]

    window = 60
    context_strong = False
    context_basic = False
    for m in re.finditer(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", norm):
        start = max(0, m.start() - window)
        end = min(len(norm), m.end() + window)
        ctx = norm[start:end]
        if any(marker in ctx for marker in strong_markers):
            context_strong = True
        if any(marker in ctx for marker in basic_markers):
            context_basic = True

    if context_strong or occurrences >= 3:
        return "Strong"
    if context_basic:
        return "Basic"
    if occurrences >= 1:
        return "Intermediate"
    return "Basic"


def extract_keywords(text: str, top_n: int = 30) -> list[str]:
    """Simple frequency-based keyword extraction excluding stopwords,
    used as a lightweight fallback alongside TF-IDF in the matching engine."""
    stopwords = {
        "the", "and", "for", "with", "that", "this", "from", "have", "will",
        "are", "was", "were", "you", "your", "our", "their", "a", "an",
        "in", "on", "of", "to", "is", "as", "at", "by", "or", "be", "we",
    }
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+.#-]{1,}", text.lower())
    freq: dict[str, int] = {}
    for w in words:
        if w in stopwords or len(w) < 3:
            continue
        freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda x: -x[1])
    return [w for w, _ in ranked[:top_n]]


def count_action_verbs(text: str) -> int:
    norm = _normalize(text)
    return sum(len(re.findall(r"\b" + v + r"\b", norm)) for v in ACTION_VERBS)
