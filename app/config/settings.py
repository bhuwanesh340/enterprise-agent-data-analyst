"""Typed application settings and runtime directory management."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Enterprise Agentic AI Analytics Platform"
    project_root: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2])
    data_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "data")
    output_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs")
    log_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs" / "logs")
    prompt_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[1] / "prompts")
    duckdb_path: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "outputs" / "analytics.duckdb")
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    log_level: str = "INFO"
    max_upload_mb: int = 50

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


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings object."""

    settings = Settings()
    settings.ensure_runtime_directories()
    return settings
