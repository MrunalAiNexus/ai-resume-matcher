from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.resume import Resume
from app.models.job import Job
from app.models.analysis import Analysis
from app.schemas.analysis import AnalyzeRequest, AnalysisOut, AnalysisSummaryOut
from app.api.deps import get_current_user
from app.services.matching_engine import compute_match
from app.services.ats_analyzer import analyze_ats
from app.services.recommendation_engine import recommend_roles, generate_suggestions

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=AnalysisOut, status_code=201)
def analyze(payload: AnalyzeRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    job = db.query(Job).filter(Job.id == payload.job_id, Job.user_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found.")

    if not job.description or len(job.description.strip()) < 20:
        raise HTTPException(status_code=422, detail="Job description is too short to analyze.")

    match_result = compute_match(resume.extracted_text, job.description)
    ats_result = analyze_ats(resume.extracted_text, job.description, resume.parsed_data)
    roles = recommend_roles(resume.extracted_text)
    suggestions = generate_suggestions(resume.extracted_text, job.description, match_result, ats_result)

    analysis = Analysis(
        user_id=current_user.id,
        resume_id=resume.id,
        job_id=job.id,
        overall_score=match_result["overall_score"],
        ats_score=ats_result["score"],
        skill_score=match_result["skill_score"],
        experience_score=match_result["experience_score"],
        education_score=match_result["education_score"],
        keyword_score=match_result["keyword_score"],
        project_score=match_result["project_score"],
        certification_score=match_result["certification_score"],
        matched_skills=match_result["matched_skills"],
        missing_skills=match_result["missing_skills"],
        partial_skills=match_result["partial_skills"],
        ats_problems=ats_result["problems"],
        suggestions=suggestions,
        recommended_roles=roles,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


@router.get("/analysis", response_model=list[AnalysisSummaryOut])
def list_analyses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Analysis)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .all()
    )


@router.get("/analysis/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id, Analysis.user_id == current_user.id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return analysis
