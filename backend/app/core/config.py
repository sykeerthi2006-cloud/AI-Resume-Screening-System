"""Application configuration using environment variables with sensible local defaults."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

APP_NAME = "AI Resume Screening System"
APP_VERSION = "1.0.0"

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-change-in-production-ai-resume-screening-2026")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720"))

# Database: PostgreSQL via DATABASE_URL, or SQLite fallback for local development
DEFAULT_SQLITE_URL = f"sqlite:///{(BASE_DIR / 'ai_resume_screening.db').as_posix()}"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))
REPORTS_DIR = Path(os.getenv("REPORTS_DIR", str(BASE_DIR / "reports")))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "15"))
MAX_BATCH_FILES = int(os.getenv("MAX_BATCH_FILES", "150"))

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

DEFAULT_SCORING_WEIGHTS: Dict[str, float] = {
    "technical_skills": 35.0,
    "work_experience": 20.0,
    "education": 15.0,
    "projects_internships": 15.0,
    "certifications_additional": 10.0,
    "semantic_similarity": 5.0,
}

DEFAULT_SCORE_THRESHOLDS: Dict[str, float] = {
    "excellent": 85.0,
    "strong": 70.0,
    "moderate": 50.0,
}

RESPONSIBLE_AI_NOTICE = (
    "AI-generated screening results are recommendations for recruiter review. "
    "Final candidate evaluation and hiring decisions must be made by authorized human recruiters."
)
