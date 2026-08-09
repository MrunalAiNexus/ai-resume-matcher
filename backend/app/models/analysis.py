from sqlalchemy import Column, Integer, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    overall_score = Column(Float, nullable=False)
    ats_score = Column(Float, nullable=False)
    skill_score = Column(Float, nullable=False)
    experience_score = Column(Float, nullable=False)
    education_score = Column(Float, nullable=False)
    keyword_score = Column(Float, nullable=False)
    project_score = Column(Float, nullable=False)
    certification_score = Column(Float, nullable=False)

    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    partial_skills = Column(JSON, default=list)

    ats_problems = Column(JSON, default=list)
    suggestions = Column(JSON, default=dict)
    recommended_roles = Column(JSON, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="analyses")
    resume = relationship("Resume")
    job = relationship("Job")
    interview_sessions = relationship("InterviewSession", back_populates="analysis", cascade="all, delete-orphan")
