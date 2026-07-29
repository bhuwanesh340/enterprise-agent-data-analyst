"""Conversation history persistence and retrieval service."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import UUID

from app.config import Settings, get_settings
from app.schemas.history import AuditRecord, ConversationRecord, HistoryEntry, HistoryResponse
from app.services.audit_service import AuditService
from app.services.state_service import StateService
from app.services.storage_service import StorageService


class HistoryService:
    """Store and retrieve history entries with linked state and audit data."""

    def __init__(
        self,
        settings: Settings | None = None,
        storage_service: StorageService | None = None,
        state_service: StateService | None = None,
        audit_service: AuditService | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.storage = storage_service or StorageService.from_settings(self.settings)
        self.state_service = state_service or StateService(settings=self.settings, storage_service=self.storage)
        self.audit_service = audit_service or AuditService.from_settings(self.settings)

    @property
    def history_catalog_dir(self) -> Path:
        return self.settings.data_path / "catalog" / "history"

    def save_conversation(self, conversation: ConversationRecord) -> Path:
        payload = json.loads(conversation.model_dump_json())
        return self.storage.save_json_artifact("catalog", "history", f"{conversation.request_id}.json", payload=payload)

    def list_history(self, request_id: UUID | None = None) -> HistoryResponse:
        records = self._load_conversations(request_id=request_id)
        entries: list[HistoryEntry] = []
        for conversation in records:
            state = self.state_service.load_snapshot(conversation.request_id)
            audits = self._load_audit_records(conversation.request_id)
            entries.append(
                HistoryEntry(
                    conversation=conversation,
                    state_snapshot=state,
                    audit_events=audits,
                )
            )
        return HistoryResponse(entries=entries)

    def _load_conversations(self, request_id: UUID | None = None) -> list[ConversationRecord]:
        if not self.history_catalog_dir.is_dir():
            return []

        conversations: list[ConversationRecord] = []
        for record_file in sorted(self.history_catalog_dir.glob("*.json")):
            conversation = ConversationRecord.model_validate_json(record_file.read_text(encoding="utf-8"))
            if request_id is None or conversation.request_id == request_id:
                conversations.append(conversation)
        return conversations

    def _load_audit_records(self, request_id: UUID) -> list[AuditRecord]:
        if not self.audit_service.audit_log_path.is_file():
            return []

        output: list[AuditRecord] = []
        for line in self.audit_service.audit_log_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            payload: dict[str, Any] = json.loads(line)
            payload_request_id = payload.get("request_id")
            if payload_request_id is None:
                continue
            if str(payload_request_id) != str(request_id):
                continue
            output.append(AuditRecord.model_validate(payload))
        return output
