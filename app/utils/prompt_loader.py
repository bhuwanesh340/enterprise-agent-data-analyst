"""Load prompt templates from the configured prompt directory."""

from __future__ import annotations

from pathlib import Path

from app.config import Settings, get_settings


def load_prompt(prompt_name: str, settings: Settings | None = None) -> str:
    """Load a prompt markdown file by name."""

    active_settings = settings or get_settings()
    prompt_file = active_settings.prompt_path / f"{prompt_name}.md"
    if not prompt_file.is_file():
        raise FileNotFoundError(f"Prompt not found: {prompt_file}")
    return prompt_file.read_text(encoding="utf-8")


def list_prompts(settings: Settings | None = None) -> list[Path]:
    """Return the available prompt files."""

    active_settings = settings or get_settings()
    if not active_settings.prompt_path.is_dir():
        return []
    return sorted(active_settings.prompt_path.glob("*.md"))
