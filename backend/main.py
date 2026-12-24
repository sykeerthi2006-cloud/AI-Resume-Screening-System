"""FastAPI application entrypoint for the AI Resume Screening System."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import analytics, auth, candidates, jobs, notifications, reports, resumes
from backend.app.core.config import APP_NAME, APP_VERSION, CORS_ORIGINS, RESPONSIBLE_AI_NOTICE
from backend.app.database.session import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered resume parsing, semantic matching, candidate ranking, and recruiter analytics API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(resumes.router)
app.include_router(candidates.router)
app.include_router(analytics.router)
app.include_router(reports.router)
app.include_router(notifications.router)


@app.get("/")
def root():
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
        "notice": RESPONSIBLE_AI_NOTICE,
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
