from __future__ import annotations

from io import BytesIO

import pandas as pd
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.api.routes.upload import get_upload_service
from app.services.upload_service import UploadService


def test_upload_and_schema_api_round_trip(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )
    service = UploadService(settings=settings)

    app = create_app()
    app.dependency_overrides[get_upload_service] = lambda: service
    client = TestClient(app)

    frame = pd.DataFrame({"month": ["2026-01", "2026-02"], "revenue": [100, 150]})
    csv_bytes = frame.to_csv(index=False).encode("utf-8")

    response = client.post(
        "/upload",
        files={"file": ("revenue.csv", BytesIO(csv_bytes), "text/csv")},
        data={"label": "revenue"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset"]["name"] == "revenue"
    assert payload["dataset"]["status"] == "validated"
    assert payload["schema_profile"]["row_count"] == 2
    assert len(payload["schema_profile"]["columns"]) == 2

    dataset_id = payload["dataset"]["dataset_id"]
    schema_response = client.get("/schema", params={"dataset_id": dataset_id})
    assert schema_response.status_code == 200
    schema_payload = schema_response.json()
    assert len(schema_payload["schemas"]) == 1
    assert schema_payload["schemas"][0]["dataset_id"] == dataset_id
