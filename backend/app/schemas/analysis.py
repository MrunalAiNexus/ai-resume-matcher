from pydantic import BaseModel
from datetime import datetime
from typing import Any


class AnalyzeRequest(BaseModel):
    resume_id: int
    job_id: int


class AnalysisOut(BaseModel):
    id: int
    resume_id: int
    job_id: int
    overall_score: float
    ats_score: float
    skill_score: float
    experience_score: float
    education_score: float
    keyword_score: float
    project_score: float
    certification_score: float
    matched_skills: list[Any]
    missing_skills: list[Any]
    partial_skills: list[Any]
    ats_problems: list[Any]
    suggestions: dict[str, Any]
    recommended_roles: list[Any]
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisSummaryOut(BaseModel):
    id: int
    resume_id: int
    job_id: int
    overall_score: float
    ats_score: float
    created_at: datetime

    class Config:
        from_attributes = True
