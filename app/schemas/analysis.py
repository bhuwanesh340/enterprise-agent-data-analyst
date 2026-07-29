"""Schemas for analysis, charting, and report artifacts."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from app.schemas.query import QueryResponse


class AnalysisArtifact(BaseModel):
    """Structured analytical summary derived from a query result."""

    analysis_id: UUID = Field(default_factory=uuid4)
    dataset_id: UUID
    question: str
    summary: str
    trend_notes: list[str] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"] = "medium"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChartArtifact(BaseModel):
    """Metadata for a generated chart image."""

    chart_id: UUID = Field(default_factory=uuid4)
    analysis_id: UUID
    chart_type: Literal["bar", "line", "table"]
    image_path: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ReportArtifact(BaseModel):
    """Metadata and content for a generated markdown report."""

    report_id: UUID = Field(default_factory=uuid4)
    analysis_id: UUID
    report_path: str
    executive_summary: str
    recommendations: list[str] = Field(default_factory=list)
    markdown: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ReportGenerationRequest(BaseModel):
    """Input contract for the report generation endpoint."""

    dataset_id: UUID
    question: str
    limit: int = Field(default=5, ge=1, le=100)


class ReportGenerationResponse(BaseModel):
    """Combined output from query, analysis, chart, and report generation."""

    query: QueryResponse
    analysis: AnalysisArtifact
    chart: ChartArtifact
    report: ReportArtifact
