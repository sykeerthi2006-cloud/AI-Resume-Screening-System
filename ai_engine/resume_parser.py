"""
Real resume parsing and structured information extraction engine.

Uses PyMuPDF (fitz) with pdfplumber fallback for PDFs, python-docx for DOCX,
and UTF-8/latin-1 decoding for TXT files. Extracts contact info, headline,
summary, education, work experience, total relevant experience years, projects,
internships, certifications, achievements, publications, and taxonomy-backed
skills with exact source evidence snippets.

Never invents candidate information — missing fields are explicitly None / [].
"""

from __future__ import annotations

import hashlib
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .skills_taxonomy import (
    SKILLS_TAXONOMY,
    SkillEntry,
    normalize_skill,
)

# Section heading patterns
SECTION_HEADERS: Dict[str, Tuple[str, ...]] = {
    "summary": (
        "summary",
        "professional summary",
        "profile",
        "objective",
        "career objective",
        "about me",
        "about",
        "executive summary",
    ),
    "skills": (
        "skills",
        "technical skills",
        "core competencies",
        "key skills",
        "technologies",
        "tech stack",
        "skills & technologies",
        "tools & technologies",
        "programming languages",
    ),
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "employment",
        "career history",
        "relevant experience",
    ),
    "internships": (
        "internships",
        "internship",
        "internship experience",
        "industrial training",
    ),
    "education": (
        "education",
        "academic background",
        "academic qualifications",
        "qualifications",
        "academics",
    ),
    "projects": (
        "projects",
        "key projects",
        "academic projects",
        "personal projects",
        "selected projects",
    ),
    "certifications": (
        "certifications",
        "certificates",
        "licenses & certifications",
        "licenses",
        "credentials",
    ),
    "achievements": (
        "achievements",
        "awards",
        "honors",
        "honors & awards",
        "accomplishments",
    ),
    "publications": (
        "publications",
        "research",
        "papers",
        "research papers",
    ),
}

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4}\b")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+/?", re.IGNORECASE)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_-]+/?", re.IGNORECASE)
URL_RE = re.compile(r"https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s,;)]*)?", re.IGNORECASE)

DEGREE_RE = re.compile(
    r"\b(Ph\.?D\.?|Doctorate|Master(?:'s)?|M\.?Tech|M\.?E\.?|M\.?S\.?|M\.?Sc\.?|MBA|MCA|"
    r"Bachelor(?:'s)?|B\.?Tech|B\.?E\.?|B\.?S\.?|B\.?Sc\.?|BCA|B\.?Com|BBA|Associate(?:'s)?|Diploma)\b",
    re.IGNORECASE,
)

DATE_RANGE_RE = re.compile(
    r"(?P<start>(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+)?(?:19|20)\d{2})\s*"
    r"(?:-|–|—|to)\s*"
    r"(?P<end>(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+)?(?:19|20)\d{2}|Present|Current|Now)",
    re.IGNORECASE,
)

YEARS_EXP_RE = re.compile(
    r"\b(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:relevant\s+|professional\s+|industry\s+)?experience\b",
    re.IGNORECASE,
)

TITLE_KEYWORDS = (
    "engineer", "developer", "scientist", "analyst", "manager", "architect",
    "designer", "consultant", "specialist", "lead", "director", "administrator",
    "intern", "researcher", "qa", "tester", "devops", "sre", "programmer",
    "officer", "executive", "associate", "coordinator", "vp", "head",
)


