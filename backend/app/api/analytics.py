"""Database-backed dashboard statistics and analytics visualization endpoints."""

from __future__ import annotations

from collections import Counter
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.models import Candidate, ExtractedSkill, Job, Resume, ScreeningResult, User

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = current_user.id
    total_jobs = db.query(func.count(Job.id)).filter(Job.recruiter_id == uid).scalar() or 0
    active_jobs = db.query(func.count(Job.id)).filter(Job.recruiter_id == uid, Job.is_active.is_(True)).scalar() or 0
    total_resumes = db.query(func.count(Resume.id)).filter(Resume.recruiter_id == uid).scalar() or 0
    screened = (
        db.query(func.count(ScreeningResult.id))
        .join(Candidate, Candidate.id == ScreeningResult.candidate_id)
        .filter(Candidate.recruiter_id == uid)
        .scalar()
        or 0
    )
    shortlisted = (
        db.query(func.count(Candidate.id))
        .filter(Candidate.recruiter_id == uid, Candidate.is_shortlisted.is_(True))
        .scalar()
        or 0
    )
    pending_reviews = (
        db.query(func.count(Candidate.id))
        .filter(Candidate.recruiter_id == uid, Candidate.status.in_(["new", "manual_review"]))
        .scalar()
        or 0
    )
    avg_score = (
        db.query(func.avg(ScreeningResult.overall_score))
        .join(Candidate, Candidate.id == ScreeningResult.candidate_id)
        .filter(Candidate.recruiter_id == uid)
        .scalar()
        or 0.0
    )

    # Top-performing jobs
    jobs = db.query(Job).filter(Job.recruiter_id == uid).order_by(Job.created_at.desc()).limit(5).all()
    top_jobs = []
    for j in jobs:
        j_count = db.query(func.count(ScreeningResult.id)).filter(ScreeningResult.job_id == j.id).scalar() or 0
        j_avg = db.query(func.avg(ScreeningResult.overall_score)).filter(ScreeningResult.job_id == j.id).scalar() or 0.0
        j_short = (
            db.query(func.count(Candidate.id))
            .filter(Candidate.job_id == j.id, Candidate.is_shortlisted.is_(True))
            .scalar()
            or 0
        )
        top_jobs.append({
            "id": j.id,
            "title": j.title,
            "company_name": j.company_name,
            "location": j.location,
            "is_active": j.is_active,
            "screened_count": int(j_count),
            "shortlisted_count": int(j_short),
            "avg_score": round(float(j_avg), 1),
        })

    # Recently shortlisted candidates
    recent_shortlisted_rows = (
        db.query(Candidate, ScreeningResult, Job)
        .outerjoin(ScreeningResult, ScreeningResult.candidate_id == Candidate.id)
        .join(Job, Job.id == Candidate.job_id)
        .filter(Candidate.recruiter_id == uid, Candidate.is_shortlisted.is_(True))
        .order_by(Candidate.updated_at.desc())
        .limit(5)
        .all()
    )
    recent_shortlisted = [
        {
            "id": c.id,
            "full_name": c.full_name,
            "headline": c.headline or c.current_designation or job.title,
            "job_title": job.title,
            "overall_score": r.overall_score if r else 0.0,
        }
        for c, r, job in recent_shortlisted_rows
    ]

    # Top recommended candidates
    recommended_rows = (
        db.query(Candidate, ScreeningResult, Job)
        .join(ScreeningResult, ScreeningResult.candidate_id == Candidate.id)
        .join(Job, Job.id == Candidate.job_id)
        .filter(Candidate.recruiter_id == uid)
        .order_by(ScreeningResult.overall_score.desc())
        .limit(5)
        .all()
    )
    recommendations = [
        {
            "id": c.id,
            "full_name": c.full_name,
            "headline": c.headline or c.current_designation or "Candidate",
            "job_id": job.id,
            "job_title": job.title,
            "overall_score": r.overall_score,
            "category": r.category,
            "matched_skills": (r.matched_skills or [])[:5],
            "is_shortlisted": bool(c.is_shortlisted),
        }
        for c, r, job in recommended_rows
    ]

    # Recent screening activities
    activity_rows = (
        db.query(Resume, Job)
        .join(Job, Job.id == Resume.job_id)
        .filter(Resume.recruiter_id == uid)
        .order_by(Resume.uploaded_at.desc())
        .limit(6)
        .all()
    )
    recent_activity = [
        {
            "id": r.id,
            "filename": r.filename,
            "job_title": j.title,
            "status": r.status,
            "uploaded_at": r.uploaded_at,
        }
        for r, j in activity_rows
    ]

    return {
        "stats": {
            "total_jobs": int(total_jobs),
            "active_jobs": int(active_jobs),
            "total_resumes": int(total_resumes),
            "candidates_screened": int(screened),
            "candidates_shortlisted": int(shortlisted),
            "avg_matching_score": round(float(avg_score), 1),
            "pending_reviews": int(pending_reviews),
        },
        "top_jobs": top_jobs,
        "recent_shortlisted": recent_shortlisted,
        "recommendations": recommendations,
        "recent_activity": recent_activity,
    }


