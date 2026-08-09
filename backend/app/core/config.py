from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "sqlite:///./resume_matcher.db"
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    ai_api_key: str | None = None
    ai_model: str = "claude-sonnet-4-6"
    frontend_origin: str = "http://localhost:5173"

    weight_skills: float = 0.35
    weight_experience: float = 0.20
    weight_education: float = 0.10
    weight_keywords: float = 0.20
    weight_projects: float = 0.10
    weight_certifications: float = 0.05

    max_upload_mb: int = 5

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
