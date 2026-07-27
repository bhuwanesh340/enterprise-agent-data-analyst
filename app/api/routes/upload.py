"""Upload API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.schemas.dataset import UploadResponse
from app.services.upload_service import UploadService

router = APIRouter(tags=["upload"])


def get_upload_service() -> UploadService:
    """Build a request-scoped upload service."""

    return UploadService()


@router.post("/upload", response_model=UploadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    label: str | None = Form(default=None),
    service: UploadService = Depends(get_upload_service),
) -> UploadResponse:
    """Upload a dataset and return the inferred schema."""

    content = await file.read()
    try:
        return service.upload_dataset(file.filename or "dataset", content, label=label)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
