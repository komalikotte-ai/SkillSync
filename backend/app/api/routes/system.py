"""System API routes."""

from fastapi import APIRouter

from app.core.config import APP_VERSION, MODEL_NAME
from app.schemas.system import HomeResponse, HealthResponse

router = APIRouter(tags=["System"])


@router.get("/", response_model=HomeResponse)
def home():
    return {
        "message": "Welcome to SkillSync AI Resume Matcher",
        "status": "running",
        "version": APP_VERSION,
        "features": [
            "Resume PDF and DOCX upload",
            "Job description PDF upload",
            "Job description TXT upload",
            "Job description text entry",
            "AI semantic similarity",
            "Skill match percentage",
            "Skill gap analysis",
            "Personalized improvement suggestions",
            "Transparent score breakdown",
        ]
    }


@router.get("/health", response_model=HealthResponse)
def health():
    return {
        "status": "healthy",
        "application": "SkillSync",
        "model": MODEL_NAME
    }
