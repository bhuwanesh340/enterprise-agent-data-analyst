"""Schema inference and persistence service."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID

import pandas as pd

from app.config import Settings, get_settings
from app.schemas.dataset import DatasetRecord, SchemaField, SchemaProfile
from app.services.storage_service import StorageService
from app.tools.duckdb_tool import DuckDBTool


class SchemaService:
    """Infer dataset schema metadata and persist it locally."""

    def __init__(
        self,
        settings: Settings | None = None,
        storage_service: StorageService | None = None,
        duckdb_tool: DuckDBTool | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.storage = storage_service or StorageService.from_settings(self.settings)
        self.duckdb = duckdb_tool or DuckDBTool.from_settings(self.settings)

    @property
    def schema_catalog_dir(self) -> Path:
        return self.settings.data_path / "catalog" / "schemas"

    @property
    def dataset_catalog_dir(self) -> Path:
        return self.settings.data_path / "catalog" / "datasets"

    def infer_schema(self, dataset: DatasetRecord, source_path: Path) -> SchemaProfile:
        """Infer schema metadata from a local CSV or Parquet file."""

        if dataset.file_type == "csv":
            dataframe = pd.read_csv(source_path)
            self.duckdb.register_csv(dataset.table_name, source_path)
        else:
            dataframe = pd.read_parquet(source_path)
            self.duckdb.register_parquet(dataset.table_name, source_path)

        fields = [
            SchemaField(
                name=str(column),
                data_type=str(dataframe[column].dtype),
                nullable=bool(dataframe[column].isna().any()),
            )
            for column in dataframe.columns
        ]

        validation_status = (
            "validated"
            if len({field.name for field in fields}) == len(fields) and len(fields) > 0
            else "partial"
        )

        schema = SchemaProfile(
            dataset_id=dataset.dataset_id,
            table_name=dataset.table_name,
            file_type=dataset.file_type,
            row_count=int(len(dataframe)),
            columns=fields,
            validation_status=validation_status,
        )
        self.save_schema_profile(schema)
        return schema

    def save_schema_profile(self, schema: SchemaProfile) -> Path:
        """Persist a schema profile to the local data catalog."""

        payload = json.loads(schema.model_dump_json())
        return self.storage.save_json_artifact(
            "catalog",
            "schemas",
            f"{schema.schema_id}.json",
            payload=payload,
        )

    def save_dataset_record(self, dataset: DatasetRecord) -> Path:
        """Persist a dataset record to the local data catalog."""

        payload = json.loads(dataset.model_dump_json())
        return self.storage.save_json_artifact(
            "catalog",
            "datasets",
            f"{dataset.dataset_id}.json",
            payload=payload,
        )

    def load_schema_profiles(self, dataset_id: UUID | None = None) -> list[SchemaProfile]:
        """Load persisted schema profiles, optionally filtered by dataset."""

        if not self.schema_catalog_dir.is_dir():
            return []

        profiles: list[SchemaProfile] = []
        for schema_file in sorted(self.schema_catalog_dir.glob("*.json")):
            raw = schema_file.read_text(encoding="utf-8")
            schema = SchemaProfile.model_validate_json(raw)
            if dataset_id is None or schema.dataset_id == dataset_id:
                profiles.append(schema)
        return profiles

    def load_dataset_record(self, dataset_id: UUID) -> DatasetRecord:
        """Load a single dataset record by identifier."""

        dataset_file = self.dataset_catalog_dir / f"{dataset_id}.json"
        if not dataset_file.is_file():
            raise FileNotFoundError(f"Dataset not found: {dataset_id}")
        return DatasetRecord.model_validate_json(dataset_file.read_text(encoding="utf-8"))
