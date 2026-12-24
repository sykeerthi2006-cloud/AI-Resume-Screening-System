"""
Background resume processing and screening orchestration service.

Parses uploaded PDF/DOCX/TXT resumes, persists extracted structured candidate data,
runs the deterministic explainable matching engine, and creates notifications.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from ai_engine.matching_engine import DEFAULT_THRESHOLDS, DEFAULT_WEIGHTS, compute_match
from ai_engine.resume_parser import parse_resume_file
from backend.app.database.session import SessionLocal
from backend.app.models.models import (
    Candidate,
    Certification,
    Education,
    Experience,
    ExtractedSkill,
    Job,
    Notification,
    Resume,
    ScreeningResult,
    User,
)


def _create_notification(
    db: Session,
    recruiter_id: int,
    title: str,
    message: str,
    level: str = "info",
    link: str = "",
) -> None:
    db.add(
        Notification(
            recruiter_id=recruiter_id,
            title=title,
            message=message,
            level=level,
            link=link,
        )
    )


def _job_to_dict(job: Job) -> Dict:
    return {
        "id": job.id,
        "title": job.title,
        "description": job.description or "",
        "responsibilities": job.responsibilities or "",
        "required_skills": job.required_skills or [],
        "preferred_skills": job.preferred_skills or [],
        "min_experience_years": job.min_experience_years or 0.0,
        "min_education": job.min_education or "",
        "certifications": job.certifications or [],
    }


def _get_effective_weights(job: Job, recruiter: Optional[User]) -> Dict[str, float]:
    if job.scoring_weights:
        return job.scoring_weights
    if recruiter and recruiter.default_weights:
        return recruiter.default_weights
    return dict(DEFAULT_WEIGHTS)


def _get_effective_thresholds(recruiter: Optional[User]) -> Dict[str, float]:
    if recruiter and recruiter.default_thresholds:
        return recruiter.default_thresholds
    return dict(DEFAULT_THRESHOLDS)


def process_single_resume(db: Session, resume_id: int) -> None:
    """Parse, persist, and score a single resume row. Safe to call in background tasks or tests."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        return

    job = db.query(Job).filter(Job.id == resume.job_id).first()
    recruiter = db.query(User).filter(User.id == resume.recruiter_id).first()
    if not job:
        resume.status = "failed"
        resume.error_message = "Associated job opening no longer exists."
        db.commit()
        return

    resume.status = "processing"
    resume.error_message = ""
    db.commit()

    try:
        parsed = parse_resume_file(resume.stored_path)

        resume.raw_text = parsed["raw_text"]
        resume.extraction_method = parsed["extraction_method"]
        resume.status = "processed"
        resume.processed_at = datetime.now(timezone.utc)

        # Upsert candidate linked to this resume
        candidate = db.query(Candidate).filter(Candidate.resume_id == resume.id).first()
        if not candidate:
            candidate = Candidate(
                resume_id=resume.id,
                job_id=job.id,
                recruiter_id=resume.recruiter_id,
            )
            db.add(candidate)
            db.flush()
        else:
            db.query(ExtractedSkill).filter(ExtractedSkill.candidate_id == candidate.id).delete()
            db.query(Education).filter(Education.candidate_id == candidate.id).delete()
            db.query(Experience).filter(Experience.candidate_id == candidate.id).delete()
            db.query(Certification).filter(Certification.candidate_id == candidate.id).delete()

        candidate.full_name = parsed["full_name"]
        candidate.name_unavailable = parsed["name_unavailable"]
        candidate.email = parsed["email"]
        candidate.phone = parsed["phone"]
        candidate.location = parsed["location"]
        candidate.linkedin_url = parsed["linkedin_url"]
        candidate.github_url = parsed["github_url"]
        candidate.portfolio_url = parsed["portfolio_url"]
        candidate.headline = parsed["headline"]
        candidate.current_designation = parsed["current_designation"]
        candidate.summary = parsed["summary"]
        candidate.total_experience_years = parsed["total_experience_years"]
        candidate.projects = parsed["projects"]
        candidate.internships = parsed["internships"]
        candidate.achievements = parsed["achievements"]
        candidate.publications = parsed["publications"]

        for sk in parsed["skills"]:
            db.add(
                ExtractedSkill(
                    candidate_id=candidate.id,
                    skill_name=sk["name"],
                    category=sk.get("category", "other"),
                    evidence=sk.get("evidence", ""),
                )
            )
        for edu in parsed["education"]:
            db.add(
                Education(
                    candidate_id=candidate.id,
                    degree=edu.get("degree"),
                    specialization=edu.get("specialization"),
                    institution=edu.get("institution"),
                    graduation_year=edu.get("graduation_year"),
                    evidence=edu.get("evidence", ""),
                )
            )
        for exp in parsed["experience"]:
            db.add(
                Experience(
                    candidate_id=candidate.id,
                    title=exp.get("title"),
                    company=exp.get("company"),
                    start_date=exp.get("start_date"),
                    end_date=exp.get("end_date"),
                    duration_months=exp.get("duration_months"),
                    description=exp.get("description", ""),
                    evidence=exp.get("evidence", ""),
                )
            )
        for cert in parsed["certifications"]:
            db.add(
                Certification(
                    candidate_id=candidate.id,
                    title=(cert.get("title") or "Certification")[:300],
                    description=cert.get("description", ""),
                )
            )

        weights = _get_effective_weights(job, recruiter)
        thresholds = _get_effective_thresholds(recruiter)
        match = compute_match(parsed, _job_to_dict(job), weights=weights, thresholds=thresholds)

        existing_result = db.query(ScreeningResult).filter(ScreeningResult.candidate_id == candidate.id).first()
        if not existing_result:
            existing_result = ScreeningResult(job_id=job.id, candidate_id=candidate.id)
            db.add(existing_result)

        existing_result.overall_score = match["overall_score"]
        existing_result.category = match["category"]
        existing_result.technical_skills_score = match["technical_skills_score"]
        existing_result.experience_score = match["experience_score"]
        existing_result.education_score = match["education_score"]
        existing_result.projects_score = match["projects_score"]
        existing_result.certifications_score = match["certifications_score"]
        existing_result.semantic_similarity_score = match["semantic_similarity_score"]
        existing_result.mandatory_coverage = match["mandatory_coverage"]
        existing_result.cosine_similarity_raw = match["cosine_similarity_raw"]
        existing_result.matched_skills = match["matched_skills"]
        existing_result.partial_skills = match["partial_skills"]
        existing_result.missing_required_skills = match["missing_required_skills"]
        existing_result.missing_preferred_skills = match["missing_preferred_skills"]
        existing_result.additional_skills = match["additional_skills"]
        existing_result.strengths = match["strengths"]
        existing_result.areas_to_evaluate = match["areas_to_evaluate"]
        existing_result.evidence = match["evidence"]
        existing_result.explanation = match["explanation"]
        existing_result.weights_used = match["weights_used"]
        existing_result.screened_at = datetime.now(timezone.utc)

        if match["category"] == "Requires Manual Review" and candidate.status == "new":
            candidate.status = "manual_review"

        db.commit()

    except Exception as exc:
        db.rollback()
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if resume:
            resume.status = "failed"
            resume.error_message = str(exc)[:500]
            _create_notification(
                db,
                resume.recruiter_id,
                "Resume processing failed",
                f"Could not process '{resume.filename}': {str(exc)[:180]}",
                level="error",
                link="/processing",
            )
            db.commit()


