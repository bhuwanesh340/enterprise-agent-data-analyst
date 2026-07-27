"""Local file storage helpers for uploads and generated artifacts."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.config import Settings, get_settings


def _is_within(base_path: Path, candidate: Path) -> bool:
    base_resolved = base_path.resolve()
    candidate_resolved = candidate.resolve()
    return base_resolved == candidate_resolved or base_resolved in candidate_resolved.parents


def sanitize_filename(filename: str) -> str:
    """Return a filesystem-safe file name."""

    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._")
    return safe_name or "dataset"


@dataclass(slots=True)
class StorageService:
    """Manage local storage directories and artifact persistence."""

    settings: Settings

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "StorageService":
        active_settings = settings or get_settings()
        active_settings.ensure_runtime_directories()
        return cls(settings=active_settings)

    def resolve_upload_path(self, filename: str) -> Path:
        """Resolve a safe destination path for an uploaded file."""

        safe_name = sanitize_filename(filename)
        destination = self.settings.data_path / safe_name
        if not _is_within(self.settings.data_path, destination):
            raise ValueError("Upload path escaped the configured data directory")
        return destination

    def save_upload(self, filename: str, content: bytes) -> Path:
        """Persist an uploaded file to local storage."""

        destination = self.resolve_upload_path(filename)
        destination.write_bytes(content)
        return destination

    def resolve_output_path(self, filename: str) -> Path:
        """Resolve a safe path under the output directory."""

        safe_name = sanitize_filename(filename)
        destination = self.settings.output_path / safe_name
        if not _is_within(self.settings.output_path, destination):
            raise ValueError("Output path escaped the configured output directory")
        return destination

    def resolve_data_path(self, *parts: str) -> Path:
        """Resolve a safe path under the data directory."""

        destination = self.settings.data_path.joinpath(*parts)
        if not _is_within(self.settings.data_path, destination):
            raise ValueError("Data path escaped the configured data directory")
        destination.parent.mkdir(parents=True, exist_ok=True)
        return destination

    def save_text_artifact(self, filename: str, content: str) -> Path:
        """Persist a text artifact under the output directory."""

        destination = self.resolve_output_path(filename)
        destination.write_text(content, encoding="utf-8")
        return destination

    def save_json_artifact(self, *parts: str, payload: dict[str, Any]) -> Path:
        """Persist a JSON artifact under the data directory."""

        destination = self.resolve_data_path(*parts)
        destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return destination
