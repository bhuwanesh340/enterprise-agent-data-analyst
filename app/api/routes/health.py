"""Health endpoint for the backend."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, object]:
    """Return a lightweight health payload for the local MVP."""

    settings = get_settings()
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "ollama_host": settings.ollama_host,
        "ollama_model": settings.ollama_model,
        "data_path": str(settings.data_path),
        "output_path": str(settings.output_path),
    }
