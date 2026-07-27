from __future__ import annotations

from io import BytesIO

import pandas as pd
from fastapi.testclient import TestClient

from app.api.routes.query import get_query_service
from app.api.routes.upload import get_upload_service
from app.config import Settings
from app.main import create_app
from app.services.query_service import QueryService
from app.services.upload_service import UploadService
from app.agents.planner_agent import PlannerAgent


def test_query_api_returns_result_for_safe_sql(tmp_path):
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

    app = create_app()
    app.dependency_overrides[get_upload_service] = lambda: upload_service
    app.dependency_overrides[get_query_service] = lambda: query_service
    client = TestClient(app)

    frame = pd.DataFrame({"month": ["2026-01", "2026-02"], "revenue": [100, 150]})
    upload_response = client.post(
        "/upload",
        files={"file": ("revenue.csv", BytesIO(frame.to_csv(index=False).encode("utf-8")), "text/csv")},
        data={"label": "revenue"},
    )

    dataset_id = upload_response.json()["dataset"]["dataset_id"]
    query_response = client.post(
        "/query",
        json={"dataset_id": dataset_id, "question": "What is the total revenue?", "limit": 5},
    )

    assert query_response.status_code == 200
    payload = query_response.json()
    assert payload["validation_status"] == "validated"
    assert "SUM(\"revenue\")" in payload["plan"]["sql"]
    assert payload["result"]["row_count"] == 1
    assert payload["result"]["rows"][0]["total_revenue"] == 250


def test_query_api_rejects_unsafe_sql(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )

    class UnsafePlanner(PlannerAgent):
        def build_plan(self, question, schema_profile, *, limit=5):  # type: ignore[override]
            plan = super().build_plan(question, schema_profile, limit=limit)
            plan.sql = f"DROP TABLE {schema_profile.table_name}"
            return plan

    upload_service = UploadService(settings=settings)
    query_service = QueryService(settings=settings)
    query_service.supervisor_agent.planner_agent = UnsafePlanner()

    app = create_app()
    app.dependency_overrides[get_upload_service] = lambda: upload_service
    app.dependency_overrides[get_query_service] = lambda: query_service
    client = TestClient(app)

    frame = pd.DataFrame({"month": ["2026-01"], "revenue": [100]})
    upload_response = client.post(
        "/upload",
        files={"file": ("revenue.csv", BytesIO(frame.to_csv(index=False).encode("utf-8")), "text/csv")},
        data={"label": "revenue"},
    )

    dataset_id = upload_response.json()["dataset"]["dataset_id"]
    query_response = client.post(
        "/query",
        json={"dataset_id": dataset_id, "question": "Delete the table", "limit": 5},
    )

    assert query_response.status_code == 400
    assert "Forbidden SQL keyword detected" in query_response.json()["detail"]
