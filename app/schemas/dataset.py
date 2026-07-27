"""Dataset and schema models for upload and schema discovery."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


FileType = Literal["csv", "parquet"]


class SchemaField(BaseModel):
    """A single discovered column in a dataset schema."""

    name: str
    data_type: str
    nullable: bool = True


class SchemaProfile(BaseModel):
    """Inferred schema metadata for a dataset."""

    schema_id: UUID = Field(default_factory=uuid4)
    dataset_id: UUID
    table_name: str
    file_type: FileType
    row_count: int
    columns: list[SchemaField]
    validation_status: Literal["validated", "partial", "failed"] = "validated"
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DatasetRecord(BaseModel):
    """Metadata describing an uploaded dataset stored locally."""

    dataset_id: UUID = Field(default_factory=uuid4)
    name: str
    original_filename: str
    file_type: FileType
    source_path: str
    size_bytes: int
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: Literal["uploaded", "validated", "rejected", "archived"] = "uploaded"
    active_schema_id: UUID | None = None
    table_name: str


class UploadResponse(BaseModel):
    """Response payload returned after a successful upload."""

    dataset: DatasetRecord
    schema_profile: SchemaProfile


class SchemaResponse(BaseModel):
    """Response payload returned when schema metadata is requested."""

    schemas: list[SchemaProfile]
