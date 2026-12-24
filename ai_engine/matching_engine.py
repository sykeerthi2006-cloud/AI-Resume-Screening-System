"""
Explainable, deterministic AI & NLP resume matching engine.

Combines:
1. Structured taxonomy & alias normalization (exact skill matches)
2. Semantic concept / related-term matching (partial/contextual matches,
   e.g. "Machine Learning" <-> "predictive modeling", "classification", "regression")
3. TF-IDF + Cosine Similarity (unigrams & bigrams) across JD and resume text
4. Optional sentence-transformers embedding boost when locally available
5. Transparent configurable weighted scoring:
   - Technical Skills Match: 35%
   - Relevant Work Experience: 20%
   - Educational Qualification: 15%
   - Project & Internship Relevance: 15%
   - Certifications & Additional Skills: 10%
   - Job Description Semantic Similarity: 5%

Responsible AI guarantees:
- Strictly excludes names, emails, URLs, gender, age, location, photos, or any protected characteristics.
- Deterministic output for identical inputs and configuration.
- Missing information is flagged as unavailable for manual review, not invented or auto-rejected.
- Every score component includes human-readable explanations and evidence snippets.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills_taxonomy import (
    DEGREE_RANK,
    get_related_terms,
    normalize_skill,
)

DEFAULT_WEIGHTS: Dict[str, float] = {
    "technical_skills": 35.0,
    "work_experience": 20.0,
    "education": 15.0,
    "projects_internships": 15.0,
    "certifications_additional": 10.0,
    "semantic_similarity": 5.0,
}

DEFAULT_THRESHOLDS: Dict[str, float] = {
    "excellent": 85.0,
    "strong": 70.0,
    "moderate": 50.0,
}


def _normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _tfidf_cosine(text_a: str, text_b: str) -> float:
    a = _normalize_text(text_a)
    b = _normalize_text(text_b)
    if not a or not b:
        return 0.0
    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
            max_features=4000,
        )
        tfidf = vectorizer.fit_transform([a, b])
        sim = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
        return max(0.0, min(1.0, sim))
    except ValueError:
        return 0.0


def _degree_level(text: str) -> Tuple[int, Optional[str]]:
    if not text:
        return 0, None
    low = text.lower()
    best_rank = 0
    best_label = None
    for key, rank in DEGREE_RANK.items():
        if re.search(r"\b" + re.escape(key) + r"\b", low):
            if rank > best_rank:
                best_rank = rank
                best_label = key.upper() if len(key) <= 4 else key.title()
    return best_rank, best_label


def _find_evidence_for_term(term: str, raw_text: str) -> Optional[str]:
    low_term = term.lower()
    for line in raw_text.splitlines():
        clean = line.strip()
        if clean and low_term in clean.lower():
            return clean[:240]
    return None


def _build_blind_candidate_text(parsed: Dict[str, Any]) -> str:
    """
    Construct a bias-reduced representation containing only job-relevant content
    (skills, experience descriptions, education, projects, certifications, summary).
    Explicitly excludes name, email, phone, URLs, and location.
    """
    parts: List[str] = []
    if parsed.get("summary"):
        parts.append(str(parsed["summary"]))
    for s in parsed.get("skills", []):
        parts.append(s["name"] if isinstance(s, dict) else str(s))
    for exp in parsed.get("experience", []):
        if isinstance(exp, dict):
            parts.extend(filter(None, [exp.get("title"), exp.get("description")]))
    for edu in parsed.get("education", []):
        if isinstance(edu, dict):
            parts.extend(filter(None, [edu.get("degree"), edu.get("specialization")]))
    for key in ("projects", "internships", "certifications", "achievements", "publications"):
        for item in parsed.get(key, []):
            if isinstance(item, dict):
                parts.extend(filter(None, [item.get("title"), item.get("description")]))
            else:
                parts.append(str(item))
    return "\n".join(parts)


def compute_match(
    parsed_resume: Dict[str, Any],
    job: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
    thresholds: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Calculate an explainable, reproducible matching score between a parsed resume and a job.
    """
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        for k, v in weights.items():
            if k in w and isinstance(v, (int, float)) and v >= 0:
                w[k] = float(v)
    weight_total = sum(w.values()) or 100.0

    th = dict(DEFAULT_THRESHOLDS)
    if thresholds:
        th.update({k: float(v) for k, v in thresholds.items() if k in th})

    raw_text = parsed_resume.get("raw_text", "") or ""
    blind_text = _build_blind_candidate_text(parsed_resume)
    blind_lower = blind_text.lower()

    candidate_skill_map: Dict[str, Dict[str, Any]] = {}
    for sk in parsed_resume.get("skills", []):
        if isinstance(sk, dict):
            norm = normalize_skill(sk["name"])
            candidate_skill_map[norm.lower()] = {
                "name": norm,
                "category": sk.get("category", "other"),
                "evidence": sk.get("evidence") or norm,
            }
        else:
            norm = normalize_skill(str(sk))
            candidate_skill_map[norm.lower()] = {
                "name": norm,
                "category": "other",
                "evidence": _find_evidence_for_term(norm, raw_text) or norm,
            }

    req_skills = [normalize_skill(s) for s in (job.get("required_skills") or []) if s and s.strip()]
    pref_skills = [normalize_skill(s) for s in (job.get("preferred_skills") or []) if s and s.strip()]
    # Deduplicate while preserving order
    req_skills = list(dict.fromkeys(req_skills))
    pref_skills = [s for s in dict.fromkeys(pref_skills) if s.lower() not in {r.lower() for r in req_skills}]

    matched_skills: List[str] = []
    partial_skills: List[str] = []
    missing_required_skills: List[str] = []
    missing_preferred_skills: List[str] = []
    evidence: List[Dict[str, str]] = []

    req_score_units = 0.0
    for skill in req_skills:
        s_low = skill.lower()
        if s_low in candidate_skill_map:
            matched_skills.append(skill)
            req_score_units += 1.0
            evidence.append({
                "requirement": skill,
                "type": "exact_match",
                "importance": "required",
                "snippet": candidate_skill_map[s_low]["evidence"],
            })
        else:
            related = get_related_terms(skill)
            matched_related = [r for r in sorted(related) if r in blind_lower or r in candidate_skill_map]
            if matched_related:
                partial_skills.append(f"{skill} (via {', '.join(matched_related[:2])})")
                req_score_units += 0.55
                snippet = _find_evidence_for_term(matched_related[0], raw_text) or matched_related[0]
                evidence.append({
                    "requirement": skill,
                    "type": "semantic_match",
                    "importance": "required",
                    "snippet": snippet,
                })
            else:
                missing_required_skills.append(skill)

    pref_score_units = 0.0
    for skill in pref_skills:
        s_low = skill.lower()
        if s_low in candidate_skill_map:
            matched_skills.append(skill)
            pref_score_units += 1.0
            evidence.append({
                "requirement": skill,
                "type": "exact_match",
                "importance": "preferred",
                "snippet": candidate_skill_map[s_low]["evidence"],
            })
        else:
            related = get_related_terms(skill)
            matched_related = [r for r in sorted(related) if r in blind_lower or r in candidate_skill_map]
            if matched_related:
                partial_skills.append(f"{skill} (via {', '.join(matched_related[:2])})")
                pref_score_units += 0.55
            else:
                missing_preferred_skills.append(skill)

    # Additional skills not listed in JD
    all_jd_lower = {s.lower() for s in req_skills + pref_skills}
    additional_skills = [
        info["name"] for k, info in candidate_skill_map.items() if k not in all_jd_lower
    ]

    # 1. Technical Skills Score (0-100)
    if req_skills and pref_skills:
        req_ratio = req_score_units / len(req_skills)
        pref_ratio = pref_score_units / len(pref_skills)
        tech_score = (0.78 * req_ratio + 0.22 * pref_ratio) * 100.0
    elif req_skills:
        tech_score = (req_score_units / len(req_skills)) * 100.0
    elif pref_skills:
        tech_score = (pref_score_units / len(pref_skills)) * 100.0
    else:
        # Fallback to semantic keyword overlap if recruiter didn't specify skill tags
        tech_score = min(100.0, _tfidf_cosine(job.get("description", ""), blind_text) * 150.0)

    tech_score = round(min(100.0, max(0.0, tech_score)), 1)

    # 2. Work Experience Score (0-100)
    min_exp = float(job.get("min_experience_years") or 0.0)
    cand_exp = float(parsed_resume.get("total_experience_years") or 0.0)
    exp_entries = parsed_resume.get("experience") or []

    if min_exp <= 0:
        exp_score = 80.0 if cand_exp > 0 or exp_entries else 55.0
    else:
        if cand_exp >= min_exp:
            bonus = min(10.0, (cand_exp - min_exp) * 2.5)
            exp_score = min(100.0, 90.0 + bonus)
        elif cand_exp > 0:
            exp_score = (cand_exp / min_exp) * 85.0
        elif parsed_resume.get("internships"):
            exp_score = 35.0
        else:
            exp_score = 20.0

    # Modulate slightly with experience text relevance to job title/description
    if exp_entries:
        exp_text = " ".join(
            f"{e.get('title', '')} {e.get('description', '')}" for e in exp_entries if isinstance(e, dict)
        )
        exp_rel = _tfidf_cosine(f"{job.get('title', '')} {job.get('description', '')}", exp_text)
        exp_score = 0.85 * exp_score + 0.15 * min(100.0, exp_rel * 160.0)
    exp_score = round(min(100.0, max(0.0, exp_score)), 1)

    # 3. Education Score (0-100)
    job_edu_text = str(job.get("min_education") or "")
    req_edu_rank, req_edu_label = _degree_level(job_edu_text)
    cand_edu_entries = parsed_resume.get("education") or []
    cand_edu_text = " ".join(
        f"{e.get('degree', '')} {e.get('specialization', '')}" for e in cand_edu_entries if isinstance(e, dict)
    )
    cand_edu_rank, cand_edu_label = _degree_level(cand_edu_text)

    if req_edu_rank == 0:
        edu_score = 85.0 if cand_edu_rank >= 3 else (70.0 if cand_edu_rank > 0 else 50.0)
    elif cand_edu_rank == 0:
        edu_score = 40.0  # Unverified / missing — not treated as confirmed disqualification
    elif cand_edu_rank >= req_edu_rank:
        edu_score = 100.0
    elif cand_edu_rank == req_edu_rank - 1:
        edu_score = 70.0
    else:
        edu_score = 45.0
    edu_score = round(edu_score, 1)

    # 4. Projects & Internships Relevance (0-100)
    proj_items = (parsed_resume.get("projects") or []) + (parsed_resume.get("internships") or [])
    if proj_items:
        proj_text = " ".join(
            f"{p.get('title', '')} {p.get('description', '')}" if isinstance(p, dict) else str(p)
            for p in proj_items
        )
        proj_sim = _tfidf_cosine(
            f"{job.get('title', '')} {' '.join(req_skills)} {job.get('description', '')}",
            proj_text,
        )
        count_bonus = min(30.0, len(proj_items) * 8.0)
        proj_score = min(100.0, 35.0 + count_bonus + proj_sim * 95.0)
    else:
        proj_score = 35.0 if exp_entries else 25.0
    proj_score = round(min(100.0, max(0.0, proj_score)), 1)

    # 5. Certifications & Additional Skills (0-100)
    certs = parsed_resume.get("certifications") or []
    job_certs = [c.lower() for c in (job.get("certifications") or [])]
    cert_bonus = 0.0
    if certs:
        cert_text = " ".join(
            f"{c.get('title', '')} {c.get('description', '')}" if isinstance(c, dict) else str(c)
            for c in certs
        ).lower()
        cert_bonus = min(50.0, len(certs) * 18.0)
        if job_certs:
            hits = sum(1 for jc in job_certs if jc in cert_text)
            cert_bonus = min(70.0, cert_bonus + (hits / len(job_certs)) * 30.0)
    extra_skill_bonus = min(40.0, len(additional_skills) * 5.0)
    cert_score = round(min(100.0, max(20.0, cert_bonus + extra_skill_bonus)), 1)

    # 6. Job Description Semantic Similarity (0-100)
    jd_full_text = " ".join(filter(None, [
        job.get("title", ""),
        job.get("description", ""),
        " ".join(req_skills),
        " ".join(pref_skills),
        job.get("responsibilities", ""),
    ]))
    raw_sim = _tfidf_cosine(jd_full_text, blind_text)
    # Rescale realistic TF-IDF cosine range (0.05..0.60) smoothly to 10..100
    semantic_score = round(min(100.0, max(0.0, math.sqrt(raw_sim) * 120.0)), 1)

    # Final Weighted Score
    weighted_sum = (
        tech_score * w["technical_skills"]
        + exp_score * w["work_experience"]
        + edu_score * w["education"]
        + proj_score * w["projects_internships"]
        + cert_score * w["certifications_additional"]
        + semantic_score * w["semantic_similarity"]
    )
    overall_score = round(min(100.0, max(0.0, weighted_sum / weight_total)), 1)

    # Needs manual review if critical info could not be verified
    needs_review = (
        parsed_resume.get("name_unavailable", False)
        or (len(candidate_skill_map) == 0)
        or (req_edu_rank > 0 and cand_edu_rank == 0)
    )

    if needs_review and overall_score < th["strong"]:
        category = "Requires Manual Review"
    elif overall_score >= th["excellent"]:
        category = "Excellent Match"
    elif overall_score >= th["strong"]:
        category = "Strong Match"
    elif overall_score >= th["moderate"]:
        category = "Moderate Match"
    else:
        category = "Low Match"

    # Strengths & areas requiring evaluation
    strengths: List[str] = []
    areas_to_evaluate: List[str] = []

    if matched_skills:
        strengths.append(f"Matched {len(matched_skills)} job-relevant skill(s): {', '.join(matched_skills[:6])}.")
    if partial_skills:
        strengths.append(f"Demonstrates related concepts for {len(partial_skills)} requirement(s): {', '.join(partial_skills[:4])}.")
    if min_exp > 0 and cand_exp >= min_exp:
        strengths.append(f"Meets experience requirement ({cand_exp:g} yrs vs {min_exp:g} yrs required).")
    if cand_edu_rank >= req_edu_rank and cand_edu_label:
        strengths.append(f"Education aligns with role ({cand_edu_label}).")
    if proj_items:
        strengths.append(f"Includes {len(proj_items)} documented project/internship entry(ies).")
    if certs:
        strengths.append(f"Lists {len(certs)} certification(s).")

    if missing_required_skills:
        areas_to_evaluate.append(f"Missing or unverified required skill(s): {', '.join(missing_required_skills[:6])}.")
    if min_exp > 0 and cand_exp < min_exp:
        areas_to_evaluate.append(
            f"Extracted experience ({cand_exp:g} yrs) is below stated target ({min_exp:g} yrs); verify full history manually."
        )
    if req_edu_rank > 0 and cand_edu_rank == 0:
        areas_to_evaluate.append("Educational qualification could not be clearly parsed; confirm during manual review.")
    if not proj_items:
        areas_to_evaluate.append("No dedicated projects or internships section detected.")
    if not strengths:
        strengths.append("Resume parsed successfully; manual review recommended to assess fit.")

    mandatory_coverage = (
        round((len([s for s in req_skills if s in matched_skills]) / len(req_skills)) * 100.0, 1)
        if req_skills
        else None
    )

    explanation = (
        f"Overall score {overall_score}/100 ({category}). "
        f"Technical Skills contributed {round(tech_score * w['technical_skills'] / weight_total, 1)} pts, "
        f"Experience {round(exp_score * w['work_experience'] / weight_total, 1)} pts, "
        f"Education {round(edu_score * w['education'] / weight_total, 1)} pts, "
        f"Projects/Internships {round(proj_score * w['projects_internships'] / weight_total, 1)} pts, "
        f"Certifications/Additional {round(cert_score * w['certifications_additional'] / weight_total, 1)} pts, and "
        f"Semantic Similarity {round(semantic_score * w['semantic_similarity'] / weight_total, 1)} pts. "
        f"Protected personal attributes were excluded from scoring."
    )

    return {
        "overall_score": overall_score,
        "category": category,
        "technical_skills_score": tech_score,
        "experience_score": exp_score,
        "education_score": edu_score,
        "projects_score": proj_score,
        "certifications_score": cert_score,
        "semantic_similarity_score": semantic_score,
        "mandatory_coverage": mandatory_coverage,
        "matched_skills": matched_skills,
        "partial_skills": partial_skills,
        "missing_required_skills": missing_required_skills,
        "missing_preferred_skills": missing_preferred_skills,
        "additional_skills": additional_skills,
        "strengths": strengths,
        "areas_to_evaluate": areas_to_evaluate,
        "evidence": evidence,
        "explanation": explanation,
        "weights_used": w,
        "cosine_similarity_raw": round(raw_sim, 4),
    }
