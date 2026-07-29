from __future__ import annotations

from uuid import uuid4

from app.config import Settings
from app.schemas.history import ConversationRecord
from app.services.audit_service import AuditService
from app.services.history_service import HistoryService
from app.services.state_service import StateService


def test_history_service_persists_and_loads_entries(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )
    service = HistoryService(settings=settings)
    request_id = uuid4()
    service.save_conversation(
        ConversationRecord(
            request_id=request_id,
            dataset_id=uuid4(),
            question="What is total revenue?",
            query_sql='SELECT SUM("revenue") AS total_revenue FROM "revenue"',
            result_row_count=1,
        )
    )

    loaded = service.list_history(request_id=request_id)
    assert len(loaded.entries) == 1
    assert loaded.entries[0].conversation.request_id == request_id


def test_audit_service_records_request_id(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )
    audit = AuditService.from_settings(settings)
    request_id = str(uuid4())
    audit.record("query.completed", "test", {"ok": True}, request_id=request_id)

    contents = audit.audit_log_path.read_text(encoding="utf-8")
    assert "query.completed" in contents
    assert request_id in contents


def test_state_service_persists_snapshot(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )
    service = StateService(settings=settings)
    request_id = uuid4()

    service.save_snapshot(
        request_id,
        {
            "request_id": str(request_id),
            "current_step": "query",
            "status": "completed",
            "state": {"user_query": "What is total revenue?", "generated_sql": "SELECT 1", "errors": []},
        },
    )

    loaded = service.load_snapshot(request_id)
    assert loaded is not None
    assert loaded["request_id"] == str(request_id)
