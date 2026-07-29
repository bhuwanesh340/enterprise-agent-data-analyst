"""Report generation service for markdown analytics summaries."""

from __future__ import annotations

from pathlib import Path

from app.agents.report_agent import ReportAgent
from app.config import Settings, get_settings
from app.schemas.analysis import AnalysisArtifact, ChartArtifact, ReportArtifact
from app.schemas.query import QueryResponse


class ReportService:
    """Generate and persist report artifacts."""

    def __init__(self, settings: Settings | None = None, report_agent: ReportAgent | None = None) -> None:
        self.settings = settings or get_settings()
        self.agent = report_agent or ReportAgent()

    def generate_report(self, query: QueryResponse, analysis: AnalysisArtifact, chart: ChartArtifact) -> ReportArtifact:
        recommendations = self._build_recommendations(query, analysis)
        markdown = self.agent.draft_markdown(query, analysis, chart, recommendations)

        report_dir = self.settings.output_path / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / f"{analysis.analysis_id}.md"
        report_path.write_text(markdown, encoding="utf-8")

        return ReportArtifact(
            analysis_id=analysis.analysis_id,
            report_path=str(report_path),
            executive_summary=analysis.summary,
            recommendations=recommendations,
            markdown=markdown,
        )

    def _build_recommendations(self, query: QueryResponse, analysis: AnalysisArtifact) -> list[str]:
        recommendations = [
            "Review the generated SQL and confirm it reflects the intended business definition.",
            "Compare this output with a second validation query for consistency.",
        ]
        if query.result.row_count > 20:
            recommendations.append("Filter or segment the result to focus on the most impactful groups.")
        if analysis.confidence != "high":
            recommendations.append("Increase sample size or refine the question to improve confidence.")
        return recommendations
