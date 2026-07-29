"""Analysis service for generating summary artifacts from query outputs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from app.agents.analysis_agent import AnalysisAgent
from app.config import Settings, get_settings
from app.schemas.analysis import AnalysisArtifact
from app.schemas.query import QueryResponse
from app.services.storage_service import StorageService


@dataclass(slots=True)
class AnalysisService:
    """Generate and persist analysis artifacts."""

    settings: Settings
    storage: StorageService
    agent: AnalysisAgent

    def __init__(
        self,
        settings: Settings | None = None,
        storage_service: StorageService | None = None,
        agent: AnalysisAgent | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.storage = storage_service or StorageService.from_settings(self.settings)
        self.agent = agent or AnalysisAgent()

    @property
    def analysis_catalog_dir(self) -> Path:
        return self.settings.data_path / "catalog" / "analysis"

    def analyze_query_response(self, query: QueryResponse) -> AnalysisArtifact:
        artifact = self.agent.analyze(query)
        self.save_analysis_artifact(artifact)
        return artifact

    def save_analysis_artifact(self, artifact: AnalysisArtifact) -> Path:
        payload = json.loads(artifact.model_dump_json())
        return self.storage.save_json_artifact("catalog", "analysis", f"{artifact.analysis_id}.json", payload=payload)
