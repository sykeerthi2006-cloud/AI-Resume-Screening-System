"""PDF (ReportLab) and CSV screening report generator."""

from __future__ import annotations

import csv
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from backend.app.core.config import REPORTS_DIR, RESPONSIBLE_AI_NOTICE
from backend.app.models.models import Candidate, Job, Notification, ReportRecord, ScreeningResult


def _safe_slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", text).strip("_")[:40] or "report"


def generate_screening_report(
    db: Session,
    recruiter_id: int,
    report_format: str,
    job_id: Optional[int] = None,
    title: Optional[str] = None,
) -> ReportRecord:
    query = (
        db.query(Candidate, ScreeningResult, Job)
        .join(ScreeningResult, ScreeningResult.candidate_id == Candidate.id)
        .join(Job, Job.id == Candidate.job_id)
        .filter(Candidate.recruiter_id == recruiter_id)
    )
    job_obj = None
    if job_id:
        job_obj = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == recruiter_id).first()
        query = query.filter(Candidate.job_id == job_id)

    rows = query.order_by(ScreeningResult.overall_score.desc()).all()

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_title = title or (
        f"Screening Report - {job_obj.title}" if job_obj else "All Jobs Candidate Screening Report"
    )
    filename = f"{_safe_slug(report_title)}_{timestamp}.{report_format}"
    file_path = Path(REPORTS_DIR) / filename

    if report_format == "csv":
        with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Rank",
                "Candidate Name",
                "Job Title",
                "Email",
                "Phone",
                "Location",
                "Overall Score",
                "Category",
                "Technical Skills Score",
                "Experience Score",
                "Education Score",
                "Projects Score",
                "Certifications Score",
                "Semantic Similarity Score",
                "Experience (Years)",
                "Matched Skills",
                "Missing Required Skills",
                "Status",
                "Shortlisted",
                "Explanation",
            ])
            for rank, (cand, res, job) in enumerate(rows, start=1):
                writer.writerow([
                    rank,
                    cand.full_name,
                    job.title,
                    cand.email or "Unavailable",
                    cand.phone or "Unavailable",
                    cand.location or "Unavailable",
                    res.overall_score,
                    res.category,
                    res.technical_skills_score,
                    res.experience_score,
                    res.education_score,
                    res.projects_score,
                    res.certifications_score,
                    res.semantic_similarity_score,
                    cand.total_experience_years or 0.0,
                    "; ".join(res.matched_skills or []),
                    "; ".join(res.missing_required_skills or []),
                    cand.status,
                    "Yes" if cand.is_shortlisted else "No",
                    res.explanation or "",
                ])
    else:
        doc = SimpleDocTemplate(
            str(file_path),
            pagesize=letter,
            leftMargin=0.5 * inch,
            rightMargin=0.5 * inch,
            topMargin=0.6 * inch,
            bottomMargin=0.6 * inch,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            textColor=colors.HexColor("#0A66C2"),
            fontSize=18,
            spaceAfter=6,
        )
        sub_style = ParagraphStyle(
            "ReportSub",
            parent=styles["Normal"],
            textColor=colors.HexColor("#4B5563"),
            fontSize=9.5,
            spaceAfter=4,
        )
        notice_style = ParagraphStyle(
            "Notice",
            parent=styles["Normal"],
            textColor=colors.HexColor("#92400E"),
            backColor=colors.HexColor("#FEF3C7"),
            fontSize=8.5,
            leading=11,
            borderPadding=6,
            spaceAfter=10,
        )
        cell_style = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=8, leading=10)

        story: List = [
            Paragraph(report_title, title_style),
            Paragraph(
                f"Generated on: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}  |  "
                f"Total Screened Candidates: {len(rows)}",
                sub_style,
            ),
        ]
        if job_obj:
            story.append(
                Paragraph(
                    f"Company: {job_obj.company_name}  |  Location: {job_obj.location or 'Not specified'}  |  "
                    f"Required Experience: {job_obj.min_experience_years:g} yrs  |  "
                    f"Required Skills: {', '.join(job_obj.required_skills or []) or 'None specified'}",
                    sub_style,
                )
            )
        story.append(Spacer(1, 8))
        story.append(Paragraph(RESPONSIBLE_AI_NOTICE, notice_style))
        story.append(Spacer(1, 8))

        table_data = [["Rank", "Candidate", "Score", "Category", "Exp", "Matched Skills", "Missing Skills", "Status"]]
        for rank, (cand, res, _job) in enumerate(rows, start=1):
            table_data.append([
                str(rank),
                Paragraph(f"<b>{cand.full_name}</b><br/>{cand.email or ''}", cell_style),
                f"{res.overall_score:.1f}%",
                Paragraph(res.category, cell_style),
                f"{cand.total_experience_years or 0:g}y",
                Paragraph(", ".join((res.matched_skills or [])[:6]) or "—", cell_style),
                Paragraph(", ".join((res.missing_required_skills or [])[:5]) or "—", cell_style),
                "Shortlisted" if cand.is_shortlisted else cand.status.replace("_", " ").title(),
            ])

        if len(table_data) == 1:
            table_data.append(["—", "No screened candidates found for this report.", "", "", "", "", "", ""])

        col_widths = [0.42 * inch, 1.45 * inch, 0.58 * inch, 0.95 * inch, 0.45 * inch, 1.35 * inch, 1.3 * inch, 0.9 * inch]
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0A66C2")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                ("TOPPADDING", (0, 0), (-1, 0), 6),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 1), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
            ])
        )
        story.append(table)
        doc.build(story)

    size = os.path.getsize(file_path)
    record = ReportRecord(
        recruiter_id=recruiter_id,
        job_id=job_id,
        title=report_title,
        report_format=report_format,
        file_path=str(file_path),
        file_size=size,
        candidate_count=len(rows),
    )
    db.add(record)
    db.add(
        Notification(
            recruiter_id=recruiter_id,
            title="Report generated",
            message=f"{report_format.upper()} report '{report_title}' is ready for download ({len(rows)} candidates).",
            level="success",
            link="/reports",
        )
    )
    db.commit()
    db.refresh(record)
    return record
