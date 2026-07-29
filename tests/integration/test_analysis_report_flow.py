from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.config import Settings
from app.services.analysis_service import AnalysisService
from app.services.chart_service import ChartService
from app.services.query_service import QueryService
from app.services.report_service import ReportService
from app.services.upload_service import UploadService


def test_analysis_chart_and_report_flow(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )

    upload_service = UploadService(settings=settings)
    query_service = QueryService(settings=settings)
    analysis_service = AnalysisService(settings=settings)
    chart_service = ChartService(settings=settings)
    report_service = ReportService(settings=settings)

    frame = pd.DataFrame({"month": ["2026-01", "2026-02"], "revenue": [100, 150]})
    upload_result = upload_service.upload_dataset(
        "revenue.csv",
        frame.to_csv(index=False).encode("utf-8"),
        label="revenue",
    )

    query = query_service.run_query(upload_result.dataset.dataset_id, "What is the total revenue?", limit=5)
    analysis = analysis_service.analyze_query_response(query)
    chart = chart_service.generate_chart(query, analysis)
    report = report_service.generate_report(query, analysis, chart)

    assert analysis.summary
    assert analysis.trend_notes
    assert Path(chart.image_path).is_file()
    assert Path(report.report_path).is_file()
    assert "Executive Summary" in report.markdown
    assert "Recommendations" in report.markdown
