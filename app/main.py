"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.api.routes.history import router as history_router
from app.api.routes.query import router as query_router
from app.api.routes.reports import router as reports_router
from app.api.routes.schema import router as schema_router
from app.api.routes.upload import router as upload_router
from app.api.routes.health import router as health_router
from app.config import get_settings
from app.utils.logging import configure_logging


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add baseline hardening headers for API responses."""

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cross-Origin-Resource-Policy"] = "same-site"
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        return response


def _parse_allowed_origins(raw_value: str) -> list[str]:
    origins = [item.strip() for item in raw_value.split(",") if item.strip()]
    return origins


def create_app() -> FastAPI:
    """Create the FastAPI application for the platform."""

    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    allowed_origins = _parse_allowed_origins(settings.allowed_origins)
    if settings.frontend_origin and settings.frontend_origin not in allowed_origins:
        allowed_origins.append(settings.frontend_origin)

    if settings.enable_security_headers:
        app.add_middleware(SecurityHeadersMiddleware)

    # Keep CORS as the outermost middleware for preflight/response handling.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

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
