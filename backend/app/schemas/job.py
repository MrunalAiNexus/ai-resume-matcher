from pydantic import BaseModel, Field
from datetime import datetime


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company: str | None = Field(default=None, max_length=200)
    description: str = Field(min_length=20)


class JobOut(BaseModel):
    id: int
    title: str
    company: str | None
    description: str
    created_at: datetime

    class Config:
        from_attributes = True
