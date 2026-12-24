"""Candidate ranking, profile detail, comparison, shortlisting, notes, and manual corrections API."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.models import Candidate, Job, Notification, RecruiterNote, ScreeningResult, User
from backend.app.schemas.schemas import (
    CandidateCorrectionRequest,
    CandidateStatusUpdate,
    CompareRequest,
    NoteCreateRequest,
)

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])


def _serialize_candidate_row(cand: Candidate, res: Optional[ScreeningResult], job: Optional[Job], rank: Optional[int] = None) -> dict:
    return {
        "rank": rank,
        "id": cand.id,
        "job_id": cand.job_id,
        "job_title": job.title if job else "",
        "company_name": job.company_name if job else "",
        "resume_id": cand.resume_id,
        "filename": cand.resume.filename if cand.resume else "",
        "full_name": cand.full_name,
        "name_unavailable": cand.name_unavailable,
        "email": cand.email,
        "phone": cand.phone,
        "location": cand.location,
        "headline": cand.headline or cand.current_designation,
        "total_experience_years": cand.total_experience_years or 0.0,
        "education_summary": (
            f"{cand.education_items[0].degree or ''} {cand.education_items[0].specialization or ''}".strip()
            if cand.education_items
            else "Unavailable"
        ),
        "status": cand.status,
        "is_shortlisted": bool(cand.is_shortlisted),
        "overall_score": res.overall_score if res else 0.0,
        "category": res.category if res else "Requires Manual Review",
        "technical_skills_score": res.technical_skills_score if res else 0.0,
        "experience_score": res.experience_score if res else 0.0,
        "education_score": res.education_score if res else 0.0,
        "projects_score": res.projects_score if res else 0.0,
        "certifications_score": res.certifications_score if res else 0.0,
        "semantic_similarity_score": res.semantic_similarity_score if res else 0.0,
        "mandatory_coverage": res.mandatory_coverage if res else None,
        "matched_skills": res.matched_skills if res else [],
        "partial_skills": res.partial_skills if res else [],
        "missing_required_skills": res.missing_required_skills if res else [],
        "additional_skills": res.additional_skills if res else [],
        "screened_at": res.screened_at if res else cand.created_at,
    }


@router.get("")
def list_candidates(
    job_id: Optional[int] = Query(default=None),
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    shortlisted_only: bool = Query(default=False),
    min_score: Optional[float] = Query(default=None),
    max_score: Optional[float] = Query(default=None),
    min_experience: Optional[float] = Query(default=None),
    skill: Optional[str] = Query(default=None),
    education: Optional[str] = Query(default=None),
    sort_by: str = Query(default="score"),
    sort_order: str = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = (
        db.query(Candidate, ScreeningResult, Job)
        .outerjoin(ScreeningResult, ScreeningResult.candidate_id == Candidate.id)
        .join(Job, Job.id == Candidate.job_id)
        .filter(Candidate.recruiter_id == current_user.id)
    )
    if job_id:
        q = q.filter(Candidate.job_id == job_id)
    if shortlisted_only:
        q = q.filter(Candidate.is_shortlisted.is_(True))
    if status_filter:
        q = q.filter(Candidate.status == status_filter)
    if category:
        q = q.filter(ScreeningResult.category == category)
    if min_score is not None:
        q = q.filter(ScreeningResult.overall_score >= min_score)
    if max_score is not None:
        q = q.filter(ScreeningResult.overall_score <= max_score)
    if min_experience is not None:
        q = q.filter(Candidate.total_experience_years >= min_experience)
    if search:
        pat = f"%{search.strip()}%"
        q = q.filter(Candidate.full_name.ilike(pat) | Candidate.email.ilike(pat) | Candidate.headline.ilike(pat))

    rows = q.all()

    # In-memory filters for JSON skill arrays and education text
    if skill:
        sk_low = skill.strip().lower()
        rows = [
            (c, r, j)
            for (c, r, j) in rows
            if any(sk_low in s.skill_name.lower() for s in c.skills)
            or (r and any(sk_low in ms.lower() for ms in (r.matched_skills or [])))
        ]
    if education:
        ed_low = education.strip().lower()
        rows = [
            (c, r, j)
            for (c, r, j) in rows
            if any(
                ed_low in (e.degree or "").lower() or ed_low in (e.specialization or "").lower()
                for e in c.education_items
            )
        ]

    # Sort dynamically
    reverse = sort_order.lower() != "asc"
    if sort_by == "name":
        rows.sort(key=lambda x: (x[0].full_name or "").lower(), reverse=reverse)
    elif sort_by == "experience":
        rows.sort(key=lambda x: x[0].total_experience_years or 0.0, reverse=reverse)
    elif sort_by == "date":
        rows.sort(key=lambda x: x[0].created_at, reverse=reverse)
    else:
        rows.sort(key=lambda x: x[1].overall_score if x[1] else 0.0, reverse=reverse)

    total = len(rows)
    start = (page - 1) * page_size
    paged = rows[start : start + page_size]

    # Compute true rank based on score descending
    score_order = sorted(rows, key=lambda x: x[1].overall_score if x[1] else 0.0, reverse=True)
    rank_map = {item[0].id: idx for idx, item in enumerate(score_order, start=1)}

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [_serialize_candidate_row(c, r, j, rank=rank_map.get(c.id)) for (c, r, j) in paged],
    }


@router.post("/compare")
def compare_candidates(
    payload: CompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    candidates = (
        db.query(Candidate)
        .filter(Candidate.id.in_(payload.candidate_ids), Candidate.recruiter_id == current_user.id)
        .all()
    )
    if len(candidates) < 2:
        raise HTTPException(status_code=400, detail="Select at least 2 valid candidates to compare.")

    result = []
    for c in candidates:
        job = db.query(Job).filter(Job.id == c.job_id).first()
        res = c.screening_result
        result.append({
            **_serialize_candidate_row(c, res, job),
            "certifications_count": len(c.certifications),
            "certifications": [ct.title for ct in c.certifications],
            "projects_count": len(c.projects or []),
            "internships_count": len(c.internships or []),
            "skills": [s.skill_name for s in c.skills],
            "education": [
                {
                    "degree": e.degree,
                    "specialization": e.specialization,
                    "institution": e.institution,
                    "graduation_year": e.graduation_year,
                }
                for e in c.education_items
            ],
            "strengths": res.strengths if res else [],
            "areas_to_evaluate": res.areas_to_evaluate if res else [],
        })
    return {"candidates": result}


@router.get("/{candidate_id}")
def get_candidate_profile(
    candidate_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cand = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id, Candidate.recruiter_id == current_user.id)
        .first()
    )
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    job = db.query(Job).filter(Job.id == cand.job_id).first()
    res = cand.screening_result
    notes = (
        db.query(RecruiterNote)
        .filter(RecruiterNote.candidate_id == cand.id)
        .order_by(RecruiterNote.created_at.desc())
        .all()
    )

    return {
        "id": cand.id,
        "resume_id": cand.resume_id,
        "filename": cand.resume.filename if cand.resume else "",
        "file_type": cand.resume.file_type if cand.resume else "",
        "extraction_method": cand.resume.extraction_method if cand.resume else "",
        "raw_text": cand.resume.raw_text if cand.resume else "",
        "job": {
            "id": job.id,
            "title": job.title,
            "company_name": job.company_name,
            "required_skills": job.required_skills or [],
            "preferred_skills": job.preferred_skills or [],
            "min_experience_years": job.min_experience_years or 0.0,
            "min_education": job.min_education or "",
        }
        if job
        else None,
        "full_name": cand.full_name,
        "name_unavailable": cand.name_unavailable,
        "email": cand.email,
        "phone": cand.phone,
        "location": cand.location,
        "linkedin_url": cand.linkedin_url,
        "github_url": cand.github_url,
        "portfolio_url": cand.portfolio_url,
        "headline": cand.headline or cand.current_designation,
        "current_designation": cand.current_designation,
        "summary": cand.summary,
        "total_experience_years": cand.total_experience_years or 0.0,
        "status": cand.status,
        "is_shortlisted": bool(cand.is_shortlisted),
        "skills": [
            {"id": s.id, "skill_name": s.skill_name, "category": s.category, "evidence": s.evidence}
            for s in cand.skills
        ],
        "education": [
            {
                "id": e.id,
                "degree": e.degree,
                "specialization": e.specialization,
                "institution": e.institution,
                "graduation_year": e.graduation_year,
                "evidence": e.evidence,
            }
            for e in cand.education_items
        ],
        "experience": [
            {
                "id": e.id,
                "title": e.title,
                "company": e.company,
                "start_date": e.start_date,
                "end_date": e.end_date,
                "duration_months": e.duration_months,
                "description": e.description,
                "evidence": e.evidence,
            }
            for e in cand.experience_items
        ],
        "certifications": [
            {"id": c.id, "title": c.title, "description": c.description} for c in cand.certifications
        ],
        "projects": cand.projects or [],
        "internships": cand.internships or [],
        "achievements": cand.achievements or [],
        "publications": cand.publications or [],
        "screening": {
            "overall_score": res.overall_score,
            "category": res.category,
            "technical_skills_score": res.technical_skills_score,
            "experience_score": res.experience_score,
            "education_score": res.education_score,
            "projects_score": res.projects_score,
            "certifications_score": res.certifications_score,
            "semantic_similarity_score": res.semantic_similarity_score,
            "mandatory_coverage": res.mandatory_coverage,
            "cosine_similarity_raw": res.cosine_similarity_raw,
            "matched_skills": res.matched_skills or [],
            "partial_skills": res.partial_skills or [],
            "missing_required_skills": res.missing_required_skills or [],
            "missing_preferred_skills": res.missing_preferred_skills or [],
            "additional_skills": res.additional_skills or [],
            "strengths": res.strengths or [],
            "areas_to_evaluate": res.areas_to_evaluate or [],
            "evidence": res.evidence or [],
            "explanation": res.explanation or "",
            "weights_used": res.weights_used or {},
            "screened_at": res.screened_at,
        }
        if res
        else None,
        "notes": [
            {"id": n.id, "content": n.content, "note_type": n.note_type, "created_at": n.created_at}
            for n in notes
        ],
    }


@router.post("/{candidate_id}/shortlist")
def toggle_shortlist(
    candidate_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cand = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id, Candidate.recruiter_id == current_user.id)
        .first()
    )
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    cand.is_shortlisted = not bool(cand.is_shortlisted)
    if cand.is_shortlisted:
        cand.status = "shortlisted"
        db.add(
            Notification(
                recruiter_id=current_user.id,
                title="Candidate shortlisted",
                message=f"{cand.full_name} was added to your shortlist.",
                level="success",
                link=f"/candidates/{cand.id}",
            )
        )
    elif cand.status == "shortlisted":
        cand.status = "reviewed"

    db.commit()
    return {"id": cand.id, "is_shortlisted": cand.is_shortlisted, "status": cand.status}


@router.put("/{candidate_id}/status")
def update_status(
    candidate_id: int,
    payload: CandidateStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cand = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id, Candidate.recruiter_id == current_user.id)
        .first()
    )
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    cand.status = payload.status
    cand.is_shortlisted = payload.status == "shortlisted"
    db.add(
        RecruiterNote(
            candidate_id=cand.id,
            recruiter_id=current_user.id,
            content=f"Status updated to '{payload.status.replace('_', ' ').title()}'.",
            note_type="status_change",
        )
    )
    db.commit()
    return {"id": cand.id, "status": cand.status, "is_shortlisted": cand.is_shortlisted}


@router.put("/{candidate_id}/correct")
def correct_candidate(
    candidate_id: int,
    payload: CandidateCorrectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cand = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id, Candidate.recruiter_id == current_user.id)
        .first()
    )
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    data = payload.model_dump(exclude_unset=True, exclude={"reason"})
    changed = []
    for k, v in data.items():
        if v is not None:
            setattr(cand, k, v)
            changed.append(k)
    if "full_name" in changed:
        cand.name_unavailable = False

    if changed:
        db.add(
            RecruiterNote(
                candidate_id=cand.id,
                recruiter_id=current_user.id,
                content=f"Manual correction applied to: {', '.join(changed)}. Reason: {payload.reason}",
                note_type="correction",
            )
        )
    db.commit()
    return {"message": "Candidate record updated.", "updated_fields": changed}


@router.post("/{candidate_id}/notes")
def add_note(
    candidate_id: int,
    payload: NoteCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cand = (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id, Candidate.recruiter_id == current_user.id)
        .first()
    )
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    note = RecruiterNote(
        candidate_id=cand.id,
        recruiter_id=current_user.id,
        content=payload.content.strip(),
        note_type="note",
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"id": note.id, "content": note.content, "note_type": note.note_type, "created_at": note.created_at}
