"""Response schemas for resume analysis."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.experience import WorkExperience


class ScoreBreakdown(BaseModel):
    semantic_similarity_weight: int = Field(ge=0, le=100)
    skill_match_weight: int = Field(ge=0, le=100)
    semantic_similarity_score: float = Field(ge=0, le=100)
    skill_match_percentage: float | None = Field(default=None, ge=0, le=100)

    @model_validator(mode="after")
    def validate_weight_total(self):
        if self.semantic_similarity_weight + self.skill_match_weight != 100:
            raise ValueError("score breakdown weights must add up to 100")
        return self


class AnalysisResponse(BaseModel):
    filename: str
    job_description_source: Literal["file", "text"]
    match_score: float = Field(ge=0, le=100)
    semantic_similarity_score: float = Field(ge=0, le=100)
    skill_match_percentage: float | None = Field(default=None, ge=0, le=100)
    score_breakdown: ScoreBreakdown
    matched_skills: list[str]
    missing_skills: list[str]
    resume_skills: list[str]
    required_skills: list[str]
    categorized_resume_skills: dict[str, list[str]] = Field(default_factory=dict)
    categorized_required_skills: dict[str, list[str]] = Field(default_factory=dict)
    categorized_matched_skills: dict[str, list[str]] = Field(default_factory=dict)
    categorized_missing_skills: dict[str, list[str]] = Field(default_factory=dict)
    suggestions: list[str]
    work_experience: list[WorkExperience]
    resume_characters_analyzed: int
    resume_characters_available: int
    resume_text_truncated: bool
    job_description_characters_analyzed: int
    note: str
