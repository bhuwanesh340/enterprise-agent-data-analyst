"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes.history import router as history_router
from app.api.routes.query import router as query_router
from app.api.routes.reports import router as reports_router
from app.api.routes.schema import router as schema_router
from app.api.routes.upload import router as upload_router
from app.api.routes.health import router as health_router
from app.config import get_settings
from app.utils.logging import configure_logging


def create_app() -> FastAPI:
    """Create the FastAPI application for the platform."""

    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.include_router(health_router)
    app.include_router(upload_router)
    app.include_router(schema_router)
    app.include_router(query_router)
    app.include_router(reports_router)
    app.include_router(history_router)

    @app.get("/")
    def root() -> dict[str, str]:
        return {"status": "ok", "app": settings.app_name}

    return app


app = create_app()
