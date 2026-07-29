"""Query API routes for safe SQL execution."""

from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.history import ConversationRecord
from app.schemas.query import QueryRequest, QueryResponse
from app.services.audit_service import AuditService
from app.services.history_service import HistoryService
from app.services.query_service import QueryService
from app.services.state_service import StateService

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
        response = service.from_request(request)
        request_id = uuid4()
        response.request_id = str(request_id)

        history_service = HistoryService(settings=service.settings)
        state_service = StateService(settings=service.settings)
        audit_service = AuditService.from_settings(service.settings)

        history_service.save_conversation(
            ConversationRecord(
                request_id=request_id,
                dataset_id=response.dataset_id,
                question=response.question,
                status="completed",
                query_sql=response.plan.sql,
                result_row_count=response.result.row_count,
            )
        )
        state_service.save_snapshot(
            request_id,
            {
                "request_id": str(request_id),
                "current_step": "query",
                "status": "completed",
                "state": {
                    "user_query": response.question,
                    "dataset_id": str(response.dataset_id),
                    "generated_sql": response.plan.sql,
                    "sql_result": response.result.model_dump(mode="json"),
                    "errors": [],
                    "approval_required": False,
                },
            },
        )
        audit_service.record(
            "query.completed",
            "query.route",
            {
                "dataset_id": str(response.dataset_id),
                "row_count": response.result.row_count,
                "validation_status": response.validation_status,
            },
            request_id=str(request_id),
        )
        return response
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