def process_resume_batch_task(resume_ids: List[int], job_id: int, recruiter_id: int) -> None:
    """Background worker entrypoint using its own DB session."""
    db = SessionLocal()
    try:
        succeeded = 0
        failed = 0
        for rid in resume_ids:
            process_single_resume(db, rid)
            r = db.query(Resume).filter(Resume.id == rid).first()
            if r and r.status == "processed":
                succeeded += 1
            else:
                failed += 1

        job = db.query(Job).filter(Job.id == job_id).first()
        job_title = job.title if job else f"Job #{job_id}"
        level = "success" if failed == 0 else "warning"
        _create_notification(
            db,
            recruiter_id,
            "Screening batch completed",
            f"Finished screening {len(resume_ids)} resume(s) for '{job_title}': {succeeded} succeeded, {failed} failed.",
            level=level,
            link=f"/rankings?job_id={job_id}",
        )
        db.commit()
    finally:
        db.close()


def rescore_job_candidates(db: Session, job: Job, recruiter: Optional[User]) -> int:
    """Re-run matching for all already-parsed candidates of a job (e.g., after editing requirements or weights)."""
    candidates = db.query(Candidate).filter(Candidate.job_id == job.id).all()
    weights = _get_effective_weights(job, recruiter)
    thresholds = _get_effective_thresholds(recruiter)
    job_dict = _job_to_dict(job)

    for candidate in candidates:
        resume = candidate.resume
        parsed = {
            "raw_text": resume.raw_text if resume else "",
            "name_unavailable": candidate.name_unavailable,
            "summary": candidate.summary,
            "total_experience_years": candidate.total_experience_years or 0.0,
            "skills": [
                {"name": s.skill_name, "category": s.category, "evidence": s.evidence}
                for s in candidate.skills
            ],
            "experience": [
                {
                    "title": e.title,
                    "company": e.company,
                    "description": e.description,
                }
                for e in candidate.experience_items
            ],
            "education": [
                {
                    "degree": e.degree,
                    "specialization": e.specialization,
                    "institution": e.institution,
                }
                for e in candidate.education_items
            ],
            "projects": candidate.projects or [],
            "internships": candidate.internships or [],
            "certifications": [
                {"title": c.title, "description": c.description} for c in candidate.certifications
            ],
            "achievements": candidate.achievements or [],
            "publications": candidate.publications or [],
        }

        match = compute_match(parsed, job_dict, weights=weights, thresholds=thresholds)
        result = candidate.screening_result
        if not result:
            result = ScreeningResult(job_id=job.id, candidate_id=candidate.id)
            db.add(result)

        result.overall_score = match["overall_score"]
        result.category = match["category"]
        result.technical_skills_score = match["technical_skills_score"]
        result.experience_score = match["experience_score"]
        result.education_score = match["education_score"]
        result.projects_score = match["projects_score"]
        result.certifications_score = match["certifications_score"]
        result.semantic_similarity_score = match["semantic_similarity_score"]
        result.mandatory_coverage = match["mandatory_coverage"]
        result.cosine_similarity_raw = match["cosine_similarity_raw"]
        result.matched_skills = match["matched_skills"]
        result.partial_skills = match["partial_skills"]
        result.missing_required_skills = match["missing_required_skills"]
        result.missing_preferred_skills = match["missing_preferred_skills"]
        result.additional_skills = match["additional_skills"]
        result.strengths = match["strengths"]
        result.areas_to_evaluate = match["areas_to_evaluate"]
        result.evidence = match["evidence"]
        result.explanation = match["explanation"]
        result.weights_used = match["weights_used"]
        result.screened_at = datetime.now(timezone.utc)

    db.commit()
    return len(candidates)
