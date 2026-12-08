"""System API routes."""

from fastapi import APIRouter

from app.core.config import (
    APP_VERSION,
    MODEL_NAME,
    MAX_UPLOAD_BYTES,
    MAX_RESUME_CHARACTERS,
    MAX_JOB_DESCRIPTION_CHARACTERS,
    MAX_PDF_PAGES,
    MAX_DOCX_UNCOMPRESSED_BYTES,
    SEMANTIC_SIMILARITY_WEIGHT,
)
from app.schemas.system import HomeResponse, HealthResponse, CapabilitiesResponse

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


@router.get("/capabilities", response_model=CapabilitiesResponse)
def capabilities():
    """Return supported file types and configured processing limits."""
    return {
        "resume_formats": ["pdf", "docx"],
        "job_description_formats": ["pdf", "txt"],
        "max_upload_bytes": MAX_UPLOAD_BYTES,
        "max_resume_characters": MAX_RESUME_CHARACTERS,
        "max_job_description_characters": MAX_JOB_DESCRIPTION_CHARACTERS,
        "max_pdf_pages": MAX_PDF_PAGES,
        "max_docx_uncompressed_bytes": MAX_DOCX_UNCOMPRESSED_BYTES,
        "semantic_similarity_weight": SEMANTIC_SIMILARITY_WEIGHT,
        "skill_match_weight": 100 - SEMANTIC_SIMILARITY_WEIGHT,
    }
