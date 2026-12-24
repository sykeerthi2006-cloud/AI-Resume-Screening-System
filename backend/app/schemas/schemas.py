"""Pydantic v2 request and response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


# --- Auth & User ---
class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=200)
    company_name: Optional[str] = ""
    title: Optional[str] = "Talent Acquisition Specialist"
    department: Optional[str] = "Human Resources"

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Please provide a valid email address.")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    title: Optional[str] = None
    company_name: Optional[str] = None
    company_industry: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    default_weights: Optional[Dict[str, float]] = None
    default_thresholds: Optional[Dict[str, float]] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    title: Optional[str] = ""
    company_name: Optional[str] = ""
    company_industry: Optional[str] = ""
    department: Optional[str] = ""
    location: Optional[str] = ""
    phone: Optional[str] = ""
    bio: Optional[str] = ""
    default_weights: Dict[str, float] = {}
    default_thresholds: Dict[str, float] = {}
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Jobs ---
class JDAnalyzeRequest(BaseModel):
    description: str = Field(..., min_length=10)
    required_skills: Optional[List[str]] = []
    preferred_skills: Optional[List[str]] = []
    responsibilities: Optional[str] = ""


class JobCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=250)
    company_name: str = Field(..., min_length=1, max_length=200)
    department: Optional[str] = ""
    location: Optional[str] = ""
    employment_type: Optional[str] = "Full-time"
    min_experience_years: float = Field(default=0.0, ge=0.0, le=50.0)
    min_education: Optional[str] = ""
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    soft_skills: List[str] = []
    certifications: List[str] = []
    tools_and_technologies: List[str] = []
    responsibilities: Optional[str] = ""
    description: str = Field(..., min_length=15)
    scoring_weights: Optional[Dict[str, float]] = None


class JobUpdateRequest(BaseModel):
    title: Optional[str] = None
    company_name: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    min_experience_years: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    min_education: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    soft_skills: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    tools_and_technologies: Optional[List[str]] = None
    responsibilities: Optional[str] = None
    description: Optional[str] = None
    scoring_weights: Optional[Dict[str, float]] = None
    is_active: Optional[bool] = None


class JobResponse(BaseModel):
    id: int
    title: str
    company_name: str
    department: Optional[str] = ""
    location: Optional[str] = ""
    employment_type: Optional[str] = "Full-time"
    min_experience_years: float = 0.0
    min_education: Optional[str] = ""
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    soft_skills: List[str] = []
    certifications: List[str] = []
    tools_and_technologies: List[str] = []
    responsibilities: Optional[str] = ""
    description: str
    extracted_requirements: Dict[str, Any] = {}
    scoring_weights: Dict[str, float] = {}
    is_active: bool = True
    resume_count: int = 0
    screened_count: int = 0
    shortlisted_count: int = 0
    avg_score: float = 0.0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Candidates ---
class CandidateStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(new|reviewed|shortlisted|manual_review|archived)$")


class CandidateCorrectionRequest(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    headline: Optional[str] = None
    total_experience_years: Optional[float] = Field(default=None, ge=0.0, le=60.0)
    summary: Optional[str] = None
    reason: Optional[str] = "Manual recruiter verification"


class NoteCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class CompareRequest(BaseModel):
    candidate_ids: List[int] = Field(..., min_length=2, max_length=5)


# --- Reports ---
class ReportGenerateRequest(BaseModel):
    job_id: Optional[int] = None
    report_format: str = Field(..., pattern="^(pdf|csv)$")
    title: Optional[str] = None
