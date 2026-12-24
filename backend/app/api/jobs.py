"""Job Description management and automatic requirement extraction routes."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ai_engine.jd_analyzer import analyze_job_description
from backend.app.core.config import DEFAULT_SCORING_WEIGHTS
from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.models import Candidate, Job, Resume, ScreeningResult, User
from backend.app.schemas.schemas import (
    JDAnalyzeRequest,
    JobCreateRequest,
    JobResponse,
    JobUpdateRequest,
)
from backend.app.services.screening_service import rescore_job_candidates

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


def _serialize_job(db: Session, job: Job) -> JobResponse:
    resume_count = db.query(func.count(Resume.id)).filter(Resume.job_id == job.id).scalar() or 0
    screened_count = db.query(func.count(ScreeningResult.id)).filter(ScreeningResult.job_id == job.id).scalar() or 0
    shortlisted_count = (
        db.query(func.count(Candidate.id))
        .filter(Candidate.job_id == job.id, Candidate.is_shortlisted.is_(True))
        .scalar()
        or 0
    )
    avg_score = (
        db.query(func.avg(ScreeningResult.overall_score)).filter(ScreeningResult.job_id == job.id).scalar() or 0.0
    )
    return JobResponse(
        id=job.id,
        title=job.title,
        company_name=job.company_name,
        department=job.department or "",
        location=job.location or "",
        employment_type=job.employment_type or "Full-time",
        min_experience_years=job.min_experience_years or 0.0,
        min_education=job.min_education or "",
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        soft_skills=job.soft_skills or [],
        certifications=job.certifications or [],
        tools_and_technologies=job.tools_and_technologies or [],
        responsibilities=job.responsibilities or "",
        description=job.description,
        extracted_requirements=job.extracted_requirements or {},
        scoring_weights=job.scoring_weights or dict(DEFAULT_SCORING_WEIGHTS),
        is_active=bool(job.is_active),
        resume_count=int(resume_count),
        screened_count=int(screened_count),
        shortlisted_count=int(shortlisted_count),
        avg_score=round(float(avg_score), 1),
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.post("/analyze")
def analyze_jd(payload: JDAnalyzeRequest, _current_user: User = Depends(get_current_user)):
    """Analyze a job description and return structured requirements for recruiter review."""
    return analyze_job_description(
        description=payload.description,
        explicit_required_skills=payload.required_skills,
        explicit_preferred_skills=payload.preferred_skills,
        explicit_responsibilities=payload.responsibilities,
    )


@router.get("", response_model=List[JobResponse])
def list_jobs(
    active_only: bool = Query(default=False),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Job).filter(Job.recruiter_id == current_user.id)
    if active_only:
        q = q.filter(Job.is_active.is_(True))
    if search:
        pattern = f"%{search.strip()}%"
        q = q.filter(Job.title.ilike(pattern) | Job.company_name.ilike(pattern) | Job.department.ilike(pattern))
    jobs = q.order_by(Job.created_at.desc()).all()
    return [_serialize_job(db, j) for j in jobs]


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    extracted = analyze_job_description(
        description=payload.description,
        explicit_required_skills=payload.required_skills,
        explicit_preferred_skills=payload.preferred_skills,
        explicit_responsibilities=payload.responsibilities,
    )

    req_skills = payload.required_skills if payload.required_skills else extracted["required_technical_skills"]
    pref_skills = payload.preferred_skills if payload.preferred_skills else extracted["preferred_technical_skills"]
    soft_skills = payload.soft_skills if payload.soft_skills else extracted["soft_skills"]
    certs = payload.certifications if payload.certifications else extracted["certifications"]
    tools = payload.tools_and_technologies if payload.tools_and_technologies else extracted["tools_and_technologies"]
    min_exp = payload.min_experience_years or (extracted["min_experience_years"] or 0.0)
    min_edu = payload.min_education or (
        extracted["educational_requirements"][0] if extracted["educational_requirements"] else ""
    )

    weights = payload.scoring_weights or (current_user.default_weights or dict(DEFAULT_SCORING_WEIGHTS))
    job = Job(
        recruiter_id=current_user.id,
        title=payload.title.strip(),
        company_name=payload.company_name.strip(),
        department=(payload.department or "").strip(),
        location=(payload.location or "").strip(),
        employment_type=payload.employment_type or "Full-time",
        min_experience_years=min_exp,
        min_education=min_edu,
        required_skills=req_skills,
        preferred_skills=pref_skills,
        soft_skills=soft_skills,
        certifications=certs,
        tools_and_technologies=tools,
        responsibilities=payload.responsibilities or "",
        description=payload.description.strip(),
        extracted_requirements=extracted,
        scoring_weights=weights,
        is_active=True,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return _serialize_job(db, job)


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found.")
    return _serialize_job(db, job)


@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    payload: JobUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found.")

    data = payload.model_dump(exclude_unset=True)
    rescore_needed = any(
        k in data
        for k in (
            "required_skills",
            "preferred_skills",
            "min_experience_years",
            "min_education",
            "certifications",
            "scoring_weights",
            "description",
            "responsibilities",
        )
    )
    for key, val in data.items():
        if val is not None:
            setattr(job, key, val)

    if "description" in data or "responsibilities" in data:
        job.extracted_requirements = analyze_job_description(
            description=job.description,
            explicit_required_skills=job.required_skills,
            explicit_preferred_skills=job.preferred_skills,
            explicit_responsibilities=job.responsibilities,
        )

    db.commit()
    db.refresh(job)

    if rescore_needed:
        rescore_job_candidates(db, job, current_user)

    return _serialize_job(db, job)


@router.post("/{job_id}/rescore")
def rescore_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found.")
    count = rescore_job_candidates(db, job, current_user)
    return {"message": f"Re-evaluated {count} candidate(s).", "rescored_count": count}


@router.delete("/{job_id}")
def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job opening not found.")
    db.delete(job)
    db.commit()
    return {"message": "Job opening deleted successfully."}
