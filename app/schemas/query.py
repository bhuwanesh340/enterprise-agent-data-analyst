"""Query planning and execution response models."""

from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """User request for a natural-language question over a dataset."""

    dataset_id: UUID
    question: str
    limit: int = Field(default=5, ge=1, le=100)


class QueryPlan(BaseModel):
    """Deterministic query plan produced by the planner layer."""

    dataset_id: UUID
    dataset_name: str
    table_name: str
    question: str
    intent: Literal["aggregate", "count", "preview", "ranked_preview", "stats", "filter"]
    target_columns: list[str] = Field(default_factory=list)
    sql: str
    explanation: str
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)


class QueryResult(BaseModel):
    """Tabular result returned after SQL execution."""

    columns: list[str]
    rows: list[dict[str, object]]
    row_count: int


class QueryResponse(BaseModel):
    """Combined query plan and execution response."""

    dataset_id: UUID
    question: str
    plan: QueryPlan
    validation_status: Literal["validated", "rejected"]
    validation_reason: str
    result: QueryResult
    request_id: str | None = None
