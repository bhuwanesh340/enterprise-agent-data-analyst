from __future__ import annotations

from uuid import uuid4

from app.agents.report_agent import ReportAgent
from app.schemas.analysis import AnalysisArtifact, ChartArtifact
from app.schemas.query import QueryPlan, QueryResponse, QueryResult


def test_report_agent_creates_markdown_sections() -> None:
    dataset_id = uuid4()
    analysis = AnalysisArtifact(
        dataset_id=dataset_id,
        question="What is the total revenue?",
        summary="Revenue increased across the selected period.",
        trend_notes=["revenue: min=100, max=150, avg=125.0"],
        confidence="high",
    )
    chart = ChartArtifact(
        analysis_id=analysis.analysis_id,
        chart_type="bar",
        image_path="outputs/charts/sample.png",
    )
    query = QueryResponse(
        dataset_id=dataset_id,
        question="What is the total revenue?",
        plan=QueryPlan(
            dataset_id=dataset_id,
            dataset_name="revenue",
            table_name="revenue",
            question="What is the total revenue?",
            intent="aggregate",
            target_columns=["revenue"],
            sql='SELECT SUM("revenue") AS total_revenue FROM "revenue"',
            explanation="Summed revenue.",
            confidence=0.95,
        ),
        validation_status="validated",
        validation_reason="SQL is read-only and passes validation",
        result=QueryResult(columns=["total_revenue"], rows=[{"total_revenue": 250}], row_count=1),
    )

    markdown = ReportAgent().draft_markdown(
        query,
        analysis,
        chart,
        recommendations=["Validate with another aggregation query."],
    )

    assert "# Executive Summary" in markdown
    assert "## Query Plan" in markdown
    assert "## Trend Notes" in markdown
    assert "## Recommendations" in markdown
