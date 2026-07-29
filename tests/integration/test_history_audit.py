from __future__ import annotations

from io import BytesIO

import pandas as pd
from fastapi.testclient import TestClient

from app.api.routes.history import get_history_service
from app.api.routes.query import get_query_service
from app.api.routes.upload import get_upload_service
from app.config import Settings
from app.main import create_app
from app.services.history_service import HistoryService
from app.services.query_service import QueryService
from app.services.upload_service import UploadService


def test_history_and_audit_retrieval_after_query_flow(tmp_path):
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
    history_service = HistoryService(settings=settings)

    app = create_app()
    app.dependency_overrides[get_upload_service] = lambda: upload_service
    app.dependency_overrides[get_query_service] = lambda: query_service
    app.dependency_overrides[get_history_service] = lambda: history_service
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
    request_id = query_response.json().get("request_id")
    assert request_id

    history_response = client.get("/history", params={"request_id": request_id})
    assert history_response.status_code == 200
    payload = history_response.json()
    assert len(payload["entries"]) == 1
    entry = payload["entries"][0]
    assert entry["conversation"]["request_id"] == request_id
    assert entry["conversation"]["question"] == "What is the total revenue?"
    assert entry["state_snapshot"]["state"]["generated_sql"]
    assert len(entry["audit_events"]) >= 1
