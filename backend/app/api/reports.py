"""PDF & CSV report generation and download endpoints."""

from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.models import Job, ReportRecord, User
from backend.app.schemas.schemas import ReportGenerateRequest
from backend.app.services.report_service import generate_screening_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("")
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reports = (
        db.query(ReportRecord)
        .filter(ReportRecord.recruiter_id == current_user.id)
        .order_by(ReportRecord.created_at.desc())
        .all()
    )
    job_map = {j.id: j.title for j in db.query(Job).filter(Job.recruiter_id == current_user.id).all()}
    return [
        {
            "id": r.id,
            "job_id": r.job_id,
            "job_title": job_map.get(r.job_id, "All Jobs"),
            "title": r.title,
            "report_format": r.report_format,
            "file_size": r.file_size,
            "candidate_count": r.candidate_count,
            "created_at": r.created_at,
        }
        for r in reports
    ]


@router.post("/generate")
def create_report(
    payload: ReportGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.job_id:
        job = db.query(Job).filter(Job.id == payload.job_id, Job.recruiter_id == current_user.id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Selected job opening not found.")
    rec = generate_screening_report(
        db=db,
        recruiter_id=current_user.id,
        report_format=payload.report_format,
        job_id=payload.job_id,
        title=payload.title,
    )
    return {
        "id": rec.id,
        "title": rec.title,
        "report_format": rec.report_format,
        "file_size": rec.file_size,
        "candidate_count": rec.candidate_count,
        "created_at": rec.created_at,
    }


@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(ReportRecord)
        .filter(ReportRecord.id == report_id, ReportRecord.recruiter_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Report not found.")
    if not os.path.exists(rec.file_path):
        raise HTTPException(status_code=404, detail="Report file missing from disk.")
    media = "application/pdf" if rec.report_format == "pdf" else "text/csv"
    return FileResponse(path=rec.file_path, media_type=media, filename=os.path.basename(rec.file_path))


@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(ReportRecord)
        .filter(ReportRecord.id == report_id, ReportRecord.recruiter_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Report not found.")
    if os.path.exists(rec.file_path):
        try:
            os.remove(rec.file_path)
        except OSError:
            pass
    db.delete(rec)
    db.commit()
    return {"message": "Report deleted."}
