"""Report generation API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.routes.history import get_history_service
from app.api.routes.query import get_query_service
from app.schemas.history import ConversationRecord
from app.schemas.analysis import ReportGenerationRequest, ReportGenerationResponse
from app.services.audit_service import AuditService
from app.services.analysis_service import AnalysisService
from app.services.chart_service import ChartService
from app.services.history_service import HistoryService
from app.services.query_service import QueryService
from app.services.report_service import ReportService
from app.services.state_service import StateService

router = APIRouter(tags=["reports"])


@router.post("/reports/generate", response_model=ReportGenerationResponse)
def generate_report_bundle(
    request: ReportGenerationRequest,
    query_service: QueryService = Depends(get_query_service),
    history_service: HistoryService = Depends(get_history_service),
) -> ReportGenerationResponse:
    """Generate analysis, chart, and report artifacts from a query question."""

    analysis_service = AnalysisService(settings=query_service.settings)
    chart_service = ChartService(settings=query_service.settings)
    report_service = ReportService(settings=query_service.settings)
    state_service = StateService(settings=query_service.settings)
    audit_service = AuditService.from_settings(query_service.settings)

    try:
        query = query_service.run_query(request.dataset_id, request.question, limit=request.limit)
        request_id = UUID(query.request_id) if query.request_id else None
        if request_id is None:
            request_id = UUID(bytes=b"\x00" * 16)

        analysis = analysis_service.analyze_query_response(query)
        chart = chart_service.generate_chart(query, analysis)
        report = report_service.generate_report(query, analysis, chart)

        if request_id.int != 0:
            history_service.save_conversation(
                ConversationRecord(
                    request_id=request_id,
                    dataset_id=query.dataset_id,
                    question=query.question,
                    status="completed",
                    query_sql=query.plan.sql,
                    result_row_count=query.result.row_count,
                    chart_path=chart.image_path,
                    report_path=report.report_path,
                )
            )
            state_service.save_snapshot(
                request_id,
                {
                    "request_id": str(request_id),
                    "current_step": "report",
                    "status": "completed",
                    "state": {
                        "user_query": query.question,
                        "dataset_id": str(query.dataset_id),
                        "generated_sql": query.plan.sql,
                        "sql_result": query.result.model_dump(mode="json"),
                        "chart_paths": [chart.image_path],
                        "report": report.report_path,
                        "errors": [],
                        "approval_required": False,
                    },
                },
            )
            audit_service.record(
                "report.completed",
                "reports.route",
                {
                    "dataset_id": str(query.dataset_id),
                    "chart_path": chart.image_path,
                    "report_path": report.report_path,
                },
                request_id=str(request_id),
            )

        return ReportGenerationResponse(query=query, analysis=analysis, chart=chart, report=report)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
