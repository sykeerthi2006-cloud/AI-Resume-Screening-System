"""Batch resume upload, duplicate detection, status tracking, and file download API routes."""

from __future__ import annotations

import hashlib
import os
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.core.config import ALLOWED_EXTENSIONS, MAX_BATCH_FILES, MAX_FILE_SIZE_MB, UPLOAD_DIR
from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.models.models import Candidate, Job, Resume, User
from backend.app.services.screening_service import process_resume_batch_task, process_single_resume

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload")
async def upload_resumes(
    background_tasks: BackgroundTasks,
    job_id: int = Form(...),
    files: List[UploadFile] = File(...),
    sync: bool = Form(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Selected job opening not found.")

    if not files:
        raise HTTPException(status_code=400, detail="Please select at least one resume file.")
    if len(files) > MAX_BATCH_FILES:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_BATCH_FILES} resumes allowed per batch.")

    max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    queued_ids: List[int] = []
    skipped_duplicates: List[str] = []
    rejected_files: List[dict] = []

    job_upload_dir = Path(UPLOAD_DIR) / f"job_{job_id}"
    job_upload_dir.mkdir(parents=True, exist_ok=True)

    for upload in files:
        original_name = os.path.basename(upload.filename or "resume")
        ext = os.path.splitext(original_name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            rejected_files.append({
                "filename": original_name,
                "reason": f"Unsupported file format '{ext}'. Allowed: PDF, DOCX, TXT.",
            })
            continue

        content = await upload.read()
        if not content:
            rejected_files.append({"filename": original_name, "reason": "File is empty."})
            continue
        if len(content) > max_bytes:
            rejected_files.append({
                "filename": original_name,
                "reason": f"File exceeds {MAX_FILE_SIZE_MB} MB limit.",
            })
            continue

        file_hash = hashlib.sha256(content).hexdigest()
        existing = (
            db.query(Resume)
            .filter(Resume.job_id == job_id, Resume.file_hash == file_hash)
            .first()
        )
        if existing:
            skipped_duplicates.append(original_name)
            continue

        safe_stored = f"{uuid.uuid4().hex}{ext}"
        stored_path = job_upload_dir / safe_stored
        with open(stored_path, "wb") as out:
            out.write(content)

        resume = Resume(
            job_id=job_id,
            recruiter_id=current_user.id,
            filename=original_name,
            stored_path=str(stored_path),
            file_size=len(content),
            file_type=ext.lstrip("."),
            file_hash=file_hash,
            status="pending",
        )
        db.add(resume)
        db.flush()
        queued_ids.append(resume.id)

    db.commit()

    if queued_ids:
        if sync:
            for rid in queued_ids:
                process_single_resume(db, rid)
        else:
            background_tasks.add_task(process_resume_batch_task, queued_ids, job_id, current_user.id)

    return {
        "job_id": job_id,
        "total_received": len(files),
        "queued_count": len(queued_ids),
        "queued_resume_ids": queued_ids,
        "skipped_duplicates": skipped_duplicates,
        "rejected_files": rejected_files,
        "mode": "sync" if sync else "background",
    }


@router.get("")
def list_resumes(
    job_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Resume).filter(Resume.recruiter_id == current_user.id)
    if job_id:
        q = q.filter(Resume.job_id == job_id)
    if status_filter:
        q = q.filter(Resume.status == status_filter)
    resumes = q.order_by(Resume.uploaded_at.desc()).all()

    summary = {"total": 0, "processed": 0, "processing": 0, "pending": 0, "failed": 0}
    items = []
    # Compute summary for the selected job scope (without status filter)
    sq = db.query(Resume).filter(Resume.recruiter_id == current_user.id)
    if job_id:
        sq = sq.filter(Resume.job_id == job_id)
    for r in sq.all():
        summary["total"] += 1
        if r.status in summary:
            summary[r.status] += 1

    job_names = {j.id: j.title for j in db.query(Job).filter(Job.recruiter_id == current_user.id).all()}
    for r in resumes:
        cand = db.query(Candidate).filter(Candidate.resume_id == r.id).first()
        items.append({
            "id": r.id,
            "job_id": r.job_id,
            "job_title": job_names.get(r.job_id, ""),
            "filename": r.filename,
            "file_size": r.file_size,
            "file_type": r.file_type,
            "status": r.status,
            "extraction_method": r.extraction_method,
            "error_message": r.error_message,
            "uploaded_at": r.uploaded_at,
            "processed_at": r.processed_at,
            "candidate_id": cand.id if cand else None,
            "candidate_name": cand.full_name if cand else None,
            "overall_score": cand.screening_result.overall_score if (cand and cand.screening_result) else None,
        })
    return {"summary": summary, "items": items}


@router.get("/{resume_id}/download")
def download_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.recruiter_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    if not os.path.exists(resume.stored_path):
        raise HTTPException(status_code=404, detail="Stored resume file is no longer available on disk.")
    return FileResponse(path=resume.stored_path, filename=resume.filename)


@router.post("/{resume_id}/retry")
def retry_resume(
    resume_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.recruiter_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    resume.status = "pending"
    resume.error_message = ""
    db.commit()
    background_tasks.add_task(process_resume_batch_task, [resume.id], resume.job_id, current_user.id)
    return {"message": "Resume queued for reprocessing."}


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.recruiter_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    if resume.stored_path and os.path.exists(resume.stored_path):
        try:
            os.remove(resume.stored_path)
        except OSError:
            pass
    db.delete(resume)
    db.commit()
    return {"message": "Resume deleted successfully."}
