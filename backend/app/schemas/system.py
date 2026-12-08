"""Response schemas for system endpoints."""

from pydantic import BaseModel


class HomeResponse(BaseModel):
    message: str
    status: str
    version: str
    features: list[str]


class HealthResponse(BaseModel):
    status: str
    application: str
    model: str


class CapabilitiesResponse(BaseModel):
    resume_formats: list[str]
    job_description_formats: list[str]
    max_upload_bytes: int
    max_resume_characters: int
    max_job_description_characters: int
    max_pdf_pages: int
    max_docx_uncompressed_bytes: int
    semantic_similarity_weight: int
    skill_match_weight: int