def compute_file_hash(file_path: str) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_raw_text(file_path: str) -> Tuple[str, str]:
    """
    Extract plain text from PDF, DOCX, or TXT.
    Returns (raw_text, extraction_method).
    Raises ValueError if unsupported or unreadable.
    """
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        text_parts: List[str] = []
        # Primary: PyMuPDF (fitz)
        try:
            import fitz  # PyMuPDF

            with fitz.open(file_path) as doc:
                if doc.is_encrypted:
                    raise ValueError("PDF file is password-protected or encrypted.")
                for page in doc:
                    page_text = page.get_text("text")
                    if page_text:
                        text_parts.append(page_text)
            combined = "\n".join(text_parts).strip()
            if len(combined) >= 40:
                return combined, "pymupdf"
        except ValueError:
            raise
        except Exception:
            pass

        # Fallback: pdfplumber
        try:
            import pdfplumber

            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    pt = page.extract_text()
                    if pt:
                        text_parts.append(pt)
            combined = "\n".join(text_parts).strip()
            if combined:
                return combined, "pdfplumber"
        except Exception as exc:
            raise ValueError(f"Failed to read PDF file: {exc}") from exc

        raise ValueError("No readable text could be extracted from the PDF (it may be scanned or corrupted).")

    if ext == ".docx":
        try:
            from docx import Document

            doc = Document(file_path)
            lines: List[str] = []
            for p in doc.paragraphs:
                if p.text and p.text.strip():
                    lines.append(p.text.strip())
            for table in doc.tables:
                for row in table.rows:
                    cells = [c.text.strip() for c in row.cells if c.text.strip()]
                    if cells:
                        lines.append(" | ".join(cells))
            combined = "\n".join(lines).strip()
            if not combined:
                raise ValueError("DOCX file contains no readable text.")
            return combined, "python-docx"
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Failed to read DOCX file: {exc}") from exc

    if ext == ".txt":
        for enc in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                with open(file_path, "r", encoding=enc) as f:
                    content = f.read().strip()
                if not content:
                    raise ValueError("TXT file is empty.")
                return content, f"text-{enc}"
            except UnicodeDecodeError:
                continue
        raise ValueError("Unable to decode TXT file.")

    raise ValueError(f"Unsupported file format: {ext}. Accepted formats are PDF, DOCX, and TXT.")


def _clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip()


def _detect_section(line: str) -> Optional[str]:
    stripped = re.sub(r"[:|\-–—_•*#]+", " ", line).strip().lower()
    stripped = re.sub(r"\s+", " ", stripped)
    if not stripped or len(stripped) > 45:
        return None
    for sec, patterns in SECTION_HEADERS.items():
        if stripped in patterns:
            return sec
    return None


def split_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"
    for raw_line in text.splitlines():
        line = _clean_line(raw_line)
        if not line:
            continue
        sec = _detect_section(line)
        if sec:
            current = sec
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def _build_skill_regex(term: str) -> re.Pattern:
    escaped = re.escape(term)
    # Handle tokens with symbols like C++, C#, .NET, Node.js
    prefix = r"(?<![A-Za-z0-9_])"
    suffix = r"(?![A-Za-z0-9_])"
    if term.lower() in {"r", "c"}:
        # Strict boundary to avoid matching initials or middle letters
        return re.compile(r"(?:^|[\s,;|/(\[])(" + escaped + r")(?:$|[\s,;|/)\].])")
    return re.compile(prefix + escaped + suffix, re.IGNORECASE)


# Precompile skill regex patterns once at import time
_COMPILED_SKILL_PATTERNS: List[Tuple[SkillEntry, List[Tuple[str, re.Pattern]]]] = []
for _entry in SKILLS_TAXONOMY:
    _terms = [_entry.canonical] + list(_entry.aliases)
    _patterns = [(t, _build_skill_regex(t)) for t in _terms]
    _COMPILED_SKILL_PATTERNS.append((_entry, _patterns))


def extract_skills_with_evidence(text: str) -> List[Dict[str, Any]]:
    """
    Extract canonical skills using the structured taxonomy with exact source evidence snippets.
    """
    results: List[Dict[str, Any]] = []
    seen = set()
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    for entry, patterns in _COMPILED_SKILL_PATTERNS:
        if entry.canonical in seen:
            continue
        matched_term: Optional[str] = None
        evidence_line: Optional[str] = None

        for term, rx in patterns:
            if rx.search(text):
                # Prefer a line from the text for clean evidence snippet
                for line in lines:
                    if rx.search(line):
                        evidence_line = line[:240]
                        break
                matched_term = term
                break

        if matched_term:
            seen.add(entry.canonical)
            results.append({
                "name": entry.canonical,
                "category": entry.category,
                "matched_term": matched_term,
                "evidence": evidence_line or matched_term,
            })
    return results


