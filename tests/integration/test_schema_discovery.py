from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.config import Settings
from app.services.upload_service import UploadService


def test_schema_discovery_for_csv_upload(tmp_path):
    settings = Settings(
        data_path=tmp_path / "data",
        output_path=tmp_path / "outputs",
        log_path=tmp_path / "logs",
        duckdb_path=tmp_path / "outputs" / "analytics.duckdb",
        prompt_path=tmp_path / "prompts",
        max_upload_mb=1,
    )
    service = UploadService(settings=settings)

    frame = pd.DataFrame(
        {
            "month": ["2026-01", "2026-02", "2026-03"],
            "revenue": [100, 200, 250],
            "region": ["north", "south", "east"],
        }
    )
    csv_path = tmp_path / "sales.csv"
    csv_path.write_text(frame.to_csv(index=False), encoding="utf-8")

    result = service.upload_dataset("sales.csv", csv_path.read_bytes(), label="sales")

    saved_path = Path(result.dataset.source_path)
    assert saved_path.is_file()
    assert result.schema_profile.row_count == 3
    assert [field.name for field in result.schema_profile.columns] == ["month", "revenue", "region"]
    assert result.schema_profile.validation_status == "validated"
    assert result.dataset.active_schema_id == result.schema_profile.schema_id
