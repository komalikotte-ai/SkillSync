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
