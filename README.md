# ResumeIQ — AI Resume Analyzer & Job Matcher

A full-stack web application that parses resumes, compares them against job descriptions using an
explainable, programmatic scoring engine, flags ATS issues, suggests improvements, recommends job
roles, and runs AI-style interview practice — all without requiring any external LLM API key.

Built as an MSc Computer Science portfolio project.

---

## Features

- **Auth**: register/login/logout with JWT, bcrypt password hashing, protected routes
- **Resume upload**: PDF/DOCX parsing with structured extraction (contact info, education, skills,
  experience, projects, certifications)
- **Resume ↔ Job matching**: a transparent weighted score built from real TF-IDF/cosine similarity
  and skill-set overlap — never an LLM-guessed percentage
- **Skill gap analysis**: matched / missing / partially-matched skills with proficiency estimates
- **ATS analysis**: contact info, section headings, keyword coverage, action verbs, measurable
  results, length, and formatting checks, each with a specific, checkable reason
- **Improvement suggestions**: specific, resume-derived — never "improve your resume"
- **Job role recommendations**: matched against your actual extracted skills, with an explanation
  for each recommendation
- **Interview question generator**: technical / project-based / HR / behavioral questions, with
  difficulty, rationale, and expected key points
- **Interview practice mode**: submit free-text answers and get a heuristic score with strengths
  and concrete improvements
- **History & dashboard**: stats, recent analyses, and a match-score trend chart
- **Demo mode**: a bundled sample resume/job so the app can be shown instantly with no login

## Architecture

```
ai-resume-matcher/
├── backend/               FastAPI application
│   ├── app/
│   │   ├── api/           Route handlers (auth, resumes, jobs, analysis, interview, dashboard, demo)
│   │   ├── core/           Config + JWT/password security
│   │   ├── database/        SQLAlchemy engine/session
│   │   ├── models/          ORM models (User, Resume, Job, Analysis, InterviewSession, InterviewQuestion)
│   │   ├── schemas/          Pydantic request/response schemas
│   │   └── services/         AI/NLP layer, kept separate from routes:
│   │       ├── resume_parser.py         PDF/DOCX extraction + structured parsing
│   │       ├── skill_extractor.py       Skill taxonomy + extraction + proficiency
│   │       ├── matching_engine.py       Core weighted, explainable scoring algorithm
│   │       ├── ats_analyzer.py          ATS-style structural checks
│   │       ├── recommendation_engine.py Role recommendations + suggestions
│   │       ├── interview_generator.py   Question generation + answer evaluation
│   │       └── ai_service.py            Optional LLM integration point (unused unless configured)
│   └── tests/               pytest suite (auth, matching, uploads, authorization)
│
├── frontend/               React + TypeScript + Tailwind (Vite)
│   └── src/
│       ├── api/             Axios client with auth interceptor
│       ├── context/          Auth context
│       ├── components/       Sidebar, ScoreRing, ScoreBar, Toasts, EmptyState, etc.
│       └── pages/             Landing, Login, Register, Dashboard, Upload, AnalysisResult,
│                               Interview, History, Demo
│
├── docker-compose.yml
└── .env.example
```

## Why the scoring is trustworthy

The core match score is **not** produced by asking an LLM to invent a number. It's computed as:

```
Overall Score = 0.35 × Skills
              + 0.20 × Experience
              + 0.10 × Education
              + 0.20 × Keywords
              + 0.10 × Projects
              + 0.05 × Certifications
```

- **Skills** — set overlap between a rule-based skill taxonomy (~90 skills across 9 categories)
  extracted from the resume and from the job description.
- **Keywords / Projects** — TF-IDF vectorization + cosine similarity (scikit-learn) between the
  two texts.
- **Experience** — years-of-experience regex matching plus keyword overlap.
- **Education** — degree-keyword presence check against the job's stated requirements.
- **Certifications** — keyword overlap when the job description references certifications.

Weights are configurable in `backend/app/core/config.py` (or via environment variables), not
hard-coded inside the algorithm.

An optional LLM integration point exists (`ai_service.py`) for polishing phrasing, but it is never
required — the app is fully functional with zero API key, per the deterministic-fallback
requirement.

## Technology Stack

**Frontend**: React 18, TypeScript, Tailwind CSS, React Router, Recharts, Lucide icons, Vite
**Backend**: Python, FastAPI, Pydantic v2
**Database**: PostgreSQL (production) / SQLite (default local dev), SQLAlchemy ORM
**Auth**: JWT (python-jose), bcrypt password hashing (passlib)
**NLP**: pypdf, python-docx, scikit-learn (TF-IDF + cosine similarity)

