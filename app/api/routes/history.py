"""History and audit retrieval routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.schemas.history import HistoryResponse
from app.services.history_service import HistoryService

router = APIRouter(tags=["history"])


def get_history_service() -> HistoryService:
    """Build a request-scoped history service."""

    return HistoryService()


@router.get("/history", response_model=HistoryResponse)
def get_history(
    request_id: UUID | None = None,
    service: HistoryService = Depends(get_history_service),
) -> HistoryResponse:
    """Return history entries, optionally filtered by request identifier."""

    return service.list_history(request_id=request_id)