def _parse_date_part(part: str, is_end: bool = False) -> Tuple[int, int]:
    low = part.strip().lower()
    if low in {"present", "current", "now"}:
        now = datetime.now()
        return now.year, now.month
    year_match = re.search(r"(19|20)\d{2}", low)
    if not year_match:
        return 0, 0
    year = int(year_match.group(0))
    month = 12 if is_end else 1
    for m_name, m_num in MONTH_MAP.items():
        if re.search(r"\b" + m_name + r"\b", low):
            month = m_num
            break
    return year, month


def _merge_intervals_years(intervals: List[Tuple[int, int]]) -> float:
    """Merge overlapping [start_month_index, end_month_index] intervals and return total years."""
    if not intervals:
        return 0.0
    sorted_iv = sorted(intervals)
    merged = [list(sorted_iv[0])]
    for start, end in sorted_iv[1:]:
        if start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    total_months = sum(max(1, end - start + 1) for start, end in merged)
    return round(total_months / 12.0, 1)


def _extract_experience_entries(exp_text: str) -> Tuple[List[Dict[str, Any]], float]:
    if not exp_text:
        return [], 0.0
    lines = [l.strip() for l in exp_text.splitlines() if l.strip()]
    entries: List[Dict[str, Any]] = []
    intervals: List[Tuple[int, int]] = []

    current: Optional[Dict[str, Any]] = None
    for line in lines:
        date_match = DATE_RANGE_RE.search(line)
        if date_match:
            if current:
                entries.append(current)
            start_str = date_match.group("start")
            end_str = date_match.group("end")
            sy, sm = _parse_date_part(start_str, is_end=False)
            ey, em = _parse_date_part(end_str, is_end=True)
            if sy and ey and (ey * 12 + em) >= (sy * 12 + sm):
                intervals.append((sy * 12 + sm, ey * 12 + em))

            header_part = line.replace(date_match.group(0), "").strip(" |-–—•,")
            parts = [p.strip() for p in re.split(r"\s+[\|@–—-]\s+|\s+at\s+", header_part) if p.strip()]
            title = parts[0] if parts else None
            company = parts[1] if len(parts) > 1 else None
            current = {
                "title": title,
                "company": company,
                "start_date": start_str,
                "end_date": end_str,
                "duration_months": max(1, (ey * 12 + em) - (sy * 12 + sm) + 1) if sy and ey else None,
                "description": "",
                "evidence": line[:240],
            }
        elif current:
            clean_bullet = line.lstrip("•*-–— ")
            if not current.get("company") and len(line) < 70 and not line.startswith(("•", "-", "*")):
                if any(k in line.lower() for k in TITLE_KEYWORDS) and not current.get("title"):
                    current["title"] = clean_bullet
                elif not current.get("company"):
                    current["company"] = clean_bullet
            else:
                current["description"] = (current["description"] + "\n" + clean_bullet).strip()
        else:
            # First line before any date range: could be title/company
            if any(k in line.lower() for k in TITLE_KEYWORDS):
                current = {
                    "title": line[:120],
                    "company": None,
                    "start_date": None,
                    "end_date": None,
                    "duration_months": None,
                    "description": "",
                    "evidence": line[:240],
                }
    if current:
        entries.append(current)

    return entries, _merge_intervals_years(intervals)


