from pydantic import BaseModel
from datetime import datetime
from typing import Any


class ResumeOut(BaseModel):
    id: int
    filename: str
    parsed_data: dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeDetailOut(ResumeOut):
    extracted_text: str