## Installation & Running Locally

### Prerequisites
- Python 3.11+
- Node.js 18+
- (Optional) PostgreSQL, if not using the default SQLite

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # edit as needed — SQLite works out of the box
uvicorn app.main:app --reload --port 8000
```

The API is now running at `http://localhost:8000` (docs at `/docs`). Tables are created
automatically on startup.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app is now running at `http://localhost:5173` and proxies `/api` to the backend.

### Environment Variables

See `backend/.env.example`:

```
DATABASE_URL=sqlite:///./resume_matcher.db   # or postgresql://user:pass@host:5432/db
JWT_SECRET=change-this-to-a-long-random-string
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
AI_API_KEY=                                   # optional — app works fully without it
AI_MODEL=claude-sonnet-4-6
FRONTEND_ORIGIN=http://localhost:5173
```

Never commit a real `.env` file — only `.env.example` is checked in.

### Database Setup

By default the app uses a local SQLite file and creates tables automatically on first run — no
setup required. To use PostgreSQL, set `DATABASE_URL` to a Postgres connection string before
starting the backend (or use Docker Compose, which provisions Postgres automatically).

## Docker

```bash
docker compose up --build
```

This starts PostgreSQL, the FastAPI backend (port 8000), and the built React app served via nginx
(port 5173). Set `JWT_SECRET` and, optionally, `AI_API_KEY` in your shell or a `.env` file before
running in anything beyond local development.

## Testing

```bash
cd backend
pytest -v
```

The suite covers registration/login/duplicate-email/unauthorized-access, the matching algorithm's
sub-scores and skill-gap detection, ATS scoring, resume upload validation (bad file type, empty
file), the full analyze → interview-generate → interview-evaluate flow, and cross-user data
isolation (a user cannot access another user's resumes or analyses).

## API Reference

| Method | Endpoint                     | Description                                  |
|--------|-------------------------------|-----------------------------------------------|
| POST   | `/api/auth/register`          | Create an account                             |
| POST   | `/api/auth/login`              | Log in, returns a JWT                         |
| GET    | `/api/auth/me`                  | Current user                                  |
| POST   | `/api/resumes/upload`            | Upload + parse a PDF/DOCX resume              |
| GET    | `/api/resumes`                    | List your resumes                             |
| GET    | `/api/resumes/{id}`                | Resume detail                                 |
| POST   | `/api/jobs`                          | Save a job description                       |
| GET    | `/api/jobs`                            | List saved jobs                              |
| POST   | `/api/analyze`                          | Run resume ↔ job analysis                  |
| GET    | `/api/analysis`                          | List past analyses                          |
| GET    | `/api/analysis/{id}`                      | Analysis detail                            |
| POST   | `/api/interview/generate`                  | Generate an interview session              |
| POST   | `/api/interview/evaluate`                   | Evaluate a submitted answer               |
| GET    | `/api/dashboard/stats`                       | Dashboard statistics                     |
| GET    | `/api/demo/sample`                             | Bundled demo resume/job text            |
| GET    | `/api/demo/analyze`                             | Run a full analysis with no auth       |

Full interactive docs at `/docs` (Swagger) once the backend is running.

## Screenshots

_Add screenshots of the Landing page, Dashboard, Analysis Result page, and Interview Practice mode
here once you've run the app locally._

## Future Improvements

- Alembic migrations for schema versioning (currently uses `create_all` for simplicity)
- Real LLM-powered question phrasing via `ai_service.py` (integration point already scaffolded)
- Resume PDF export of the analysis report
- OAuth login (Google/GitHub)
- Multi-resume comparison against a single job description

---

## Resume Project Description

> **AI Resume Analyzer & Job Matcher** — Designed and built a full-stack web application (React/
> TypeScript, FastAPI, PostgreSQL) that parses PDF/DOCX resumes and computes an explainable resume-
> job match score using a weighted combination of TF-IDF/cosine similarity and rule-based skill-set
> overlap across a 90-skill taxonomy.
>
> Implemented an ATS-style analyzer that surfaces concrete, checkable structural issues (missing
> keywords, weak action verbs, absent measurable results) alongside a resume-derived suggestion
> engine that never fabricates skills.
>
> Built a JWT-authenticated REST API with full multi-user data isolation, covered by a pytest suite
> (20+ tests) exercising authentication, the scoring algorithm, file-upload validation, and
> cross-user authorization boundaries.
>
> Designed an interview-preparation module that generates technical, project-based, HR, and
> behavioral questions from the candidate's own resume and a target job description, with a
> heuristic answer-evaluation engine giving relevance, completeness, and clarity feedback.