def _extract_education_entries(edu_text: str) -> List[Dict[str, Any]]:
    if not edu_text:
        return []
    lines = [l.strip() for l in edu_text.splitlines() if l.strip()]
    entries: List[Dict[str, Any]] = []
    used_indices = set()

    for idx, line in enumerate(lines):
        if idx in used_indices:
            continue
        deg_match = DEGREE_RE.search(line)
        if deg_match:
            degree = deg_match.group(0)
            spec = None
            spec_match = re.search(
                r"\bin\s+([A-Za-z][A-Za-z\s&/,-]{2,50}?)(?:\s*[-–|,(\d]|$)",
                line,
                re.IGNORECASE,
            )
            if spec_match:
                spec = spec_match.group(1).strip(" ,.-|")

            year_match = re.findall(r"\b((?:19|20)\d{2})\b", line)
            grad_year = year_match[-1] if year_match else None

            institution = None
            # Check if institution is on the same line or the next line
            uni_same = re.search(
                r"([A-Za-z0-9.,&\s]+(?:University|Institute|College|School|Academy|Polytechnic)[A-Za-z0-9.,&\s]*)",
                line,
                re.IGNORECASE,
            )
            if uni_same:
                institution = uni_same.group(1).strip(" ,.-|")
            elif idx + 1 < len(lines):
                nxt = lines[idx + 1]
                if not DEGREE_RE.search(nxt) and len(nxt) < 120:
                    institution = nxt.strip(" ,.-|")
                    if not grad_year:
                        ny = re.findall(r"\b((?:19|20)\d{2})\b", nxt)
                        if ny:
                            grad_year = ny[-1]
                    used_indices.add(idx + 1)

            entries.append({
                "degree": degree,
                "specialization": spec,
                "institution": institution,
                "graduation_year": grad_year,
                "evidence": line[:240],
            })
    return entries


def _extract_bullet_items(sec_text: str, max_items: int = 12) -> List[Dict[str, str]]:
    if not sec_text:
        return []
    items: List[Dict[str, str]] = []
    current_title: Optional[str] = None
    current_desc: List[str] = []

    for raw in sec_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        is_bullet = line.startswith(("•", "-", "*", "–", "—", "▪"))
        clean = line.lstrip("•*-–—▪ ").strip()
        if not is_bullet and len(clean) <= 90:
            if current_title:
                items.append({
                    "title": current_title,
                    "description": " ".join(current_desc).strip(),
                })
            current_title = clean
            current_desc = []
        else:
            if current_title:
                current_desc.append(clean)
            else:
                items.append({"title": clean[:120], "description": ""})
        if len(items) >= max_items:
            break

    if current_title and len(items) < max_items:
        items.append({
            "title": current_title,
            "description": " ".join(current_desc).strip(),
        })
    return items


def _guess_name(header_text: str, email: Optional[str]) -> Optional[str]:
    lines = [l.strip() for l in header_text.splitlines() if l.strip()]
    for line in lines[:5]:
        # Skip contact lines, URLs, headings, and lines with digits
        if EMAIL_RE.search(line) or URL_RE.search(line) or "linkedin.com" in line.lower() or "github.com" in line.lower():
            continue
        if re.search(r"\d", line) or len(line) > 60:
            continue
        words = line.split()
        if 1 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'-]+$", w) for w in words):
            # Avoid generic titles being mistaken as names
            if not any(w.lower() in {"resume", "curriculum", "vitae", "cv", "profile", "summary"} for w in words):
                return line.title() if line.isupper() else line
    if email:
        local = email.split("@")[0]
        parts = re.split(r"[._-]+", local)
        clean_parts = [p.capitalize() for p in parts if p.isalpha() and len(p) > 1]
        if 1 <= len(clean_parts) <= 3:
            return " ".join(clean_parts)
    return None


def _guess_location(header_text: str) -> Optional[str]:
    loc_re = re.compile(
        r"\b([A-Z][a-zA-Z\s]{2,25},\s*(?:[A-Z]{2}|[A-Z][a-zA-Z\s]{2,25})(?:\s*,\s*(?:USA|India|UK|Canada|Germany|Australia|Singapore))?)\b"
    )
    for line in header_text.splitlines()[:8]:
        if EMAIL_RE.search(line):
            continue
        m = loc_re.search(line)
        if m:
            candidate = m.group(1).strip()
            if not any(k in candidate.lower() for k in ("university", "college", "institute", "bachelor", "master")):
                return candidate
    return None


