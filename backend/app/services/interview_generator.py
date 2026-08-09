"""
Generates interview questions from the resume + job description, and
evaluates free-text answers. Deterministic by default; if AI_API_KEY is
configured, ai_service.py can be used to enrich phrasing (never to invent
facts about the candidate's background).
"""
import random
from app.services.skill_extractor import flat_skill_set

TECHNICAL_BANK = {
    "python": "Explain the difference between a list and a tuple in Python, and when you'd use each.",
    "sql": "Write a SQL query to find the second-highest salary from an Employees table.",
    "react": "How does React's virtual DOM improve rendering performance?",
    "docker": "What is the difference between a Docker image and a Docker container?",
    "aws": "Explain the difference between an AWS EC2 instance and an AWS Lambda function.",
    "machine learning": "Explain the bias-variance tradeoff and why it matters when training a model.",
    "postgresql": "How would you design an index to speed up a frequently-run query on a large table?",
    "fastapi": "How does FastAPI handle request validation, and why is that useful?",
    "kubernetes": "Explain the difference between a Kubernetes Pod and a Deployment.",
}

HR_QUESTIONS = [
    "Tell me about yourself.",
    "Why do you want to work at our company?",
    "Why should we hire you for this role?",
    "Where do you see yourself in five years?",
    "What are your greatest strengths and weaknesses?",
]

BEHAVIORAL_QUESTIONS = [
    "Tell me about a time you disagreed with a teammate. How did you resolve it? (Use the STAR method.)",
    "Describe a situation where you had to learn a new technology quickly to complete a task.",
    "Tell me about a time you missed a deadline. What happened and what did you learn?",
    "Describe a time you received critical feedback. How did you respond?",
]


def _difficulty_for_skill(skill: str) -> str:
    hard_skills = {"machine learning", "kubernetes", "aws", "docker"}
    return "Hard" if skill in hard_skills else random.choice(["Easy", "Medium"])


def generate_questions(resume_text: str, job_text: str, parsed_data: dict, count: int = 8) -> list[dict]:
    questions: list[dict] = []

    job_skills = flat_skill_set(job_text)
    resume_skills = flat_skill_set(resume_text)
    relevant_skills = [s for s in job_skills if s in TECHNICAL_BANK] or \
        [s for s in resume_skills if s in TECHNICAL_BANK]

    for skill in relevant_skills[:4]:
        questions.append({
            "question": TECHNICAL_BANK[skill],
            "category": "Technical",
            "difficulty": _difficulty_for_skill(skill),
            "why_asked": f"Assesses practical understanding of {skill}, which the job description highlights.",
            "key_points": [f"Correctly explains core {skill} concept", "Gives a concrete example from experience", "Communicates clearly and concisely"],
        })

    projects = parsed_data.get("projects", [])
    for project in projects[:3]:
        name = project.get("name", "your project")
        questions.append({
            "question": f"Walk me through your project '{name}'. What was your specific contribution and what challenges did you face?",
            "category": "Project-Based",
            "difficulty": "Medium",
            "why_asked": "Verifies hands-on involvement and depth of understanding of a project actually listed on the resume.",
            "key_points": ["Clearly states personal contribution vs. team's", "Describes a specific technical challenge and how it was solved", "Mentions the outcome or result"],
        })

    for q in random.sample(HR_QUESTIONS, k=min(2, len(HR_QUESTIONS))):
        questions.append({
            "question": q,
            "category": "HR",
            "difficulty": "Easy",
            "why_asked": "Standard opening/closing question to assess communication and fit.",
            "key_points": ["Concise, structured answer", "Relates back to the role", "Shows genuine motivation"],
        })

    for q in random.sample(BEHAVIORAL_QUESTIONS, k=min(2, len(BEHAVIORAL_QUESTIONS))):
        questions.append({
            "question": q,
            "category": "Behavioral",
            "difficulty": "Medium",
            "why_asked": "Evaluates soft skills and self-awareness using a real past situation (STAR format).",
            "key_points": ["Situation and Task are clearly described", "Action taken is specific to the candidate", "Result/outcome is stated"],
        })

    random.shuffle(questions)
    return questions[:count] if count else questions


def evaluate_answer(question: dict, answer: str) -> dict:
    """Deterministic heuristic evaluation of a free-text interview answer."""
    text = answer.strip()
    word_count = len(text.split())

    relevance = 0
    key_points = question.get("key_points", [])
    hit_points = []
    for kp in key_points:
        kp_words = [w.lower() for w in kp.split() if len(w) > 4]
        if any(w in text.lower() for w in kp_words):
            relevance += 1
            hit_points.append(kp)

    completeness_score = min(word_count / 60, 1.0) * 100
    relevance_score = (relevance / max(len(key_points), 1)) * 100
    has_specifics = any(ch.isdigit() for ch in text)
    clarity_score = 80 if 20 <= word_count <= 250 else 55

    overall = round((completeness_score * 0.3) + (relevance_score * 0.5) + (clarity_score * 0.2), 1)
    if has_specifics:
        overall = min(100.0, overall + 5)

    strengths = []
    improvements = []

    if relevance_score >= 50:
        strengths.append("Answer addresses the key points an interviewer would look for.")
    else:
        improvements.append("Try to explicitly cover: " + "; ".join(kp for kp in key_points if kp not in hit_points))

    if has_specifics:
        strengths.append("Includes a specific, concrete detail (numbers/metrics) rather than staying generic.")
    else:
        improvements.append("Add a specific result or metric to make the answer more convincing.")

    if word_count < 20:
        improvements.append("The answer is quite short — expand with a concrete example.")
    elif word_count > 250:
        improvements.append("The answer is long — aim to be more concise and structured.")
    else:
        strengths.append("Good length — detailed without rambling.")

    return {
        "score": round(overall, 1),
        "relevance": round(relevance_score, 1),
        "completeness": round(completeness_score, 1),
        "clarity": round(clarity_score, 1),
        "strengths": strengths or ["Answer submitted and evaluated."],
        "improvements": improvements or ["No major issues detected."],
    }