@router.get("/overview")
def get_analytics_overview(
    job_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = current_user.id

    rq = db.query(Resume).filter(Resume.recruiter_id == uid)
    cq = db.query(Candidate).filter(Candidate.recruiter_id == uid)
    sq = (
        db.query(ScreeningResult)
        .join(Candidate, Candidate.id == ScreeningResult.candidate_id)
        .filter(Candidate.recruiter_id == uid)
    )
    if job_id:
        rq = rq.filter(Resume.job_id == job_id)
        cq = cq.filter(Candidate.job_id == job_id)
        sq = sq.filter(ScreeningResult.job_id == job_id)

    resumes = rq.all()
    candidates = cq.all()
    results = sq.all()

    total_jobs = db.query(func.count(Job.id)).filter(Job.recruiter_id == uid).scalar() or 0

    # Processing status breakdown
    proc_counts = Counter(r.status for r in resumes)
    processing_rates = [
        {"name": "Processed", "value": proc_counts.get("processed", 0)},
        {"name": "Failed", "value": proc_counts.get("failed", 0)},
        {"name": "Pending", "value": proc_counts.get("pending", 0) + proc_counts.get("processing", 0)},
    ]

    # Score category distribution
    cat_order = ["Excellent Match", "Strong Match", "Moderate Match", "Low Match", "Requires Manual Review"]
    cat_counts = Counter(r.category for r in results)
    category_distribution = [{"name": k, "value": cat_counts.get(k, 0)} for k in cat_order]

    # Status breakdown
    status_counts = Counter("shortlisted" if c.is_shortlisted else c.status for c in candidates)
    status_distribution = [
        {"name": "Shortlisted", "value": status_counts.get("shortlisted", 0)},
        {"name": "Reviewed", "value": status_counts.get("reviewed", 0)},
        {"name": "Manual Review", "value": status_counts.get("manual_review", 0)},
        {"name": "New", "value": status_counts.get("new", 0)},
        {"name": "Archived", "value": status_counts.get("archived", 0)},
    ]

    # Top skill distribution
    cand_ids = [c.id for c in candidates]
    skill_counter: Counter = Counter()
    if cand_ids:
        skills_rows = db.query(ExtractedSkill.skill_name).filter(ExtractedSkill.candidate_id.in_(cand_ids)).all()
        skill_counter.update(row[0] for row in skills_rows)
    skill_distribution = [{"name": k, "count": v} for k, v in skill_counter.most_common(12)]

    # Experience distribution
    exp_buckets = {"0-1 yrs": 0, "1-3 yrs": 0, "3-5 yrs": 0, "5-8 yrs": 0, "8+ yrs": 0}
    for c in candidates:
        y = c.total_experience_years or 0.0
        if y < 1:
            exp_buckets["0-1 yrs"] += 1
        elif y < 3:
            exp_buckets["1-3 yrs"] += 1
        elif y < 5:
            exp_buckets["3-5 yrs"] += 1
        elif y < 8:
            exp_buckets["5-8 yrs"] += 1
        else:
            exp_buckets["8+ yrs"] += 1
    experience_distribution = [{"range": k, "count": v} for k, v in exp_buckets.items()]

    # Education distribution
    edu_counter: Counter = Counter()
    for c in candidates:
        if c.education_items and c.education_items[0].degree:
            edu_counter[c.education_items[0].degree] += 1
        else:
            edu_counter["Unavailable"] += 1
    education_distribution = [{"name": k, "count": v} for k, v in edu_counter.most_common(8)]

    avg_score = round(sum(r.overall_score for r in results) / len(results), 1) if results else 0.0
    success_rate = (
        round((proc_counts.get("processed", 0) / len(resumes)) * 100.0, 1) if resumes else 0.0
    )

    return {
        "summary": {
            "total_jobs": int(total_jobs),
            "total_resumes": len(resumes),
            "candidates_screened": len(results),
            "candidates_shortlisted": sum(1 for c in candidates if c.is_shortlisted),
            "avg_matching_score": avg_score,
            "processing_success_rate": success_rate,
        },
        "category_distribution": category_distribution,
        "status_distribution": status_distribution,
        "skill_distribution": skill_distribution,
        "experience_distribution": experience_distribution,
        "education_distribution": education_distribution,
        "processing_rates": processing_rates,
    }
