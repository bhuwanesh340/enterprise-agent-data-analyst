"""Append-only audit logging for prompts, tool calls, and workflow events."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import Settings, get_settings
from app.utils.logging import get_logger


@dataclass(slots=True)
class AuditService:
    """Write structured audit events to a JSONL log file."""

    audit_log_path: Path

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "AuditService":
        active_settings = settings or get_settings()
        active_settings.log_path.mkdir(parents=True, exist_ok=True)
        return cls(audit_log_path=active_settings.log_path / "audit.jsonl")

    def record(
        self,
        event_type: str,
        actor: str,
        payload: dict[str, Any],
        *,
        request_id: str | None = None,
        latency_ms: int | None = None,
    ) -> None:
        """Write an audit event as a single JSON line."""

        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "actor": actor,
            "payload": payload,
            "request_id": request_id,
            "latency_ms": latency_ms,
        }
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.audit_log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False))
            handle.write("\n")
        get_logger(__name__).info("Recorded audit event %s", event_type)
