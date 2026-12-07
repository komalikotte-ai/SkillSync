
"""FastAPI application factory for SkillSync."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import (
    APP_NAME,
    APP_DESCRIPTION,
    APP_VERSION,
    ALLOWED_ORIGINS,
)


def create_app() -> FastAPI:
    """Create and configure the SkillSync FastAPI application."""

    application = FastAPI(
        title=APP_NAME,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return application
