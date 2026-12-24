# TalentScreen AI — AI-Powered Resume Screening & Candidate Ranking System

A full-stack, professional-grade **AI Resume Screening and Candidate Ranking System** featuring a LinkedIn-inspired recruiter interface, real PDF/DOCX/TXT resume parsing, NLP-based skill extraction, semantic job–resume matching, explainable scoring, side-by-side candidate comparison, interactive analytics, and PDF/CSV report generation.

> **Responsible AI Notice:** AI-generated screening results are recommendations for recruiter review. Final candidate evaluation and hiring decisions must be made by authorized human recruiters. Protected personal attributes (name, email, phone, URLs, location, gender, age, etc.) are excluded from matching score calculations.

---

## Key Features

- **LinkedIn-Inspired Recruiter UI:** 3-column recruiter dashboard, top navigation bar, profile cards, smooth hover states, responsive design, and consistent `#0A66C2` / `#F3F2EF` design language.
- **Secure Authentication:** Registration, login, logout, forgot password guidance, bcrypt password hashing, JWT session management, protected routes, and recruiter profile settings.
- **Job Description Management & Auto-Analysis:** Create/edit/delete/toggle jobs and automatically extract required skills, preferred skills, soft skills, education, experience, certifications, and responsibilities.
- **Batch Resume Upload Workspace:** Drag-and-drop upload for multiple PDF, DOCX, and TXT resumes (up to 150 per batch), SHA-256 duplicate detection, invalid file rejection, and auto-polling background processing dashboard.
- **Real Resume Parsing Engine:** Uses **PyMuPDF** with **pdfplumber** fallback for PDFs, **python-docx** for DOCX, and UTF-8/latin-1 decoding for TXT. Never fabricates missing details.
- **Explainable NLP Matching Engine:** Combines structured taxonomy normalization, semantic concept/synonym matching (e.g., `Machine Learning` ↔ `predictive modeling`, `classification`, `regression`), and TF-IDF + Cosine Similarity.
- **Configurable Scoring Weights:**
  - Technical Skills Match — **35%**
  - Relevant Work Experience — **20%**
  - Educational Qualification — **15%**
  - Project & Internship Relevance — **15%**
  - Certifications & Additional Skills — **10%**
  - Job Description Semantic Similarity — **5%**
- **Candidate Ranking & Comparison:** Dynamic sorting, multi-criteria filtering, search, pagination, shortlisting, manual review status, recruiter notes, manual data corrections, and side-by-side comparison (up to 5 candidates).
- **Analytics & Reports:** Real database-backed Recharts visualizations and downloadable **PDF (ReportLab)** and **CSV** screening reports.

---

## Project Structure

```
ai-resume-screening/
├── ai_engine/
│   ├── skills_taxonomy.py     # Canonical skill taxonomy & semantic clusters
│   ├── resume_parser.py       # PDF/DOCX/TXT extraction + structured parsing
│   ├── jd_analyzer.py         # Automatic job description requirement extractor
│   ├── matching_engine.py     # Deterministic weighted NLP matching engine
│   └── evaluator.py           # Precision/Recall/F1 evaluation metrics
├── backend/
│   ├── app/
│   │   ├── api/               # FastAPI routers (auth, jobs, resumes, candidates, analytics, reports, notifications)
│   │   ├── core/              # Config, bcrypt & JWT security
│   │   ├── database/          # SQLAlchemy engine & session (PostgreSQL / SQLite fallback)
│   │   ├── models/            # Relational database tables
│   │   ├── schemas/           # Pydantic v2 schemas
│   │   └── services/          # Background screening worker & PDF/CSV report generator
│   ├── main.py                # FastAPI entrypoint
│   └── requirements.txt
├── frontend/                  # React + Vite + TypeScript + Tailwind CSS + Recharts
├── tests/
│   ├── test_ai_engine.py      # AI engine unit tests
│   └── test_api.py            # End-to-end API integration tests
├── .env.example
├── run_project.ps1            # One-click Windows launcher
└── README.md
```

---

## Quick Start (Windows 11)

### 1. Install Backend Dependencies
```powershell
python -m pip install -r backend/requirements.txt
```

### 2. Install Frontend Dependencies
```powershell
cd frontend
npm install
cd ..
```

### 3. Run Both Servers
Run the provided launcher script:
```powershell
.\run_project.ps1
```
Or start them manually in two terminals:
```powershell
# Terminal 1 (Backend API)
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 (Frontend UI)
cd frontend
npm run dev
```

- **Frontend App:** http://localhost:5173
- **Backend API Docs (Swagger):** http://127.0.0.1:8000/docs

### 4. Run Automated Tests
```powershell
python -m pytest -v
```

---

## Database Configuration

By default, the app uses a local SQLite database (`ai_resume_screening.db`) for zero-setup development.
To use **PostgreSQL** in production, copy `.env.example` to `.env` and set:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_resume_screening
```
(Install `psycopg2-binary` when connecting to PostgreSQL.)

## Optional Transformer Upgrade

Core screening runs 100% locally with zero paid API keys using scikit-learn TF-IDF + Cosine Similarity + structured semantic concept clusters. For neural sentence embeddings, install `sentence-transformers` (optional, requires downloading a model such as `all-MiniLM-L6-v2`).
