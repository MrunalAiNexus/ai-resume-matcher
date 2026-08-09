from pydantic import BaseModel
from typing import Any


class InterviewGenerateRequest(BaseModel):
    analysis_id: int
    count: int = 8


class QuestionOut(BaseModel):
    id: int
    question: str
    category: str
    difficulty: str
    why_asked: str | None
    key_points: list[str]
    answer: str | None
    evaluation: dict[str, Any] | None

    class Config:
        from_attributes = True


class InterviewSessionOut(BaseModel):
    id: int
    analysis_id: int
    score: float | None
    questions: list[QuestionOut]

    class Config:
        from_attributes = True


class InterviewAnswerRequest(BaseModel):
    question_id: int
    answer: str
