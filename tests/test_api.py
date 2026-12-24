"""End-to-end FastAPI integration tests covering all major workflows."""

import io
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import docx
import fitz  # PyMuPDF
from fastapi.testclient import TestClient

from backend.app.database.session import Base, engine, init_db
from backend.main import app


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), text)
    data = doc.tobytes()
    doc.close()
    return data


def _make_docx_bytes(text: str) -> bytes:
    d = docx.Document()
    for line in text.splitlines():
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def test_full_end_to_end_workflow():
    init_db()
    with TestClient(app) as client:
        # 1. Health check
        assert client.get("/api/health").status_code == 200

        # 2. Register recruiter (unique email)
        email = "qa_recruiter_e2e@example.com"
        reg = client.post(
            "/api/auth/register",
            json={
                "email": email,
                "password": "StrongPassword123!",
                "full_name": "QA Recruiter",
                "company_name": "TestCorp AI",
            },
        )
        if reg.status_code == 409:
            reg = client.post("/api/auth/login", json={"email": email, "password": "StrongPassword123!"})
        assert reg.status_code in (200, 201)
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Protected route check
        assert client.get("/api/auth/me").status_code == 401
        assert client.get("/api/auth/me", headers=headers).status_code == 200

        # 4. JD Analyze & Create Job
        jd_text = (
            "Seeking a Python Backend Engineer with 3+ years of experience. "
            "Required Skills: Python, FastAPI, PostgreSQL, SQL, REST API. "
            "Preferred Skills: Docker, AWS. "
            "Qualifications: Bachelor's degree in Computer Science."
        )
        an = client.post("/api/jobs/analyze", json={"description": jd_text}, headers=headers)
        assert an.status_code == 200
        assert "Python" in an.json()["required_technical_skills"]

        job_resp = client.post(
            "/api/jobs",
            json={
                "title": "Python Backend Engineer",
                "company_name": "TestCorp AI",
                "location": "Remote",
                "description": jd_text,
            },
            headers=headers,
        )
        assert job_resp.status_code == 201
        job_id = job_resp.json()["id"]

        # 5. Upload PDF & DOCX resumes simultaneously (sync=true for deterministic test)
        pdf_bytes = _make_pdf_bytes(
            "Ananya Rao\nSenior Python Engineer\nananya.rao@example.com\n"
            "Summary\n4 years of experience with Python, FastAPI, PostgreSQL, SQL, REST API, Docker, and AWS.\n"
            "Experience\nBackend Engineer | TechFlow | Jan 2021 - Present\nBuilt FastAPI microservices.\n"
            "Education\nB.Tech in Computer Science\nNIT Trichy, 2020\n"
        )
        docx_bytes = _make_docx_bytes(
            "Rohan Verma\nJunior Developer\nrohan.verma@example.com\n"
            "Summary\n1 year of experience in HTML, CSS, and JavaScript.\n"
            "Education\nB.Sc in IT\nDelhi University, 2023\n"
        )

        upload = client.post(
            "/api/resumes/upload",
            data={"job_id": str(job_id), "sync": "true"},
            files=[
                ("files", ("ananya_rao.pdf", pdf_bytes, "application/pdf")),
                ("files", ("rohan_verma.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
            ],
            headers=headers,
        )
        assert upload.status_code == 200
        assert upload.json()["queued_count"] == 2

        # Duplicate detection check
        dup = client.post(
            "/api/resumes/upload",
            data={"job_id": str(job_id), "sync": "true"},
            files=[("files", ("ananya_rao.pdf", pdf_bytes, "application/pdf"))],
            headers=headers,
        )
        assert dup.status_code == 200
        assert len(dup.json()["skipped_duplicates"]) == 1

        # 6. Ranking check
        rank_resp = client.get(f"/api/candidates?job_id={job_id}&sort_by=score&sort_order=desc", headers=headers)
        assert rank_resp.status_code == 200
        items = rank_resp.json()["items"]
        assert len(items) == 2
        assert items[0]["overall_score"] > items[1]["overall_score"]
        assert "Ananya" in items[0]["full_name"]

        c1_id, c2_id = items[0]["id"], items[1]["id"]

        # 7. Candidate profile & notes
        prof = client.get(f"/api/candidates/{c1_id}", headers=headers)
        assert prof.status_code == 200
        assert prof.json()["screening"]["overall_score"] > 0

        note = client.post(f"/api/candidates/{c1_id}/notes", json={"content": "Strong FastAPI background"}, headers=headers)
        assert note.status_code == 200

        # 8. Shortlist toggle
        sl = client.post(f"/api/candidates/{c1_id}/shortlist", headers=headers)
        assert sl.status_code == 200
        assert sl.json()["is_shortlisted"] is True

        # 9. Candidate comparison
        cmp = client.post("/api/candidates/compare", json={"candidate_ids": [c1_id, c2_id]}, headers=headers)
        assert cmp.status_code == 200
        assert len(cmp.json()["candidates"]) == 2

        # 10. Dashboard & Analytics
        dash = client.get("/api/analytics/dashboard", headers=headers)
        assert dash.status_code == 200
        assert dash.json()["stats"]["candidates_screened"] >= 2

        ov = client.get(f"/api/analytics/overview?job_id={job_id}", headers=headers)
        assert ov.status_code == 200

        # 11. PDF & CSV report generation and download
        for fmt in ("pdf", "csv"):
            rep = client.post(
                "/api/reports/generate",
                json={"job_id": job_id, "report_format": fmt},
                headers=headers,
            )
            assert rep.status_code == 200
            rep_id = rep.json()["id"]
            dl = client.get(f"/api/reports/{rep_id}/download", headers=headers)
            assert dl.status_code == 200
            assert len(dl.content) > 100

        # 12. Cleanup test job
        client.delete(f"/api/jobs/{job_id}", headers=headers)
