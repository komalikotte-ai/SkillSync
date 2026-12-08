"""Schema for extracted work experience."""

from pydantic import BaseModel


class WorkExperience(BaseModel):
    job_title: str | None = None
    company_name: str | None = None
    start_date: str
    end_date: str | None = None
    is_current: bool
    description: str | None = None
