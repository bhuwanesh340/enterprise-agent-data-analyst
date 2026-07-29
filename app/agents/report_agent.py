"""Report drafting agent for markdown narrative output."""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas.analysis import AnalysisArtifact, ChartArtifact
from app.schemas.query import QueryResponse


@dataclass(slots=True)
class ReportAgent:
    """Create markdown report text from analysis artifacts."""

    def draft_markdown(
        self,
        query: QueryResponse,
        analysis: AnalysisArtifact,
        chart: ChartArtifact,
        recommendations: list[str],
    ) -> str:
        recommendations_block = "\n".join(f"- {item}" for item in recommendations)
        trend_block = "\n".join(f"- {item}" for item in analysis.trend_notes)
        return (
            "# Executive Summary\n\n"
            f"Question: {query.question}\n\n"
            f"{analysis.summary}\n\n"
            "## Query Plan\n\n"
            f"- Intent: {query.plan.intent}\n"
            f"- SQL: `{query.plan.sql}`\n"
            f"- Validation: {query.validation_status} ({query.validation_reason})\n\n"
            "## Trend Notes\n\n"
            f"{trend_block}\n\n"
            "## Chart Artifact\n\n"
            f"- Path: {chart.image_path}\n"
            f"- Type: {chart.chart_type}\n\n"
            "## Recommendations\n\n"
            f"{recommendations_block}\n"
        )
