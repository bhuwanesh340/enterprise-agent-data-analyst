"""Query API routes for safe SQL execution."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.query import QueryRequest, QueryResponse
from app.services.query_service import QueryService

router = APIRouter(tags=["query"])


def get_query_service() -> QueryService:
    """Build a request-scoped query service."""

    return QueryService()


@router.post("/query", response_model=QueryResponse)
def query_dataset(
    request: QueryRequest,
    service: QueryService = Depends(get_query_service),
) -> QueryResponse:
    """Plan and execute a safe read-only SQL query."""

    try:
        return service.from_request(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
