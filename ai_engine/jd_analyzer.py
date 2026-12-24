"""
Job Description Analyzer.

Automatically extracts:
- Required technical skills
- Preferred technical skills
- Soft skills
- Educational requirements
- Experience requirements (years)
- Certifications
- Tools & technologies
- Job responsibilities
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from .resume_parser import DEGREE_RE, extract_skills_with_evidence
from .skills_taxonomy import ALL_TECHNICAL_CATEGORIES

REQUIRED_SECTION_HINTS = (
    "required", "requirements", "must have", "qualifications",
    "minimum qualifications", "essential", "mandatory",
)
PREFERRED_SECTION_HINTS = (
    "preferred", "nice to have", "bonus", "good to have", "plus", "desired", "optional",
)
RESPONSIBILITY_HINTS = (
    "responsibilities", "what you'll do", "what you will do", "key duties",
    "role overview", "day to day", "your role", "about the role",
)
CERT_HINTS = (
    "aws certified", "azure certified", "gcp", "pmp", "scrum master", "csm",
    "cissp", "cka", "ckad", "comptia", "oracle certified", "salesforce certified",
    "google cloud certified", "microsoft certified", "istqb", "six sigma", "itil",
)

EXP_RANGE_RE = re.compile(
    r"\b(\d{1,2})\s*(?:\+|-\s*(\d{1,2})|to\s*(\d{1,2}))?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)\b",
    re.IGNORECASE,
)


def _split_jd_blocks(text: str) -> Dict[str, List[str]]:
    blocks: Dict[str, List[str]] = {
        "general": [],
        "required": [],
        "preferred": [],
        "responsibilities": [],
    }
    current = "general"
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        low = re.sub(r"[:|\-–—_#*]+", " ", line).strip().lower()
        if len(low) <= 60:
            if any(h in low for h in PREFERRED_SECTION_HINTS):
                current = "preferred"
                continue
            if any(h in low for h in REQUIRED_SECTION_HINTS):
                current = "required"
                continue
            if any(h in low for h in RESPONSIBILITY_HINTS):
                current = "responsibilities"
                continue
        blocks[current].append(line)
    return blocks


def analyze_job_description(
    description: str,
    explicit_required_skills: Optional[List[str]] = None,
    explicit_preferred_skills: Optional[List[str]] = None,
    explicit_responsibilities: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Analyze a job description text and return structured requirements for recruiter review.
    """
    combined = "\n".join(filter(None, [description, explicit_responsibilities or ""]))
    blocks = _split_jd_blocks(combined)

    req_text = "\n".join(blocks["required"] + blocks["general"] + blocks["responsibilities"])
    pref_text = "\n".join(blocks["preferred"])

    req_extracted = extract_skills_with_evidence(req_text)
    pref_extracted = extract_skills_with_evidence(pref_text)

    required_technical: List[str] = list(dict.fromkeys(explicit_required_skills or []))
    preferred_technical: List[str] = list(dict.fromkeys(explicit_preferred_skills or []))
    soft_skills: List[str] = []
    tools: List[str] = []

    req_set_lower = {s.lower() for s in required_technical}
    pref_set_lower = {s.lower() for s in preferred_technical}

    for sk in req_extracted:
        name = sk["name"]
        cat = sk["category"]
        if cat == "soft_skill":
            if name not in soft_skills:
                soft_skills.append(name)
        elif cat in ALL_TECHNICAL_CATEGORIES:
            if cat == "dev_tool" and name not in tools:
                tools.append(name)
            if name.lower() not in req_set_lower and name.lower() not in pref_set_lower:
                required_technical.append(name)
                req_set_lower.add(name.lower())

    for sk in pref_extracted:
        name = sk["name"]
        cat = sk["category"]
        if cat == "soft_skill":
            if name not in soft_skills:
                soft_skills.append(name)
        elif cat in ALL_TECHNICAL_CATEGORIES:
            if cat == "dev_tool" and name not in tools:
                tools.append(name)
            if name.lower() not in req_set_lower and name.lower() not in pref_set_lower:
                preferred_technical.append(name)
                pref_set_lower.add(name.lower())

    # Educational requirements
    degrees = list(dict.fromkeys(m.group(0).strip() for m in DEGREE_RE.finditer(combined)))

    # Experience requirement
    min_exp_years: Optional[float] = None
    for m in EXP_RANGE_RE.finditer(combined):
        val = float(m.group(1))
        if min_exp_years is None or val < min_exp_years:
            min_exp_years = val

    # Certifications
    low_combined = combined.lower()
    certifications = [c.title() for c in CERT_HINTS if c in low_combined]

    # Responsibilities
    responsibilities = [
        line.lstrip("•*-–— ").strip()
        for line in blocks["responsibilities"]
        if len(line.lstrip("•*-–— ").strip()) > 10
    ][:15]
    if not responsibilities and explicit_responsibilities:
        responsibilities = [
            l.lstrip("•*-–— ").strip()
            for l in explicit_responsibilities.splitlines()
            if len(l.lstrip("•*-–— ").strip()) > 10
        ][:15]

    return {
        "required_technical_skills": required_technical,
        "preferred_technical_skills": preferred_technical,
        "soft_skills": soft_skills,
        "educational_requirements": degrees,
        "min_experience_years": min_exp_years,
        "certifications": certifications,
        "tools_and_technologies": tools,
        "responsibilities": responsibilities,
    }
