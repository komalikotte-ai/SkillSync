"""Request validation schemas for resume analysis."""

from pydantic import BaseModel, Field

from app.core.config import MAX_JOB_DESCRIPTION_CHARACTERS


class AnalysisRequest(BaseModel):
    """Validate text-based job description input."""

    job_description: str = Field(
        default="",
        max_length=MAX_JOB_DESCRIPTION_CHARACTERS,
        description="Job description text supplied for resume matching.",
    )
