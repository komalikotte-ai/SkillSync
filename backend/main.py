"""SkillSync FastAPI application entry point."""

from app.core.application import create_app
from app.api.routes.system import router as system_router
from app.api.routes.analysis import router as analysis_router

app = create_app()

app.include_router(system_router)
app.include_router(analysis_router)