"""State snapshot persistence helpers for workflow traceability."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import UUID

from app.config import Settings, get_settings
from app.schemas.state import WorkflowStateSnapshot
from app.services.storage_service import StorageService


class StateService:
    """Persist and retrieve workflow state snapshots by request."""

    def __init__(self, settings: Settings | None = None, storage_service: StorageService | None = None) -> None:
        self.settings = settings or get_settings()
        self.storage = storage_service or StorageService.from_settings(self.settings)

    @property
    def state_catalog_dir(self) -> Path:
        return self.settings.data_path / "catalog" / "state"

    def save_snapshot(self, request_id: UUID, snapshot: WorkflowStateSnapshot) -> Path:
        payload = json.loads(json.dumps(snapshot))
        return self.storage.save_json_artifact("catalog", "state", f"{request_id}.json", payload=payload)

    def load_snapshot(self, request_id: UUID) -> dict[str, Any] | None:
        snapshot_file = self.state_catalog_dir / f"{request_id}.json"
        if not snapshot_file.is_file():
            return None
        return json.loads(snapshot_file.read_text(encoding="utf-8"))
