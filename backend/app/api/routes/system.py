"""System API routes."""

from fastapi import APIRouter

from app.core.config import APP_VERSION, MODEL_NAME

router = APIRouter(tags=["System"])


@router.get("/")
def home():
    return {
        "message": "Welcome to SkillSync AI Resume Matcher",
        "status": "running",
        "version": APP_VERSION,
        "features": [
            "Resume PDF upload",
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


@router.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "SkillSync",
        "model": MODEL_NAME
    }