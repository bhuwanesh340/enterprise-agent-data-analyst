"""Chart service for rendering query output images."""

from __future__ import annotations

import pandas as pd

from app.config import Settings, get_settings
from app.schemas.analysis import AnalysisArtifact, ChartArtifact
from app.schemas.query import QueryResponse
from app.tools.chart_tool import ChartTool


class ChartService:
    """Generate chart artifacts from query results."""

    def __init__(self, settings: Settings | None = None, chart_tool: ChartTool | None = None) -> None:
        self.settings = settings or get_settings()
        self.tool = chart_tool or ChartTool()

    def generate_chart(self, query: QueryResponse, analysis: AnalysisArtifact) -> ChartArtifact:
        frame = pd.DataFrame(query.result.rows)
        filename = f"{analysis.analysis_id}.png"
        destination = self.settings.output_path / "charts" / filename
        chart_type = self.tool.render_chart(frame, destination, title=query.question)

        return ChartArtifact(
            analysis_id=analysis.analysis_id,
            chart_type=chart_type,
            image_path=str(destination),
        )
