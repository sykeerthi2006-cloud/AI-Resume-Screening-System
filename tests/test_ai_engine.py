"""Automated unit tests for the AI parsing, JD analysis, matching engine, and evaluator."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ai_engine.evaluator import evaluate_predictions
from ai_engine.jd_analyzer import analyze_job_description
from ai_engine.matching_engine import compute_match
from ai_engine.resume_parser import parse_resume_file


SAMPLE_RESUME_A = """Aarav Nair
Senior Machine Learning Engineer
Bengaluru, India
aarav.nair@example.com | +91 98765 43210
https://linkedin.com/in/aarav-nair | https://github.com/aaravnair

Summary
Results-driven Machine Learning Engineer with 5 years of experience building predictive modeling, classification, regression, and FastAPI microservices on AWS.

Skills
Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, Scikit-learn, PyTorch, Pandas, NumPy, SQL, Git, CI/CD

Experience
Senior Machine Learning Engineer | DataPulse AI | Jan 2022 - Present
- Designed and deployed classification and regression pipelines serving 2M predictions/day.
- Built REST API microservices using FastAPI, PostgreSQL, and Docker.
ML Engineer | CloudScale Labs | Jun 2020 - Dec 2021
- Performed feature engineering, model training, and cross-validation using Scikit-learn and Python.

Education
M.Tech in Computer Science
Indian Institute of Technology Madras, 2020

Projects
Customer Churn Predictor
- Built an end-to-end predictive modeling pipeline with XGBoost and MLflow.

Certifications
AWS Certified Machine Learning Specialty
"""

SAMPLE_RESUME_B = """Meera Patel
Frontend Developer
meera.patel@example.com

Summary
Frontend Developer skilled in HTML, CSS, JavaScript, and React.

Experience
Frontend Developer | WebStudio | Jan 2023 - Present
- Built responsive user interfaces with React and Tailwind CSS.

Education
B.Sc in Information Technology
Mumbai University, 2022
"""


def test_parse_txt_and_extract_structured_fields():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(SAMPLE_RESUME_A)
        path = f.name
    try:
        parsed = parse_resume_file(path)
        assert parsed["full_name"] == "Aarav Nair"
        assert parsed["email"] == "aarav.nair@example.com"
        assert parsed["linkedin_url"] == "https://linkedin.com/in/aarav-nair"
        assert parsed["github_url"] == "https://github.com/aaravnair"
        assert parsed["total_experience_years"] >= 5.0
        skill_names = {s["name"] for s in parsed["skills"]}
        assert {"Python", "FastAPI", "PostgreSQL", "Docker", "AWS"}.issubset(skill_names)
        assert len(parsed["education"]) >= 1
        assert len(parsed["experience"]) >= 1
        assert len(parsed["certifications"]) >= 1
    finally:
        os.remove(path)


def test_jd_analyzer_extracts_requirements():
    jd = """
    We are hiring a Senior Machine Learning Engineer with 4+ years of experience.
    Required Skills:
    - Python, Machine Learning, SQL, FastAPI, PostgreSQL
    Preferred Skills:
    - Docker, AWS, Kubernetes
    Responsibilities:
    - Build scalable ML inference APIs and monitor model performance.
    Qualifications: Bachelor's degree in Computer Science. AWS Certified preferred.
    """
    res = analyze_job_description(jd)
    assert "Python" in res["required_technical_skills"]
    assert "Machine Learning" in res["required_technical_skills"]
    assert "Docker" in res["preferred_technical_skills"]
    assert res["min_experience_years"] == 4.0
    assert len(res["educational_requirements"]) >= 1
    assert len(res["responsibilities"]) >= 1


def test_matching_semantic_determinism_and_fairness():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as fa, \
         tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as fb:
        fa.write(SAMPLE_RESUME_A)
        fb.write(SAMPLE_RESUME_B)
        path_a, path_b = fa.name, fb.name

    try:
        parsed_a = parse_resume_file(path_a)
        parsed_b = parse_resume_file(path_b)
        job = {
            "title": "Senior Machine Learning Engineer",
            "description": "Build Machine Learning models and FastAPI services on AWS with PostgreSQL.",
            "required_skills": ["Python", "Machine Learning", "FastAPI", "PostgreSQL", "SQL"],
            "preferred_skills": ["Docker", "AWS"],
            "min_experience_years": 4,
            "min_education": "Bachelor's",
            "certifications": ["AWS Certified"],
        }

        m1 = compute_match(parsed_a, job)
        m2 = compute_match(parsed_a, job)
        mb = compute_match(parsed_b, job)

        # Deterministic
        assert m1["overall_score"] == m2["overall_score"]
        # Semantic match: "Machine Learning" detected via predictive modeling/classification/regression
        assert any("Machine Learning" in s for s in m1["matched_skills"] + m1["partial_skills"])
        # Relevant candidate ranks higher than unrelated candidate
        assert m1["overall_score"] > mb["overall_score"]
        # Bias check: changing name/email/location does not alter score
        parsed_modified = dict(parsed_a, full_name="Different Name", email="other@test.org", location="Other City")
        m_mod = compute_match(parsed_modified, job)
        assert m_mod["overall_score"] == m1["overall_score"]
    finally:
        os.remove(path_a)
        os.remove(path_b)


def test_evaluator_metrics():
    metrics = evaluate_predictions([1, 1, 0, 0], [88.0, 72.0, 45.0, 75.0], threshold=70.0)
    assert metrics["tp"] == 2
    assert metrics["fp"] == 1
    assert metrics["tn"] == 1
    assert metrics["fn"] == 0
    assert metrics["recall"] == 1.0
    assert round(metrics["precision"], 4) == round(2 / 3, 4)
