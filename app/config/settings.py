"""Typed application settings and runtime directory management."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "Enterprise Agentic AI Analytics Platform"
    project_root: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2])
    data_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "data")
    output_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs")
    log_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs" / "logs")
    prompt_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[1] / "prompts")
    duckdb_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs" / "analytics.duckdb")
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "gemma3:1b"
    log_level: str = "INFO"
    max_upload_mb: int = 50
    frontend_origin: str = "http://localhost:5173"
    allowed_origins: str = "http://localhost:5173,http://localhost:8080"
    enable_security_headers: bool = True

    # ── LangSmith tracing (optional) ──────────────────────────────────────
    langsmith_tracing: bool = Field(default=False, alias="LANGSMITH_TRACING")
    langsmith_api_key: str = Field(default="", alias="LANGSMITH_API_KEY")
    langsmith_project: str = Field(default="data-analyst-agent", alias="LANGSMITH_PROJECT")
    langsmith_endpoint: str = Field(default="https://api.smith.langchain.com", alias="LANGSMITH_ENDPOINT")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @model_validator(mode="after")
    def _resolve_relative_paths(self) -> "Settings":
        """Resolve relative paths against the project root."""

        def resolve(path_value: Path) -> Path:
            return path_value if path_value.is_absolute() else self.project_root / path_value

        self.project_root = resolve(self.project_root)
        self.data_path = resolve(self.data_path)
        self.output_path = resolve(self.output_path)
        self.log_path = resolve(self.log_path)
        self.prompt_path = resolve(self.prompt_path)
        self.duckdb_path = resolve(self.duckdb_path)
        return self

    def ensure_runtime_directories(self) -> None:
        """Create the local directories required by the MVP."""

        for path in (self.data_path, self.output_path, self.log_path, self.prompt_path):
            path.mkdir(parents=True, exist_ok=True)

    def configure_tracing(self) -> None:
        """Export LangSmith credentials to os.environ so LangGraph picks them up."""

        if not self.langsmith_api_key:
            return

        # LangSmith SDK reads LANGSMITH_* vars (newer); LangChain reads LANGCHAIN_* (older)
        pairs = {
            "LANGSMITH_TRACING": str(self.langsmith_tracing).lower(),
            "LANGSMITH_API_KEY": self.langsmith_api_key,
            "LANGSMITH_PROJECT": self.langsmith_project,
            "LANGSMITH_ENDPOINT": self.langsmith_endpoint,
            # legacy aliases that some LangGraph versions still check
            "LANGCHAIN_TRACING_V2": str(self.langsmith_tracing).lower(),
            "LANGCHAIN_API_KEY": self.langsmith_api_key,
            "LANGCHAIN_PROJECT": self.langsmith_project,
            "LANGCHAIN_ENDPOINT": self.langsmith_endpoint,
        }
        for key, value in pairs.items():
            os.environ[key] = value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings object."""

    settings = Settings()
    settings.ensure_runtime_directories()
    settings.configure_tracing()
    return settings
