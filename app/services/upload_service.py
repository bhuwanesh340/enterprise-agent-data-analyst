"""Upload validation and persistence service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from app.config import Settings, get_settings
from app.schemas.dataset import DatasetRecord, UploadResponse
from app.services.schema_service import SchemaService
from app.services.storage_service import StorageService, sanitize_filename


_ALLOWED_EXTENSIONS = {".csv", ".parquet"}


@dataclass(slots=True)
class UploadValidationResult:
    """Result of validating an uploaded file payload."""

    is_valid: bool
    file_type: str
    reason: str


class UploadService:
    """Validate, persist, and catalog uploaded datasets."""

    def __init__(
        self,
        settings: Settings | None = None,
        storage_service: StorageService | None = None,
        schema_service: SchemaService | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.storage = storage_service or StorageService.from_settings(self.settings)
        self.schema_service = schema_service or SchemaService(
            settings=self.settings,
            storage_service=self.storage,
        )

    def validate_upload(self, filename: str, content: bytes) -> UploadValidationResult:
        """Validate upload size and file extension."""

        suffix = Path(filename).suffix.lower()
        if suffix not in _ALLOWED_EXTENSIONS:
            return UploadValidationResult(
                is_valid=False,
                file_type="unknown",
                reason="Only CSV and Parquet uploads are supported",
            )

        if len(content) > self.settings.max_upload_mb * 1024 * 1024:
            return UploadValidationResult(
                is_valid=False,
                file_type=suffix.lstrip("."),
                reason="File exceeds the configured size limit",
            )

        return UploadValidationResult(
            is_valid=True,
            file_type=suffix.lstrip("."),
            reason="Upload accepted",
        )

    def upload_dataset(self, filename: str, content: bytes, label: str | None = None) -> UploadResponse:
        """Persist an uploaded dataset and infer its schema."""

        validation = self.validate_upload(filename, content)
        if not validation.is_valid:
            raise ValueError(validation.reason)

        safe_filename = sanitize_filename(filename)
        dataset_name = label or Path(filename).stem
        dataset_path = self.storage.resolve_data_path("uploads", f"{dataset_name}_{safe_filename}")
        dataset_path.write_bytes(content)

        dataset = DatasetRecord(
            name=dataset_name,
            original_filename=filename,
            file_type=validation.file_type,  # type: ignore[arg-type]
            source_path=str(dataset_path),
            size_bytes=len(content),
            table_name=sanitize_filename(Path(filename).stem or dataset_name),
        )

        schema = self.schema_service.infer_schema(dataset, dataset_path)
        dataset.active_schema_id = schema.schema_id
        dataset.status = "validated" if schema.validation_status == "validated" else "uploaded"

        self.schema_service.save_dataset_record(dataset)
        return UploadResponse(dataset=dataset, schema_profile=schema)

    def list_schemas(self, dataset_id: UUID | None = None):
        """Return all known schema profiles, optionally filtered by dataset."""

        return self.schema_service.load_schema_profiles(dataset_id=dataset_id)
