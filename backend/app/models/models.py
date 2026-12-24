"""Relational database schema for the AI Resume Screening System."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    title = Column(String(200), default="Talent Acquisition Specialist")
    company_name = Column(String(200), default="")
    company_industry = Column(String(150), default="Technology")
    department = Column(String(150), default="Human Resources")
    location = Column(String(200), default="")
    phone = Column(String(60), default="")
    bio = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    default_weights = Column(JSON, default=dict)
    default_thresholds = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    jobs = relationship("Job", back_populates="recruiter", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="recruiter", cascade="all, delete-orphan")
    reports = relationship("ReportRecord", back_populates="recruiter", cascade="all, delete-orphan")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(250), nullable=False, index=True)
    company_name = Column(String(200), nullable=False)
    department = Column(String(150), default="")
    location = Column(String(200), default="")
    employment_type = Column(String(80), default="Full-time")
    min_experience_years = Column(Float, default=0.0)
    min_education = Column(String(200), default="")
    required_skills = Column(JSON, default=list)
    preferred_skills = Column(JSON, default=list)
    soft_skills = Column(JSON, default=list)
    certifications = Column(JSON, default=list)
    tools_and_technologies = Column(JSON, default=list)
    responsibilities = Column(Text, default="")
    description = Column(Text, nullable=False)
    extracted_requirements = Column(JSON, default=dict)
    scoring_weights = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    recruiter = relationship("User", back_populates="jobs")
    resumes = relationship("Resume", back_populates="job", cascade="all, delete-orphan")
    screening_results = relationship("ScreeningResult", back_populates="job", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"
    __table_args__ = (
        UniqueConstraint("job_id", "file_hash", name="uq_resume_job_hash"),
    )

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(300), nullable=False)
    stored_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0)
    file_type = Column(String(20), nullable=False)
    file_hash = Column(String(64), nullable=False, index=True)
    status = Column(String(40), default="pending", index=True)  # pending | processing | processed | failed
    extraction_method = Column(String(50), default="")
    error_message = Column(Text, default="")
    raw_text = Column(Text, default="")
    uploaded_at = Column(DateTime, default=_utcnow)
    processed_at = Column(DateTime, nullable=True)

    job = relationship("Job", back_populates="resumes")
    candidate = relationship("Candidate", back_populates="resume", uselist=False, cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, unique=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    full_name = Column(String(250), default="Unnamed Candidate", index=True)
    name_unavailable = Column(Boolean, default=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(80), nullable=True)
    location = Column(String(250), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    github_url = Column(String(500), nullable=True)
    portfolio_url = Column(String(500), nullable=True)
    headline = Column(String(300), nullable=True)
    current_designation = Column(String(250), nullable=True)
    summary = Column(Text, nullable=True)
    total_experience_years = Column(Float, default=0.0)
    projects = Column(JSON, default=list)
    internships = Column(JSON, default=list)
    achievements = Column(JSON, default=list)
    publications = Column(JSON, default=list)
    status = Column(String(50), default="new", index=True)  # new | reviewed | shortlisted | manual_review | archived
    is_shortlisted = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    resume = relationship("Resume", back_populates="candidate")
    skills = relationship("ExtractedSkill", back_populates="candidate", cascade="all, delete-orphan")
    education_items = relationship("Education", back_populates="candidate", cascade="all, delete-orphan")
    experience_items = relationship("Experience", back_populates="candidate", cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="candidate", cascade="all, delete-orphan")
    screening_result = relationship("ScreeningResult", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    notes = relationship("RecruiterNote", back_populates="candidate", cascade="all, delete-orphan")


class ExtractedSkill(Base):
    __tablename__ = "extracted_skills"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(150), nullable=False, index=True)
    category = Column(String(80), default="other")
    evidence = Column(Text, default="")

    candidate = relationship("Candidate", back_populates="skills")


class Education(Base):
    __tablename__ = "education"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    degree = Column(String(200), nullable=True)
    specialization = Column(String(200), nullable=True)
    institution = Column(String(300), nullable=True)
    graduation_year = Column(String(20), nullable=True)
    evidence = Column(Text, default="")

    candidate = relationship("Candidate", back_populates="education_items")


class Experience(Base):
    __tablename__ = "experience"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(250), nullable=True)
    company = Column(String(250), nullable=True)
    start_date = Column(String(60), nullable=True)
    end_date = Column(String(60), nullable=True)
    duration_months = Column(Integer, nullable=True)
    description = Column(Text, default="")
    evidence = Column(Text, default="")

    candidate = relationship("Candidate", back_populates="experience_items")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(300), nullable=False)
    description = Column(Text, default="")

    candidate = relationship("Candidate", back_populates="certifications")


class ScreeningResult(Base):
    __tablename__ = "screening_results"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, unique=True)
    overall_score = Column(Float, default=0.0, index=True)
    category = Column(String(80), default="Requires Manual Review")
    technical_skills_score = Column(Float, default=0.0)
    experience_score = Column(Float, default=0.0)
    education_score = Column(Float, default=0.0)
    projects_score = Column(Float, default=0.0)
    certifications_score = Column(Float, default=0.0)
    semantic_similarity_score = Column(Float, default=0.0)
    mandatory_coverage = Column(Float, nullable=True)
    cosine_similarity_raw = Column(Float, default=0.0)
    matched_skills = Column(JSON, default=list)
    partial_skills = Column(JSON, default=list)
    missing_required_skills = Column(JSON, default=list)
    missing_preferred_skills = Column(JSON, default=list)
    additional_skills = Column(JSON, default=list)
    strengths = Column(JSON, default=list)
    areas_to_evaluate = Column(JSON, default=list)
    evidence = Column(JSON, default=list)
    explanation = Column(Text, default="")
    weights_used = Column(JSON, default=dict)
    screened_at = Column(DateTime, default=_utcnow)

    job = relationship("Job", back_populates="screening_results")
    candidate = relationship("Candidate", back_populates="screening_result")


class RecruiterNote(Base):
    __tablename__ = "recruiter_notes"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    note_type = Column(String(40), default="note")  # note | correction | status_change
    created_at = Column(DateTime, default=_utcnow)

    candidate = relationship("Candidate", back_populates="notes")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    level = Column(String(30), default="info")  # info | success | warning | error
    link = Column(String(300), default="")
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=_utcnow)

    recruiter = relationship("User", back_populates="notifications")


class ReportRecord(Base):
    __tablename__ = "report_records"

    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(250), nullable=False)
    report_format = Column(String(20), nullable=False)  # pdf | csv
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0)
    candidate_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=_utcnow)

    recruiter = relationship("User", back_populates="reports")