def parse_resume_file(file_path: str) -> Dict[str, Any]:
    """
    Parse a resume file (PDF, DOCX, TXT) and return a structured candidate dictionary.
    No personal/protected attributes are inferred or used for scoring.
    """
    raw_text, extraction_method = extract_raw_text(file_path)
    sections = split_sections(raw_text)
    header = sections.get("header", raw_text[:600])

    # Contact info
    email_m = EMAIL_RE.search(raw_text)
    email = email_m.group(0).lower() if email_m else None

    phone_m = PHONE_RE.search(header) or PHONE_RE.search(raw_text)
    phone = phone_m.group(0).strip() if phone_m else None
    if phone and len(re.sub(r"\D", "", phone)) < 7:
        phone = None

    linkedin_m = LINKEDIN_RE.search(raw_text)
    linkedin_url = linkedin_m.group(0) if linkedin_m else None
    if linkedin_url and not linkedin_url.startswith("http"):
        linkedin_url = "https://" + linkedin_url

    github_m = GITHUB_RE.search(raw_text)
    github_url = github_m.group(0) if github_m else None
    if github_url and not github_url.startswith("http"):
        github_url = "https://" + github_url

    portfolio_url = None
    for url in URL_RE.findall(raw_text):
        low = url.lower()
        if "linkedin.com" not in low and "github.com" not in low:
            portfolio_url = url
            break

    full_name = _guess_name(header, email)
    location = _guess_location(header)

    # Headline
    headline = None
    for line in header.splitlines()[1:5]:
        low = line.lower()
        if EMAIL_RE.search(line) or URL_RE.search(line) or "linkedin.com" in low or "github.com" in low:
            continue
        if len(line) <= 100 and any(k in low for k in TITLE_KEYWORDS):
            headline = line.strip(" |-–—")
            break

    summary = sections.get("summary") or None
    skills = extract_skills_with_evidence(raw_text)
    experience_entries, calculated_years = _extract_experience_entries(sections.get("experience", ""))
    internship_entries = _extract_bullet_items(sections.get("internships", ""), max_items=8)
    education_entries = _extract_education_entries(sections.get("education", "") or raw_text)
    project_entries = _extract_bullet_items(sections.get("projects", ""), max_items=10)
    cert_entries = _extract_bullet_items(sections.get("certifications", ""), max_items=12)
    achievement_entries = _extract_bullet_items(sections.get("achievements", ""), max_items=10)
    publication_entries = _extract_bullet_items(sections.get("publications", ""), max_items=8)

    # Determine total experience years: prefer explicit mention if larger or if date parsing yielded 0
    explicit_years = 0.0
    for m in YEARS_EXP_RE.finditer(raw_text):
        try:
            explicit_years = max(explicit_years, float(m.group(1)))
        except ValueError:
            pass
    total_exp_years = max(calculated_years, explicit_years) if (calculated_years or explicit_years) else 0.0

    current_designation = experience_entries[0]["title"] if experience_entries and experience_entries[0].get("title") else headline

    return {
        "raw_text": raw_text,
        "extraction_method": extraction_method,
        "file_hash": compute_file_hash(file_path),
        "full_name": full_name or "Unnamed Candidate",
        "name_unavailable": full_name is None,
        "email": email,
        "phone": phone,
        "location": location,
        "linkedin_url": linkedin_url,
        "github_url": github_url,
        "portfolio_url": portfolio_url,
        "headline": headline,
        "current_designation": current_designation,
        "summary": summary,
        "total_experience_years": total_exp_years,
        "skills": skills,
        "experience": experience_entries,
        "internships": internship_entries,
        "education": education_entries,
        "projects": project_entries,
        "certifications": cert_entries,
        "achievements": achievement_entries,
        "publications": publication_entries,
    }
