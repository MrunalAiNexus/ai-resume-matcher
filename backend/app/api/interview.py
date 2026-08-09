from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.analysis import Analysis
from app.models.resume import Resume
from app.models.job import Job
from app.models.interview import InterviewSession, InterviewQuestion
from app.schemas.interview import (
    InterviewGenerateRequest, InterviewSessionOut, InterviewAnswerRequest, QuestionOut,
)
from app.api.deps import get_current_user
from app.services.interview_generator import generate_questions, evaluate_answer

router = APIRouter(prefix="/api/interview", tags=["interview"])


@router.post("/generate", response_model=InterviewSessionOut, status_code=201)
def generate(payload: InterviewGenerateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    analysis = db.query(Analysis).filter(Analysis.id == payload.analysis_id, Analysis.user_id == current_user.id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    resume = db.query(Resume).filter(Resume.id == analysis.resume_id, Resume.user_id == current_user.id).first()
    job = db.query(Job).filter(Job.id == analysis.job_id, Job.user_id == current_user.id).first()
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Related resume or job not found.")

    questions_data = generate_questions(resume.extracted_text, job.description, resume.parsed_data, count=payload.count)

    session = InterviewSession(user_id=current_user.id, analysis_id=analysis.id)
    db.add(session)
    db.flush()

    for q in questions_data:
        db.add(InterviewQuestion(
            session_id=session.id,
            question=q["question"],
            category=q["category"],
            difficulty=q["difficulty"],
            why_asked=q.get("why_asked"),
            key_points=q.get("key_points", []),
        ))

    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions/{session_id}", response_model=InterviewSessionOut)
def get_session(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    session = db.query(InterviewSession).filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")
    return session


@router.post("/evaluate", response_model=QuestionOut)
def evaluate(payload: InterviewAnswerRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    question = (
        db.query(InterviewQuestion)
        .join(InterviewSession, InterviewQuestion.session_id == InterviewSession.id)
        .filter(InterviewQuestion.id == payload.question_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Interview question not found.")

    if not payload.answer.strip():
        raise HTTPException(status_code=422, detail="Answer cannot be empty.")

    evaluation = evaluate_answer(
        {"key_points": question.key_points or []},
        payload.answer,
    )
    question.answer = payload.answer
    question.evaluation = evaluation
    db.commit()
    db.refresh(question)

    # Update rolling session score (average of evaluated questions)
    session = db.query(InterviewSession).filter(InterviewSession.id == question.session_id).first()
    evaluated = [q for q in session.questions if q.evaluation]
    if evaluated:
        session.score = round(sum(q.evaluation["score"] for q in evaluated) / len(evaluated), 1)
        db.commit()

    return question
