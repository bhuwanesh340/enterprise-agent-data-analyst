"""Schemas for history, state snapshots, and audit retrieval."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ConversationRecord(BaseModel):
    """Stored history for a single workflow request."""

    request_id: UUID = Field(default_factory=uuid4)
    dataset_id: UUID
    question: str
    status: Literal["completed", "failed"] = "completed"
    query_sql: str
    result_row_count: int
    report_path: str | None = None
    chart_path: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AuditRecord(BaseModel):
    """Normalized audit event used in history responses."""

    timestamp: datetime
    event_type: str
    actor: str
    payload: dict[str, Any] = Field(default_factory=dict)
    request_id: UUID | None = None
    latency_ms: int | None = None


class HistoryEntry(BaseModel):
    """Joined history view returned by the history endpoint."""

    conversation: ConversationRecord
    state_snapshot: dict[str, Any] | None = None
    audit_events: list[AuditRecord] = Field(default_factory=list)


class HistoryResponse(BaseModel):
    """Envelope for history endpoint payload."""

    entries: list[HistoryEntry]
