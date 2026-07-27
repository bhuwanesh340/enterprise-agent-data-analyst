"""Schema API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.schemas.dataset import SchemaResponse
from app.api.routes.upload import get_upload_service
from app.services.upload_service import UploadService

router = APIRouter(tags=["schema"])


@router.get("/schema", response_model=SchemaResponse)
def schema_index(
    dataset_id: UUID | None = None,
    service: UploadService = Depends(get_upload_service),
) -> SchemaResponse:
    """Return schema profiles for the requested dataset."""

    return SchemaResponse(schemas=service.list_schemas(dataset_id=dataset_id))
